"""
Sarvam AI Voice Provider
Speech-to-Text (Saaras v3) and Text-to-Speech (Bulbul v3)
Supports 22 Indian languages including Telugu, Hindi, Tamil, Kannada
Free tier: ₹1,000 credits on signup
"""
import httpx
import base64
import time
from typing import Optional, Dict, Any, Tuple
from config import settings

SARVAM_BASE = "https://api.sarvam.ai"

LANG_MAP = {
    "en": "en-IN", "hi": "hi-IN", "te": "te-IN",
    "ta": "ta-IN", "kn": "kn-IN", "ml": "ml-IN",
    "mr": "mr-IN", "gu": "gu-IN", "bn": "bn-IN",
    "pa": "pa-IN", "or": "or-IN",
}

TTS_SPEAKERS = {
    "hi": "roopa", "te": "priya", "ta": "priya",
    "kn": "kavya", "en": "ritu", "ml": "priya",
    "mr": "roopa", "gu": "roopa", "bn": "roopa",
    "pa": "roopa", "or": "roopa",
}


class SarvamVoiceProvider:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30)
        self.api_key = getattr(settings, 'SARVAM_API_KEY', '')
        self.total_cost = 0.0
        self.call_count = 0

    @property
    def headers(self):
        return {
            "api-subscription-key": self.api_key,
            "Content-Type": "application/json",
        }

    async def speech_to_text(self, audio_base64: str, language: str = "auto") -> Dict[str, Any]:
        """Convert speech to text using Sarvam Saaras v3."""
        if not self.api_key:
            return {"text": "", "error": "Sarvam API key not configured", "cost": 0}

        start = time.time()
        try:
            payload = {
                "input": audio_base64,
                "model": "saaras:v3",
            }
            if language != "auto" and language in LANG_MAP:
                payload["language_code"] = LANG_MAP[language]

            response = await self.client.post(
                f"{SARVAM_BASE}/speech-to-text",
                json=payload, headers=self.headers,
            )

            if response.status_code == 200:
                data = response.json()
                # Estimate cost: ~₹30/hour, assume 10 sec avg = ₹0.083
                cost = 0.083
                self.total_cost += cost
                self.call_count += 1
                return {
                    "text": data.get("transcript", ""),
                    "language": data.get("language_code", language),
                    "confidence": data.get("confidence", 0.9),
                    "latency_ms": int((time.time() - start) * 1000),
                    "cost_inr": cost,
                    "model": "saaras:v3",
                    "provider": "sarvam",
                }
            else:
                return {"text": "", "error": f"STT failed: {response.status_code} {response.text[:200]}", "cost": 0}

        except Exception as e:
            return {"text": "", "error": f"STT error: {str(e)}", "cost": 0}

    async def text_to_speech(self, text: str, language: str = "hi", speaker: str = None) -> Dict[str, Any]:
        """Convert text to speech using Sarvam Bulbul v3.
        If text is in a different language than target, translate first."""
        if not self.api_key:
            return {"audio_base64": None, "error": "Sarvam API key not configured", "method": "none"}

        start = time.time()
        try:
            lang_code = LANG_MAP.get(language, "hi-IN")
            spk = speaker or TTS_SPEAKERS.get(language, "ritu")

            # Check if text matches target language
            # If target is non-English but text appears to be English, translate first
            has_non_ascii = any(ord(c) > 127 for c in text[:100])
            if language != "en" and not has_non_ascii:
                # Text is likely English but target is regional — translate first
                try:
                    trans_result = await self.translate(text, "en", language)
                    if trans_result.get("translated") and not trans_result.get("error"):
                        text = trans_result["translated"]
                except:
                    pass  # Use original text if translation fails

            payload = {
                "text": text[:2500],  # Max 2500 chars for v3
                "target_language_code": lang_code,
                "speaker": spk,
                "model": "bulbul:v3",
            }

            response = await self.client.post(
                f"{SARVAM_BASE}/text-to-speech",
                json=payload, headers=self.headers,
            )

            if response.status_code == 200:
                data = response.json()
                audios = data.get("audios", [])
                audio_b64 = audios[0] if audios else None

                # Estimate cost: ~₹30 per 10K chars
                cost = round(len(text) / 10000 * 30, 3)
                self.total_cost += cost
                self.call_count += 1

                return {
                    "audio_base64": audio_b64,
                    "format": "mp3",
                    "language": language,
                    "speaker": spk,
                    "latency_ms": int((time.time() - start) * 1000),
                    "cost_inr": cost,
                    "model": "bulbul:v3",
                    "provider": "sarvam",
                    "method": "sarvam_tts",
                    "chars_processed": len(text),
                }
            else:
                try:
                    err_data = response.json()
                    err_msg = err_data.get("error", {}).get("message", response.text[:200])
                except:
                    err_msg = response.text[:200]
                return {"audio_base64": None, "error": f"TTS failed ({response.status_code}): {err_msg}", "method": "failed"}

        except Exception as e:
            return {"audio_base64": None, "error": f"TTS error: {str(e)}", "method": "failed"}

    async def translate(self, text: str, source_lang: str, target_lang: str) -> Dict[str, Any]:
        """Translate text using Sarvam Mayura."""
        if not self.api_key:
            return {"translated": text, "error": "No API key"}

        try:
            payload = {
                "input": text[:5000],
                "source_language_code": LANG_MAP.get(source_lang, "en-IN"),
                "target_language_code": LANG_MAP.get(target_lang, "hi-IN"),
                "model": "mayura:v1",
            }
            response = await self.client.post(
                f"{SARVAM_BASE}/translate",
                json=payload, headers=self.headers,
            )
            if response.status_code == 200:
                data = response.json()
                cost = round(len(text) / 10000 * 20, 3)
                self.total_cost += cost
                return {"translated": data.get("translated_text", text), "cost_inr": cost}
            return {"translated": text, "error": f"Translation failed: {response.status_code}"}
        except Exception as e:
            return {"translated": text, "error": str(e)}

    def get_usage_stats(self) -> Dict[str, Any]:
        return {
            "total_cost_inr": round(self.total_cost, 2),
            "total_calls": self.call_count,
            "budget_remaining_inr": round(1000 - self.total_cost, 2),
            "budget_used_percent": round(self.total_cost / 10, 1),
        }

    async def close(self):
        await self.client.aclose()


# Singleton
sarvam_voice = SarvamVoiceProvider()
