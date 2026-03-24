# KrishiMitra Architecture Document

## System Overview

KrishiMitra is a multi-agent AI agricultural intelligence platform built with a microservices-inspired architecture. The system processes multi-modal inputs (voice, text, images) through 9 specialized agents orchestrated via a central coordinator, with automatic failover across 4 LLM providers (NVIDIA NIM, Groq, Gemini, OpenRouter).

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     FARMER (Mobile/Web PWA)                      │
│  Voice (5 langs) │ Text │ Camera/Image │ Offline Cache           │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS / WebSocket
┌────────────────────────────▼────────────────────────────────────┐
│                    NEXT.JS 14 FRONTEND (Vercel)                  │
│  Chat UI │ Dashboard │ Trace Viewer │ Farm Diary │ i18n (5)     │
└────────────────────────────┬────────────────────────────────────┘
                             │ REST API / WebSocket Stream
┌────────────────────────────▼────────────────────────────────────┐
│                   FASTAPI BACKEND (Render)                       │
│                                                                  │
│  ┌──────────────┐   ┌──────────────────────────────────────┐    │
│  │   INPUT       │   │         ORCHESTRATOR                  │    │
│  │  PROCESSOR    │──▶│  Routes to agents, parallel exec,     │    │
│  │ (Voice/Image/ │   │  retry logic, result aggregation      │    │
│  │  Text/OCR)    │   └──────┬───────┬───────┬───────┬───────┘    │
│  └──────────────┘          │       │       │       │             │
│                     ┌──────▼──┐ ┌──▼───┐ ┌─▼────┐ ┌▼──────┐    │
│                     │  CROP   │ │WEATH-│ │MARKET│ │SCHEME │    │
│                     │DIAGNOS- │ │ER    │ │INTEL │ │ADVISOR│    │
│                     │TICIAN   │ │ANALYZ│ │      │ │       │    │
│                     └────┬────┘ └──┬───┘ └──┬───┘ └───┬───┘    │
│                          └────┬────┘────┬───┘────┬────┘         │
│                          ┌────▼─────────▼────────▼────┐         │
│                          │   COMPLIANCE GUARDIAN       │         │
│                          │  (Organic/Pesticide/MRL/    │         │
│                          │   Environmental checks)     │         │
│                          └────────────┬───────────────┘         │
│                          ┌────────────▼───────────────┐         │
│                          │   ADVISORY GENERATOR       │         │
│                          │  (Synthesis + Translation)  │         │
│                          └────────────┬───────────────┘         │
│                          ┌────────────▼───────────────┐         │
│                          │     AUDIT LOGGER           │         │
│                          │  (Every decision recorded)  │         │
│                          └────────────────────────────┘         │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              MULTI-PROVIDER LLM ROUTER                    │   │
│  │  NVIDIA NIM ←→ Groq ←→ Gemini ←→ OpenRouter             │   │
│  │  (Auto-failover, health tracking, rate limit handling)    │   │
│  └──────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
                             │
        ┌────────────────────┼─────────────────────┐
        ▼                    ▼                     ▼
┌──────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  SUPABASE    │  │  EXTERNAL APIs   │  │  KNOWLEDGE BASE  │
│  PostgreSQL  │  │  Open-Meteo      │  │  ICAR Crop DB    │
│  + pgvector  │  │  Agmarknet       │  │  Pest Database   │
│  + Auth      │  │  Sentinel-2      │  │  Scheme Database │
└──────────────┘  └──────────────────┘  │  Banned Pesticides│
                                         │  Organic Rules   │
                                         └──────────────────┘
```

## Agent Communication

1. **Input Processor** receives raw multi-modal input, detects language, transcribes voice, and classifies intent
2. **Orchestrator** determines which specialist agents are needed and executes them in parallel where possible
3. **Specialist agents** (Crop Diagnostician, Weather Analyzer, Market Intelligence, Scheme Advisor) run independently with their own tools and LLM calls
4. **Compliance Guardian** validates ALL recommendations against regulatory rules before they reach the farmer
5. **Advisory Generator** synthesizes all outputs into a coherent, translated advisory
6. **Audit Logger** records every agent decision with timestamps, inputs, outputs, confidence, and model used

## Error Handling

- **LLM Failover:** Every LLM call tries Primary → Fallback → Emergency providers automatically
- **API Failures:** Weather/market tools use cached data with staleness warnings when APIs fail
- **Agent Failures:** Orchestrator catches individual agent errors and continues with available data
- **Compliance Errors:** On compliance engine failure, maximum caution is applied (only organic-safe recommendations)
- **All errors are logged** in the audit trail with full context for debugging

## Key Design Decisions

1. **Multi-provider architecture** ensures zero downtime — if NVIDIA NIM runs out of credits, Gemini takes over seamlessly
2. **Compliance-first design** — no recommendation reaches the farmer without passing through the Compliance Guardian
3. **Audit-everything approach** — every agent decision is logged for regulatory compliance and trust building
4. **Offline-capable PWA** — farmers in low-connectivity areas can access cached advisories
5. **Voice-first interface** — designed for farmers who may not be comfortable typing
