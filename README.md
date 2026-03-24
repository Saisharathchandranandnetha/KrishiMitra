# 🌾 KrishiMitra (కృషిమిత్ర) — Multi-Agent Agricultural Intelligence Platform

> **ET GenAI Hackathon 2026 | Problem Statement 5: Domain-Specialized AI Agents with Compliance Guardrails**
> Organized by: The Economic Times × Avataar.ai × Unstop  
> Shortlisted: Top 220 out of 54,000+ participants

[![Live Demo](https://img.shields.io/badge/Live-Demo-green?style=for-the-badge)](https://krishimitra.vercel.app)
[![Architecture](https://img.shields.io/badge/View-Architecture-blue?style=for-the-badge)](#technical-architecture)
[![Agents](https://img.shields.io/badge/AI_Agents-9_Specialized-purple?style=for-the-badge)](#the-9-ai-agents)

## 📌 The Big Picture

**KrishiMitra** (Telugu for "Farmer's Friend") is not a generic chatbot wrapper. It is **India's first multi-agent agricultural intelligence platform** with built-in compliance guardrails and a voice-first interface. 

When a farmer speaks in their native language (e.g., Telugu), **9 specialized AI agents** collaborate in parallel to deliver personalized crop advisory, market intelligence, and government scheme guidance, all verified for safety and compliance.

### Why Agriculture?
- **146 million farming families** in India, with 85% being smallholders (<2 hectares).
- **Only 20%** of farmers currently use any digital/AI tool.
- **60% of crop losses** are due to delayed pest identification.
- **₹15,000/acre** potential savings through early intervention.

## 🚀 Key Differentiators

Unlike existing agritech platforms (CropIn, Plantix, DeHaat) that rely on single models or lack voice interfaces:
1. **9 Specialized Agents**: Parallel processing for weather, markets, disease, and schemes.
2. **Voice-First (Sarvam AI)**: Speak and hear responses in 5 Indian languages (English, Hindi, Telugu, Tamil, Kannada).
3. **Compliance Guardrails**: Blocks banned pesticide advice, ensures organic compliance (OWASP Top 10 & DPDPA).
4. **4-Layer LLM Auto-Failover**: Zero downtime (Groq → Gemini → NVIDIA → OpenRouter).
5. **Full Audit Trail**: Every AI decision is logged, explainable, and traceable.

---

## 🏗️ Technical Architecture

### The 9 AI Agents

| # | Agent | Role | What It Does |
|---|-------|------|--------------|
| 1 | **Input Processor** | Language & Intent | Detects language (EN/HI/TE/TA/KN), classifies query type. |
| 2 | **Orchestrator** | Coordination | Decides which agents to activate, manages parallel execution. |
| 3 | **Crop Diagnostician** | Disease Detection | Analyzes crop photos via NVIDIA NIM vision model. |
| 4 | **Weather Analyzer** | Weather Intel | Fetches real-time weather from OpenWeatherMap, calculates spray windows. |
| 5 | **Market Intelligence** | Price Data | Gets live mandi prices, finds nearest mandis, gives buy/sell advice. |
| 6 | **Scheme Advisor** | Govt Schemes | Checks eligibility for PM-KISAN, PMFBY, KCC, etc. |
| 7 | **Compliance Guardian** | **Safety Gate** | Checks for banned pesticides, validates dosage limits (OWASP/DPDPA). |
| 8 | **Advisory Generator** | Response Synthesis | Combines all outputs into one coherent response in the farmer's language. |
| 9 | **Audit Logger** | Transparency | Records every agent decision, timing, and confidence score. |

### 🔄 LLM Multi-Provider Failover

Our system NEVER depends on a single AI provider. Every LLM call goes through a central router:
- **Primary**: `Groq` (Llama 3.3 70B)
- **Fallback**: `Google Gemini` (2.5 Flash)
- **Backup**: `NVIDIA NIM`
- **Emergency**: `OpenRouter` (DeepSeek)

If a provider fails or hallucinates an empty response, the router automatically switches within milliseconds.

---

## 🛡️ Security & Compliance (Problem Statement Focus)

Problem Statement 5 strictly requires compliance guardrails. KrishiMitra implements:
- **OWASP LLM Top 10**:
  - `LLM01` (Prompt Injection): 9/9 attacks blocked natively.
  - `LLM02` (PII Masking): Auto-masks Aadhaar, PAN, phone, and bank details.
  - `LLM09` (Misinformation): **Compliance Guardian** explicitly blocks banned pesticide recommendations across India.
- **DPDPA Compliance**: Consent flow available in all 5 supported Indian languages. Data minimization strictly enforced.
- **Automated Evaluation Harness**: 12/12 automated test scenarios run constantly to guarantee safe agent behavior.

---

## 💻 Tech Stack (100% Free/Open-Source APIs)

- **Frontend**: Next.js 14, TailwindCSS (35 pages)
- **Backend**: Python FastAPI (89 API endpoints)
- **Primary AI**: Groq (Llama 3.3 70B) & Gemini 2.5 Flash
- **Vision AI**: NVIDIA NIM
- **Voice (STT/TTS)**: Sarvam AI (Bulbul v3 / Saaras v3)
- **Live Data APIs**: OpenWeatherMap, Data.gov.in (Agmarknet)

---

## 🛠️ Project Setup & Installation

### Requirements
- Node.js 18+
- Python 3.10+
- Free API Keys: Groq, Gemini, NVIDIA NIM, OpenRouter, Sarvam AI, OpenWeather.

### 1. Backend Setup
```bash
cd backend
python -m venv venv

# Windows
.\venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt

# Duplicate .env.example to .env and fill in your API keys
cp ../.env.example .env

# Start the FastAPI server
uvicorn main:app --reload
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open [http://localhost:3000](http://localhost:3000)

---

## 📈 Current Status & Known Issues

**✅ What's Working:**
- 9 Agents running in parallel via the decision trail.
- 89 API endpoints serving chat, voice, market, and weather features.
- Sarvam Voice integration reading native Telugu/Hindi text perfectly.
- Compliance rule engine effectively blocking banned pesticides.

**⚠️ Known Issues (In Progress):**
- Groq sometimes fails with strict `json_mode`. Fix applied: Reverted to standard extraction to prevent fallback triggering.
- Occasional translation key mismatches in the UI nav bar.

---

## 🎥 Demo Strategy

If presenting, follow this flow:
1. **Voice-First**: Speak in Telugu (`నమస్కారం, పత్తికి ఎంత ఎరువు వేయాలి?`). System responds with voice.
2. **Multi-Agent Trace**: Open the Decision Trail to show the 9 agents parsing weather, market, and crop intel in parallel.
3. **Compliance Guardrail**: Ask for a *banned pesticide*. Watch the Compliance Guardian actively block it and suggest a safe organic/approved alternative.

---
*KrishiMitra Team | ET GenAI Hackathon 2026*
