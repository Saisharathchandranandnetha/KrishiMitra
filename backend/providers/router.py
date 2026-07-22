"""
KrishiMitra LLM Provider Router
Multi-provider failover system across NVIDIA NIM, Groq, Gemini, OpenRouter.
Every LLM call goes through this router - never calls a provider directly.
"""
import asyncio
import time
import json
import base64
import httpx
from typing import Optional, List, Dict, Any, AsyncGenerator
from datetime import datetime, timedelta
from config import settings, LLMProvider
from models.schemas import AgentDecision, AgentName


class ProviderStatus:
    """Track health of each provider."""
    def __init__(self, name: str):
        self.name = name
        self.is_healthy = True
        self.consecutive_failures = 0
        self.last_failure: Optional[datetime] = None
        self.total_requests = 0
        self.total_failures = 0
        self.avg_latency_ms = 0
        self.cooldown_until: Optional[datetime] = None

    def record_success(self, latency_ms: float):
        self.is_healthy = True
        self.consecutive_failures = 0
        self.total_requests += 1
        self.avg_latency_ms = (self.avg_latency_ms * (self.total_requests - 1) + latency_ms) / self.total_requests

    def record_failure(self):
        self.consecutive_failures += 1
        self.total_failures += 1
        self.total_requests += 1
        self.last_failure = datetime.utcnow()
        if self.consecutive_failures >= 5:  # More tolerant — 5 failures before cooldown
            self.is_healthy = False
            self.cooldown_until = datetime.utcnow() + timedelta(seconds=30)  # 30 sec not 5 min

    def is_available(self) -> bool:
        if self.cooldown_until and datetime.utcnow() < self.cooldown_until:
            return False
        if self.cooldown_until and datetime.utcnow() >= self.cooldown_until:
            self.is_healthy = True
            self.cooldown_until = None
            self.consecutive_failures = 0
        return self.is_healthy


