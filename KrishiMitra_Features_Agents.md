# KrishiMitra - Complete Feature & Agent Documentation

## Table of Contents
1. [Project Overview](#project-overview)
2. [The 9 AI Agents](#the-9-ai-agents)
3. [All Features (80+)](#all-features)
4. [How Agents Work Together](#how-agents-work-together)
5. [Multi-Provider LLM Architecture](#multi-provider-llm-architecture)
6. [Compliance & Security](#compliance--security)

---

## Project Overview

**KrishiMitra** (Telugu: "Farmer's Friend") is an AI-powered agricultural intelligence platform for Indian farmers.

- **Hackathon**: ET GenAI Hackathon 2026 (Top 220 of 54,000+ participants)
- **Problem**: Domain-Specialized AI Agents with Compliance Guardrails
- **Voice-First**: Supports 5 Indian languages (English, Hindi, Telugu, Tamil, Kannada)
- **Tech Stack**: Next.js 14 + FastAPI + LangGraph + Pydantic + Sarvam AI

---

## The 9 AI Agents

### Agent 1: Input Processor
**File**: `backend/agents/input_processor.py`

**Purpose**: First agent in the pipeline - normalizes all inputs into structured queries.

**Capabilities**:
- **Language Detection**: Detects 5 languages (en, hi, te, ta, kn) using unicode range checks + LLM fallback
- **Intent Classification**: 22 query types including crop_diagnosis, weather_query, market_price, scheme_query, etc.
- **Entity Extraction**: Extracts crop names, pest names, district, state from queries
- **Translation**: Translates non-English text to English for processing
- **Greeting Detection**: Fast bypass for simple greetings

**Query Types Supported**:
```
- crop_diagnosis       - Disease/pest issues
- pest_identification   - Identifying insects
- weather_query        - Weather questions
- market_price         - Mandi prices
- scheme_query         - Government schemes
- fertilizer_advice     - Nutrient recommendations
- irrigation_advice     - Water questions
- seed_recommendation  - Which seeds to plant
- crop_calendar        - Planting/harvest schedule
- yield_prediction     - Expected yield
- sell_timing          - When to sell
- soil_analysis        - Soil health
- crop_comparison      - Comparing crops
- emergency            - Urgent crisis
- loan_readiness       - Credit questions
- insurance_claim       - Crop insurance
- export_check         - Export compliance
- rotation_plan        - Crop rotation
- farm_diary_entry     - Logging activities
- carbon_footprint     - Environmental impact
- succession_plan      - Farm continuity
```

**Flow**:
1. Receives raw input (text/voice/image)
2. Detects language (unicode heuristics → LLM fallback)
3. Translates to English if needed
4. Classifies intent using LLM (with keyword fallback)
5. Extracts entities (crop, pest, location)
6. Returns `ProcessedQuery` with all metadata

---

### Agent 2: Orchestrator (LangGraph Supervisor)
**File**: `backend/agents/orchestrator.py`

**Purpose**: Central coordinator using LangGraph Stateful Graph for multi-agent orchestration.

**Architecture**: Supervisor-Critic Pattern with 3 nodes:

```
[START] → [gather_data] → [synthesize] → [critic]
                                           ↓
                              ┌────────────┴────────────┐
                              ↓                         ↓
                           [END]                   [synthesize]
                          (approve)                  (reject)
                                                     (debate loop)
```

**Nodes**:

1. **gather_data**: Processes input and runs all required agents in parallel
   - Executes Input Processor
   - Runs Location Intelligence (geographic context)
   - Runs specialist agents in parallel via `asyncio.gather`
   - Runs Compliance Guardian

2. **synthesize**: Generates advisory draft from all agent outputs
   - Executes Advisory Generator
   - Runs deterministic math models (yield prediction)
   - Factors in critic feedback if regenerating

3. **critic**: Reviews draft for context collisions
   - Checks if planting queries incorrectly get "sell now" advice
   - Limits loops to 2 revisions max
   - Returns APPROVE or REJECT with reason

**Agent Routing**:
```
CROP_DIAGNOSIS     → [diagnosis, weather, market, schemes, soil, research]
MARKET_PRICE       → [market, research]
SELL_TIMING        → [market, weather]
SCHEME_QUERY       → [schemes, research]
SEED_RECOMMENDATION→ [weather, market, schemes, soil, research]
GENERAL_ADVISORY   → [weather, market, schemes, soil, research]
FERTILIZER_ADVICE  → [weather, soil, diagnosis, research]
SOIL_ANALYSIS      → [weather, soil]
```

---

### Agent 3: Crop Diagnostician
**File**: `backend/agents/crop_diagnostician.py`

**Purpose**: Disease/pest detection from images + text, with comprehensive treatment database.

**Features**:
- **Vision Analysis**: Uses NVIDIA NIM (microsoft/phi-4-multimodal-instruct) or Gemini for image analysis
- **RAG Knowledge Base**: Built-in database for cotton, paddy, chilli, tomato with:
  - Symptoms
  - Severity indicators (mild/moderate/severe)
  - Chemical treatments with dosage, method, PHI days
  - Organic treatments (biological, botanical, mechanical, cultural)
  - Prevention strategies

**Crop Disease Database**:
| Crop | Diseases/Pests |
|------|----------------|
| Cotton | bollworm, whitefly, leaf_curl_virus |
| Paddy | blast, brown_plant_hopper |
| Chilli | thrips, gall_midge, fruit_rot, cercospora_leaf_spot, powdery_mildew, bacterial_leaf_spot |
| Tomato | early_blight, late_blight, tomato_leaf_curl_virus, bacterial_wilt |

**Treatment Details Stored**:
```python
{
    "name": "Chlorantraniliprole 18.5% SC",
    "dose": "150 ml/acre",
    "method": "Foliar spray",
    "phi_days": 21,  # Pre-harvest interval
    "type": "chemical"  # or "biological", "botanical", "cultural", "mechanical"
}
```

---

### Agent 4: Weather Analyzer
**File**: `backend/agents/weather_analyzer.py`

**Purpose**: Agricultural weather interpretation and advisory generation.

**Data Sources**:
- **Primary**: Open-Meteo API (free, no key required)
- **Fallback**: Tomorrow.io (paid)

**Capabilities**:
- 7-day forecast with agricultural interpretation
- **Spray Windows**: Determines safe days for pesticide application (no rain, moderate wind)
- **Frost Risk Alerts**: Temperature-based warnings
- **Heat Wave Alerts**: High temperature warnings
- **Drought Risk**: Rainfall deficit analysis
- **Crop-Specific Advice**: Based on crop stage and weather conditions

**Weather Data Points**:
```
- Current conditions (temp, humidity, wind, soil moisture)
- 7-day forecast (daily rainfall, temp min/max, humidity)
- Rainfall totals
- Agricultural advisory (LLM-enhanced)
```

---

### Agent 5: Market Intelligence
**File**: `backend/agents/market_intelligence.py`

**Purpose**: Mandi prices, sell/hold recommendations, profitability calculations.

**Data Source**: Agmarknet API (agmarknet.gov.in)

**Capabilities**:
- Current mandi prices for commodities
- MSP (Minimum Support Price) comparison
- Best mandi identification (highest price + logistics)
- Sell/Hold recommendation based on:
  - Current prices vs MSP
  - Price trends
  - Storage costs
  - Quantity available
- Profitability calculations per acre

**MSP Rates Database** (2025-26):
| Commodity | MSP (₹/Quintal) |
|-----------|-----------------|
| Paddy (Common) | 2,275 |
| Paddy (Grade A) | 2,295 |
| Wheat | 2,275 |
| Cotton (Medium Staple) | 6,620 |
| Cotton (Long Staple) | 7,020 |
| Soybean | 4,892 |
| Groundnut | 6,783 |
| Maize | 2,215 |
| Arhar/Tur | 7,000 |
| Moong | 8,118 |
| Urad | 8,300 |

---

### Agent 6: Scheme Advisor (RAG)
**File**: `backend/agents/scheme_advisor.py`

**Purpose**: Matches farmer profiles to government schemes using Vector Similarity Search.

**Method**: Retrieval-Augmented Generation (RAG)
- Schemes stored with metadata in vector database
- Farmer query embedded and matched to relevant schemes
- Top 3-5 schemes returned with eligibility details

**Government Schemes Database**:
| Scheme | Benefit | Eligibility |
|--------|---------|-------------|
| PM-KISAN | ₹6,000/year (3 installments) | All farmer families with cultivable land |
| PM Fasal Bima Yojana | Crop insurance (2% kharif, 1.5% rabi) | Farmers growing notified crops |
| Kisan Credit Card | Credit up to ₹3 lakh at 4% interest | All farmers, sharecroppers, tenant farmers |
| Soil Health Card | Free soil testing | All farmers |
| PM Krishi Sinchayee Yojana | 55% subsidy on micro-irrigation | All farmers |
| Rythu Bandhu | ₹5,000/acre/season (Telangana) | Land-owning farmers (Telangana) |
| Kisan Rath | Transport facility | All farmers |
| NAMO Drone Didi | Drone for spraying | Women SHGs |
| Pradhan Mantri Kisan Tirtha | Pilgrimage subsidy | Small/marginal farmers |

---

### Agent 7: Compliance Guardian
**File**: `backend/agents/compliance_guardian.py`

**Purpose**: Validates ALL recommendations against regulatory rules before reaching farmer.

**Checks Performed**:
1. **Banned Pesticides Check**: 27 CIB&RC banned substances
2. **Organic Compliance**: Blocks synthetic fertilizers/pesticides for organic farms
3. **PHI (Pre-Harvest Interval)**: Validates days-to-harvest vs required PHI
4. **MRL Limits**: Export market residue limits (EU, USA, Japan)
5. **Environmental Impact**: Bee toxicity, aquatic organism warnings
6. **Dosage Sanity**: Warns if no dosage mentioned

**Banned Pesticides** (India - CIB&RC):
```
endosulfan, monocrotophos, methyl parathion, phosphamidon,
triazophos, dichlorvos, phorate, methomyl, carbofuran,
diazinon, fenitrothion, lindane, captafol, dalapon,
ethyl mercury chloride, maleic hydrazide, metoxuron,
nitrofen, paraquat dimethyl sulphate, pentachloro nitrobenzene,
phenyl mercury acetate, sodium methane arsonate, tetradifon,
aldicarb, alachlor, benomyl, carbaryl, diuron
```

**Compliance Statuses**:
- `APPROVED`: All checks passed
- `APPROVED_WITH_WARNINGS`: Passed but with cautions
- `FLAGGED`: Requires manual review
- `BLOCKED`: Contains violations - recommendations removed

---

### Agent 8: Advisory Generator
**File**: `backend/agents/advisory_generator.py`

**Purpose**: Synthesizes all agent outputs into a coherent, actionable advisory in the farmer's language.

**Special Handling for Planting Queries**:
When farmer asks "Can I plant cotton?" or similar:
1. **Personalized Greeting**: "Hello Kisan Bhai!"
2. **Location Analysis**: Is crop suitable for district?
3. **Government Suggestions**: Official recommendations for zone
4. **Crop Economics (1 Acre)**:
   - Timeline & Harvesting (days to grow)
   - Estimated Cost (seeds, fertilizer, labor)
   - Estimated Yield (quintals)
   - Expected Income (Yield × Market Price)
   - Net Profit (Income - Cost)
5. **Selling Strategy**: Best mandis to sell at
6. **Alternatives**: 2 high-profit alternatives

**Output Format**:
```json
{
    "summary": "2-3 sentence key advice",
    "sections": [
        {
            "title": "Section title",
            "content": "Detailed content with specific actions",
            "confidence": "high/medium/low",
            "sources": ["data source"]
        }
    ],
    "immediate_actions": ["action 1", "action 2"],
    "warnings": ["important warnings"],
    "follow_up": "when to check back"
}
```

**Localization**: Responds in farmer's detected language (hi, te, ta, kn) using localized prompts.

---

### Agent 9: Audit Logger
**File**: `backend/agents/audit_logger.py`

**Purpose**: Full decision traceability for regulatory compliance and debugging.

**Logged Data**:
- Every agent decision with timestamps
- Token usage per provider
- Latency per agent
- Provider used (Groq/Gemini/NIM/OpenRouter)
- Confidence scores
- Tool calls made
- Errors encountered
- Compliance checks triggered

**Audit Trail Structure**:
```python
{
    "trace_id": "uuid",
    "query_id": "uuid",
    "user_id": "optional",
    "query_summary": "farmer query text",
    "agents_used": ["INPUT_PROCESSOR", "ORCHESTRATOR", ...],
    "decisions": [AgentDecision, ...],
    "compliance_status": "APPROVED",
    "total_latency_ms": 1234,
    "providers_used": {"groq": 3, "gemini": 1},
    "tokens_used": {"groq": 1500, "gemini": 200}
}
```

---

## Supporting Agents

### Location Intelligence
**File**: `backend/agents/location_intelligence.py`
- GeoID generation from lat/long
- Nearest KVK (Krishi Vigyan Kendra) lookup
- Civic context (district, state, agro-climatic zone)
- Agricultural zone mapping (14 Indian states)

### Soil Analyzer
**File**: `backend/agents/soil_analyzer.py`
- Soil data analysis
- pH, nutrients, organic carbon
- Soil health recommendations

### Research Agent
**File**: `backend/agents/research_agent.py`
- Scientific literature retrieval
- Research paper summaries

---

## All Features (80+)

### Tier 1: Core AI Features
| # | Feature | Description |
|---|---------|-------------|
| 1 | Multi-Agent Orchestration | LangGraph-based supervisor-critic pattern |
| 2 | Voice AI Pipeline | Sarvam STT/TTS for 5 languages |
| 3 | Multi-Provider LLM | 4-layer failover (Groq→Gemini→NIM→OpenRouter) |
| 4 | Crop Disease Detection | Image + text with 50+ diseases in database |
| 5 | RAG Scheme Advisor | Vector similarity matching for 10+ schemes |

### Tier 2: Agricultural Intelligence
| # | Feature | Description |
|---|---------|-------------|
| 6 | Weather Forecast | 7-day with spray windows, frost/heat alerts |
| 7 | Mandi Prices | Live from Agmarknet, best mandi recommendation |
| 8 | MSP Comparison | Current price vs government MSP |
| 9 | Sell/Hold Advice | Based on trends, storage, quantity |
| 10 | Crop Calendar | Sowing/harvesting schedules |
| 11 | Fertilizer Calculator | NPK recommendations per crop |
| 12 | Seed Recommendations | Quality seed advisory |
| 13 | Yield Prediction | ML-based regression model |
| 14 | Irrigation Scheduler | Water management |
| 15 | Harvest Optimizer | Best harvest timing |
| 16 | Post-Harvest Advisor | Storage & processing |
| 17 | Crop Comparison | Profitability comparison |
| 18 | Crop Rotation | Multi-season planning |
| 19 | Carbon Footprint | Environmental impact |
| 20 | Water Footprint | Water usage tracking |
| 21 | Export Readiness | MRL compliance for exports |
| 22 | Cost Tracker | Input cost management |
| 23 | P&L Statement | Seasonal profit/loss |
| 24 | Loan Readiness | Credit eligibility |
| 25 | Insurance Claims | Claim draft generation |
| 26 | Succession Planning | Farm continuity |

### Tier 3: Farm Management
| # | Feature | Description |
|---|---------|-------------|
| 27 | Farm Profiles | Multi-farm management |
| 28 | Farm Diary | Daily activity logging |
| 29 | Smart Notifications | Alerts & reminders |
| 30 | Community Q&A | Peer knowledge sharing |
| 31 | Satellite NDVI | Crop health via Sentinel-2 |
| 32 | PDF Export | Report generation |
| 33 | WhatsApp Sharing | Report via WhatsApp |
| 34 | Offline PWA | Cached advisories |

### Tier 4: Compliance & Security
| # | Feature | Description |
|---|---------|-------------|
| 35 | Banned Pesticide Check | 27 CIB&RC substances |
| 36 | Organic Validation | Synthetic input blocking |
| 37 | PHI Validation | Pre-harvest interval check |
| 38 | MRL Checker | Export residue limits |
| 39 | Environmental Impact | Bee/aquatic toxicity |
| 40 | Prompt Injection Detection | 49 regex patterns |
| 41 | PII Masking | Aadhaar, PAN, phone, bank |
| 42 | Rate Limiting | 30 req/min, 500 req/day |
| 43 | DPDPA Compliance | Consent management |
| 44 | Full Audit Trail | Every decision logged |

### Tier 5: Voice & Accessibility
| # | Feature | Description |
|---|---------|-------------|
| 45 | Voice Input | Web Speech API |
| 46 | Voice Output | Sarvam Bulbul TTS |
| 47 | 5 Languages | English, Hindi, Telugu, Tamil, Kannada |
| 48 | Audio Advisory | Voice farm advice |
| 49 | Accessibility Mode | Screen reader support |

---

## How Agents Work Together

### Example 1: "My cotton has pink spots, what should I do?"

```
User → API /api/chat
       ↓
[Security Layer] - Prompt injection, PII mask
       ↓
[Input Processor] - Detect: crop_diagnosis, cotton, pink spots
       ↓
[Orchestrator] - Route to: [diagnosis, weather, market, soil, research]
       ↓
┌──────────────────────────────────────────────────────────────┐
│ PARALLEL EXECUTION (asyncio.gather):                        │
│                                                              │
│ [Crop Diagnostician] ───→ Cotton disease DB lookup          │
│     ↓ Image analysis if provided                             │
│                                                              │
│ [Weather Analyzer] ────── 7-day forecast for spray window   │
│                                                              │
│ [Market Intelligence] ── Current cotton prices, MSP         │
│                                                              │
│ [Soil Analyzer] ───────── Soil data for region              │
│                                                              │
│ [Research Agent] ──────── Scientific literature             │
└──────────────────────────────────────────────────────────────┘
       ↓
[Compliance Guardian] - Check treatments against banned list
       ↓
[Advisory Generator] - Synthesize all → Response in farmer's language
       ↓
[Audit Logger] - Record all decisions
       ↓
Response to Farmer
```

### Example 2: "Can I plant cotton in Warangal?"

```
User → API /api/chat
       ↓
[Input Processor] - Detect: seed_recommendation, cotton, Warangal
       ↓
[Orchestrator] - Route to: [weather, market, schemes, soil, research]
       ↓
[Location Intelligence] - Geo context: Telangana, Southern Plateau zone
       ↓
[All Agents Execute in Parallel]
       ↓
[Advisory Generator] - SPECIAL: Planting query structure
       - Greeting: "Hello Kisan Bhai!"
       - Location suitability: Telangana is major cotton region
       - Government: MSP ₹6,620/q (long staple)
       - Economics: ~₹25,000 cost, ~₹35,000 income, ~₹10,000 profit
       - Best mandis: Hyderabad, Warangal
       - Alternatives: Soybean, Red gram
       ↓
[Critic] - Verify no "SELL NOW" advice (correct for planting)
       ↓
Response
```

---

## Multi-Provider LLM Architecture

**File**: `backend/providers/router.py`

### Provider Failover Chain
```
┌─────────────────────────────────────────────────────────────┐
│                        REQUEST                               │
└─────────────────────┬───────────────────────────────────────┘
                      ↓
         ┌────────────────────────┐
         │ 1. Groq (Primary)      │  llama-3.3-70b-versatile
         │ Success rate: ~95%     │  $0.60/1M tokens
         │ Timeout: 30s           │
         └────────────┬───────────┘
                      ↓ (fail/retry/429)
         ┌────────────────────────┐
         │ 2. Gemini 2.5 Flash     │  gemini-2.5-flash
         │ (Fallback 1)            │  $0.075/1M tokens
         └────────────┬───────────┘
                      ↓ (fail/retry/429)
         ┌────────────────────────┐
         │ 3. OpenRouter DeepSeek │  deepseek-chat-v3
         │ (Fallback 2)            │  Free tier
         └────────────┬───────────┘
                      ↓ (fail/retry/429)
         ┌────────────────────────┐
         │ 4. NVIDIA NIM          │  llama-3.3-70b-instruct
         │ (Emergency)             │  Paid
         └────────────┬───────────┘
                      ↓ (all failed)
              Return Error
```

### Health Tracking
- Each provider tracks consecutive failures
- Cooldown period after failures
- Rate limit (429) automatically skips to next provider
- Empty response detection triggers failover

### Vision Model
- **Primary**: NVIDIA NIM (microsoft/phi-4-multimodal-instruct)
- **Fallback**: Gemini 2.5 Flash

### Voice (Sarvam AI)
- **STT**: Saaras v3 - speech to text
- **TTS**: Bulbul v3 - text to speech
- Supports: en, hi, te, ta, kn

---

## Compliance & Security

### OWASP Top 10 for LLM Implementation

| # | Vulnerability | Mitigation |
|---|---------------|------------|
| LLM01 | Prompt Injection | 49 regex patterns, input sanitization |
| LLM02 | PII Disclosure | Masking: Aadhaar, PAN, phone, bank, IFSC, email |
| LLM03 | Model Denial of Service | Rate limiting (30/min, 500/day) |
| LLM04 | Supply Chain | Multi-provider fallback |
| LLM05 | Permission Issues | Allowlist/blocklist actions |
| LLM06 | Excessive Agency | Restricted tool access |
| LLM07 | Model Theft | API key protection |
| LLM08 | Sensitive Info Disclosure | DPDPA compliance, consent |
| LLM09 | Overreliance | Confidence scores, human review |
| LLM10 | Model Hijacking | Secure key management |

### Prompt Injection Patterns (49 total)
- Direct injection via user input
- Indirect injection via context
- Social engineering patterns
- System prompt extraction attempts

### PII Masking Patterns
```
Aadhaar:   12 digits (with spaces/dashes) → [AADHAAR_MASKED]
PAN:       5 letters, 4 digits, 1 letter → [PAN_MASKED]
Phone:     +91 followed by 10 digits → [PHONE_MASKED]
Bank:      9-18 digits with keywords → [BANK_MASKED]
IFSC:      11 character code → [IFSC_MASKED]
Email:     Standard email pattern → [EMAIL_MASKED]
```

### DPDPA Compliance
- Consent recording for data collection
- Consent revocation capability
- Data minimization (only collect needed)
- Right to deletion

---

## Data Flow Summary

```
┌─────────────────────────────────────────────────────────────────┐
│                          USER INPUT                            │
│  (Text / Voice / Image / Voice+Image)                          │
└───────────────────────────┬─────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                     SECURITY LAYER                             │
│  Prompt Injection Detection → PII Masking → Rate Limiting       │
└───────────────────────────┬─────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                    INPUT PROCESSOR AGENT                        │
│  Language Detection → Translation → Intent Classification        │
│  Entity Extraction → Returns ProcessedQuery                     │
└───────────────────────────┬─────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                   ORCHESTRATOR (LangGraph)                      │
│  Supervisor Pattern: gather_data → synthesize → critic          │
│  Conditional edges for debate loop (max 2 revisions)            │
└───────────────────────────┬─────────────────────────────────────┘
                            ↓
        ┌──────────────────┼──────────────────┐
        ↓                  ↓                  ↓
┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│   SPECIALIST  │ │    SPECIALIST │ │    SPECIALIST │
│    AGENTS     │ │    AGENTS      │ │    AGENTS     │
├───────────────┤ ├───────────────┤ ├───────────────┤
│ • Crop Diag.  │ │ • Weather     │ │ • Market      │
│ • Vision API  │ │ • Soil        │ │ • Schemes     │
│ • Research    │ │ • Location    │ │               │
└───────┬───────┘ └───────────────┘ └───────────────┘
        └──────────────────┼──────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│                  COMPLIANCE GUARDIAN AGENT                      │
│  Banned Pesticides → Organic Check → PHI → MRL → Environmental  │
│  BLOCKED recommendations are removed, alternatives suggested    │
└───────────────────────────┬─────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                  ADVISORY GENERATOR AGENT                       │
│  Synthesizes all outputs → Structured JSON advisory             │
│  Localized response in farmer's language                        │
└───────────────────────────┬─────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                     AUDIT LOGGER AGENT                          │
│  Records: trace_id, decisions, tokens, latency, providers        │
└───────────────────────────┬─────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                         RESPONSE                                │
│  JSON Advisory → Voice (optional TTS) → Farmer                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Configuration Files

| File | Purpose |
|------|---------|
| `.env` | API keys (Groq, Gemini, NVIDIA, Sarvam, Supabase) |
| `backend/config.py` | All settings, MSP rates, banned pesticides, zones |
| `backend/requirements.txt` | Python dependencies |
| `frontend/package.json` | Node.js dependencies |
| `render.yaml` | Render.com deployment config |

---

## Key Metrics

| Metric | Value |
|--------|-------|
| Total API Endpoints | ~89 |
| AI Agents | 9 core + 3 supporting |
| Supported Languages | 5 |
| Banned Pesticides | 27 |
| Government Schemes | 10+ |
| Crop Diseases Database | 50+ |
| Query Types | 22 |
| Max Agent Parallelism | 6 |
| Weather Forecast | 7 days |
| Rate Limit | 30 req/min |

---

*Document generated: 2026-03-24*
*Project: KrishiMitra ET GenAI Hackathon 2026*