class LLMRouter:
    """
    Central LLM routing with automatic failover.
    All agent LLM calls go through this router.
    """

    def __init__(self):
        self.providers: Dict[str, ProviderStatus] = {
            LLMProvider.GROQ: ProviderStatus("Groq"),
            LLMProvider.GEMINI: ProviderStatus("Gemini"),
            LLMProvider.NVIDIA_NIM: ProviderStatus("NVIDIA NIM"),
            LLMProvider.OPENROUTER: ProviderStatus("OpenRouter"),
        }
        self.client = httpx.AsyncClient(timeout=settings.AGENT_TIMEOUT_SECONDS)

    def _get_provider_config(self, provider: LLMProvider) -> Dict[str, str]:
        """Get API configuration for a provider."""
        configs = {
            LLMProvider.GROQ: {
                "base_url": settings.GROQ_BASE_URL,
                "api_key": settings.GROQ_API_KEY,
                "model": settings.GROQ_MODEL,
                "auth_header": "Authorization",
                "auth_prefix": "Bearer ",
            },
            LLMProvider.GEMINI: {
                "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
                "api_key": settings.GEMINI_API_KEY,
                "model": settings.GEMINI_MODEL,
                "auth_header": "Authorization",
                "auth_prefix": "Bearer ",
            },
            LLMProvider.NVIDIA_NIM: {
                "base_url": settings.NVIDIA_NIM_BASE_URL,
                "api_key": settings.NVIDIA_NIM_API_KEY,
                "model": settings.NVIDIA_LLM_MODEL,
                "auth_header": "Authorization",
                "auth_prefix": "Bearer ",
            },
            LLMProvider.OPENROUTER: {
                "base_url": settings.OPENROUTER_BASE_URL,
                "api_key": settings.OPENROUTER_API_KEY,
                "model": settings.OPENROUTER_MODEL,
                "auth_header": "Authorization",
                "auth_prefix": "Bearer ",
            },
        }
        return configs.get(provider, configs[LLMProvider.GEMINI])

    def _get_failover_chain(self, preferred: Optional[LLMProvider] = None) -> List[LLMProvider]:
        """Get ordered list of providers to try. Skips providers with empty API keys."""
        if preferred:
            chain = [preferred]
        else:
            chain = [settings.PRIMARY_LLM]

        fallbacks = [settings.FALLBACK_LLM, settings.EMERGENCY_LLM]
        all_providers = [LLMProvider.GROQ, LLMProvider.GEMINI, LLMProvider.NVIDIA_NIM, LLMProvider.OPENROUTER]

        for fb in fallbacks:
            if fb not in chain:
                chain.append(fb)
        for p in all_providers:
            if p not in chain:
                chain.append(p)

        # Filter: must be available AND must have API key configured
        api_keys = {
            LLMProvider.GROQ: settings.GROQ_API_KEY,
            LLMProvider.GEMINI: settings.GEMINI_API_KEY,
            LLMProvider.NVIDIA_NIM: settings.NVIDIA_NIM_API_KEY,
            LLMProvider.OPENROUTER: settings.OPENROUTER_API_KEY,
        }
        
        available = []
        for p in chain:
            key = api_keys.get(p, "")
            if key and len(key) > 5 and self.providers[p].is_available():
                available.append(p)
        
        return available

    async def complete(
        self,
        messages: List[Dict[str, Any]],
        system_prompt: Optional[str] = None,
        preferred_provider: Optional[LLMProvider] = None,
        model_override: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 4096,
        json_mode: bool = False,
        agent_name: Optional[AgentName] = None,
    ) -> Dict[str, Any]:
        """
        Send a completion request with automatic failover.
        Returns: {"content": str, "provider": str, "model": str, "latency_ms": float, "tokens": int, "fallback_used": bool}
        """
        chain = self._get_failover_chain(preferred_provider)
        if not chain:
            # All providers down - reset and try again
            for p in self.providers.values():
                p.is_healthy = True
                p.cooldown_until = None
            chain = self._get_failover_chain(preferred_provider)

        last_error = None
        fallback_used = False

        for i, provider in enumerate(chain):
            if i > 0:
                fallback_used = True

            try:
                config = self._get_provider_config(provider)
                model = model_override or config["model"]

                # Build request
                request_messages = []
                if system_prompt:
                    request_messages.append({"role": "system", "content": system_prompt})
                request_messages.extend(messages)

                body: Dict[str, Any] = {
                    "model": model,
                    "messages": request_messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                }

                if json_mode and provider in [LLMProvider.GROQ, LLMProvider.OPENROUTER, LLMProvider.NVIDIA_NIM]:
                    body["response_format"] = {"type": "json_object"}
                # For Gemini, add JSON instruction to system prompt instead
                if json_mode and provider == LLMProvider.GEMINI:
                    if request_messages and request_messages[0]["role"] == "system":
                        request_messages[0]["content"] += "\n\nIMPORTANT: Respond with valid JSON only. No markdown, no backticks, just pure JSON."

                headers = {
                    "Content-Type": "application/json",
                    config["auth_header"]: f"{config['auth_prefix']}{config['api_key']}",
                }

                start = time.time()
                response = await self.client.post(
                    f"{config['base_url']}/chat/completions",
                    json=body,
                    headers=headers,
                )
                latency_ms = (time.time() - start) * 1000

                if response.status_code == 429:
                    # Rate limited - try next provider
                    self.providers[provider].record_failure()
                    last_error = f"{provider}: rate limited"
                    continue

                if response.status_code != 200:
                    self.providers[provider].record_failure()
                    last_error = f"{provider}: HTTP {response.status_code} - {response.text[:200]}"
                    
                    # If Groq primary model fails, try backup model on same provider
                    if provider == LLMProvider.GROQ and model == settings.GROQ_MODEL:
                        try:
                            body["model"] = settings.GROQ_BACKUP_MODEL
                            retry_resp = await self.client.post(
                                f"{config['base_url']}/chat/completions",
                                json=body, headers=headers,
                            )
                            if retry_resp.status_code == 200:
                                data = retry_resp.json()
                                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                                tokens = data.get("usage", {}).get("total_tokens", 0)
                                self.providers[provider].record_success(latency_ms)
                                return {
                                    "content": content, "provider": provider,
                                    "model": settings.GROQ_BACKUP_MODEL,
                                    "latency_ms": (time.time() - start) * 1000,
                                    "tokens": tokens, "fallback_used": True,
                                    "fallback_reason": f"Primary model failed, used backup {settings.GROQ_BACKUP_MODEL}",
                                }
                        except:
                            pass
                    continue


                data = response.json()
                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                tokens = data.get("usage", {}).get("total_tokens", 0)

                # CRITICAL FIX: Validate response is actually useful before marking success
                if not content or len(content.strip()) < 10:
                    self.providers[provider].record_failure()
                    last_error = f"{provider}: empty or too short response"
                    continue

                # If json_mode requested, verify and extract JSON
                if json_mode:
                    import json as _json, re as _re
                    _clean = content.strip()
                    # Strip markdown block formatting
                    for _pfx in ["```json", "```", "json"]:
                        if _clean.startswith(_pfx):
                            _clean = _clean[len(_pfx):]
                    if _clean.endswith("```"):
                        _clean = _clean[:-3]
                    _clean = _clean.strip()
                    
                    is_valid = False
                    try:
                        _json.loads(_clean)
                        content = _clean  # Update content to cleanly parsed string
                        is_valid = True
                    except:
                        match = _re.search(r"\{[\s\S]*\}", _clean)
                        if match:
                            try:
                                _extracted = match.group(0)
                                _json.loads(_extracted)
                                content = _extracted
                                is_valid = True
                            except:
                                pass
                    
                    if not is_valid:
                        self.providers[provider].record_failure()
                        last_error = f"{provider}: json_mode but response not valid JSON"
                        continue

                # Check for LLM error messages masquerading as success
                if json_mode and any(x in content[:200].lower() for x in ["i apologize", "i cannot", "i'm unable"]):
                    self.providers[provider].record_failure()
                    last_error = f"{provider}: response contains error text"
                    continue

                self.providers[provider].record_success(latency_ms)

                return {
                    "content": content,
                    "provider": provider,
                    "model": model,
                    "latency_ms": latency_ms,
                    "tokens": tokens,
                    "fallback_used": fallback_used,
                    "fallback_reason": last_error if fallback_used else None,
                }

            except httpx.TimeoutException:
                self.providers[provider].record_failure()
                last_error = f"{provider}: timeout after {settings.AGENT_TIMEOUT_SECONDS}s"
                continue
            except Exception as e:
                self.providers[provider].record_failure()
                last_error = f"{provider}: {str(e)[:200]}"
                continue

        # All providers failed
        return {
            "content": f"I apologize, but I'm experiencing technical difficulties. Please try again in a few minutes. (Error: {last_error})",
            "provider": "none",
            "model": "none",
            "latency_ms": 0,
            "tokens": 0,
            "fallback_used": True,
            "fallback_reason": f"All providers failed. Last error: {last_error}",
            "error": True,
        }

    async def complete_with_vision(
        self,
        text_prompt: str,
        image_base64: str,
        mime_type: str = "image/jpeg",
        system_prompt: Optional[str] = None,
        preferred_provider: Optional[LLMProvider] = None,
        temperature: float = 0.3,
        max_tokens: int = 4096,
    ) -> Dict[str, Any]:
        """
        Vision completion with image input. Tries NVIDIA NIM first, then Gemini.
        """
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": text_prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{image_base64}"
                        }
                    }
                ]
            }
        ]

        # Vision providers chain
        vision_chain = []
        if preferred_provider:
            vision_chain.append(preferred_provider)

        vision_chain.extend([
            settings.VISION_LLM,
            settings.VISION_FALLBACK,
        ])
        # Deduplicate
        seen = set()
        vision_chain = [p for p in vision_chain if p not in seen and not seen.add(p)]

        vision_models = {
            LLMProvider.NVIDIA_NIM: settings.NVIDIA_VISION_MODEL,
            LLMProvider.GEMINI: settings.GEMINI_MODEL,
            LLMProvider.GROQ: "llama-3.2-90b-vision-preview",
            LLMProvider.OPENROUTER: "google/gemini-2.5-flash:free",
        }

        last_error = None
        fallback_used = False

        for i, provider in enumerate(vision_chain):
            if i > 0:
                fallback_used = True

            if not self.providers[provider].is_available():
                continue

            try:
                config = self._get_provider_config(provider)
                model = vision_models.get(provider, config["model"])

                body = {
                    "model": model,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                }

                if system_prompt:
                    body["messages"] = [{"role": "system", "content": system_prompt}] + body["messages"]

                headers = {
                    "Content-Type": "application/json",
                    config["auth_header"]: f"{config['auth_prefix']}{config['api_key']}",
                }

                start = time.time()
                response = await self.client.post(
                    f"{config['base_url']}/chat/completions",
                    json=body,
                    headers=headers,
                )
                latency_ms = (time.time() - start) * 1000

                if response.status_code != 200:
                    self.providers[provider].record_failure()
                    last_error = f"{provider}: HTTP {response.status_code}"
                    continue

                data = response.json()
                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                tokens = data.get("usage", {}).get("total_tokens", 0)

                self.providers[provider].record_success(latency_ms)

                return {
                    "content": content,
                    "provider": provider,
                    "model": model,
                    "latency_ms": latency_ms,
                    "tokens": tokens,
                    "fallback_used": fallback_used,
                    "fallback_reason": last_error if fallback_used else None,
                }

            except Exception as e:
                self.providers[provider].record_failure()
                last_error = f"{provider}: {str(e)[:200]}"
                continue

        return {
            "content": "Unable to analyze the image at this time. Please describe the symptoms in text, and I will assist you.",
            "provider": "none",
            "model": "none",
            "latency_ms": 0,
            "tokens": 0,
            "fallback_used": True,
            "fallback_reason": f"All vision providers failed: {last_error}",
            "error": True,
        }

    async def generate_embedding(
        self,
        text: str,
        provider: Optional[LLMProvider] = None,
    ) -> List[float]:
        """Generate text embedding for RAG."""
        provider = provider or LLMProvider.GEMINI
        config = self._get_provider_config(provider)

        try:
            if provider == LLMProvider.GEMINI:
                response = await self.client.post(
                    f"{settings.GEMINI_BASE_URL}/models/{settings.GEMINI_EMBEDDING_MODEL}:embedContent",
                    json={
                        "model": f"models/{settings.GEMINI_EMBEDDING_MODEL}",
                        "content": {"parts": [{"text": text}]},
                    },
                    headers={"x-goog-api-key": settings.GEMINI_API_KEY},
                )
                if response.status_code == 200:
                    data = response.json()
                    return data.get("embedding", {}).get("values", [0.0] * 768)
            elif provider == LLMProvider.NVIDIA_NIM:
                response = await self.client.post(
                    f"{settings.NVIDIA_NIM_BASE_URL}/embeddings",
                    json={
                        "model": settings.NVIDIA_EMBEDDING_MODEL,
                        "input": [text],
                        "input_type": "query",
                    },
                    headers={
                        "Authorization": f"Bearer {settings.NVIDIA_NIM_API_KEY}",
                        "Content-Type": "application/json",
                    },
                )
                if response.status_code == 200:
                    data = response.json()
                    return data.get("data", [{}])[0].get("embedding", [0.0] * 1024)
        except Exception:
            pass

        # Return zero vector as fallback
        return [0.0] * 768

    def get_provider_health(self) -> Dict[str, Any]:
        """Get health status of all providers including API key configuration."""
        api_keys = {
            LLMProvider.GROQ: settings.GROQ_API_KEY,
            LLMProvider.GEMINI: settings.GEMINI_API_KEY,
            LLMProvider.NVIDIA_NIM: settings.NVIDIA_NIM_API_KEY,
            LLMProvider.OPENROUTER: settings.OPENROUTER_API_KEY,
        }
        return {
            name: {
                "is_healthy": status.is_healthy,
                "is_available": status.is_available(),
                "has_api_key": bool(api_keys.get(name, "") and len(api_keys.get(name, "")) > 5),
                "consecutive_failures": status.consecutive_failures,
                "total_requests": status.total_requests,
                "total_failures": status.total_failures,
                "avg_latency_ms": round(status.avg_latency_ms, 2),
                "cooldown_until": status.cooldown_until.isoformat() if status.cooldown_until else None,
            }
            for name, status in self.providers.items()
        }

    async def close(self):
        await self.client.aclose()


# Singleton
llm_router = LLMRouter()
