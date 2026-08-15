✈️ TripAI — Multi-Agent AI Travel Planning System

TripAI is a LangGraph-based multi-agent travel planning system that converts a natural-language travel request into a structured, verified travel plan.

It separates travel planning into specialized agents for flights, hotels, and itinerary research, connects those agents to external providers through MCP, validates retrieved data before synthesis, and exposes the workflow through FastAPI + Streamlit.

🏗️ Architecture

User
  │
  ▼
Streamlit UI
  │
  ▼
FastAPI /api/v1/trips
  │
  ▼
LangGraph Workflow
  │
  ▼
Supervisor Agent
  │
  ▼
Requirement Parser
  │
  ├───────────────────────┬────────────────────────┐
  │                       │                        │
  ▼                       ▼                        ▼
Flight Agent          Hotel Agent           Itinerary Agent
  │                       │                        │
  ▼                       ▼                        ▼
Flight MCP             Hotel MCP          Remote Tavily MCP
  │                       │                        │
  ▼                       ▼                        ▼
Aviationstack          Hotelbeds          Web Research
  │                       │                        │
  ▼                       ▼                        ▼
Normalize + Verify    Normalize + Verify    Relevance + Coverage
  │                       │                        │
  ▼                       ▼                        ▼
Rank Flights          Rank Hotels          Research Context
  │                       │                        │
  └───────────────────────┴────────────────────────┘
                          │
                          ▼
                     Aggregator
                          │
                          ▼
              Compact Structured Context
                          │
                          ▼
                  Grounded Synthesis
                          │
                          ▼
              Final Response Validator
                          │
                    ┌─────┴─────┐
                    │           │
                   Pass        Fail
                    │           │
                    │        Regenerate
                    │           │
                    └─────┬─────┘
                          ▼
                    Trip Response
                          │
                          ▼
                    Streamlit UI

The workflow separates orchestration, provider access, verification, and final response generation rather than letting one LLM perform the entire workflow.

🚀 Key Features

Multi-Agent Orchestration

LangGraph coordinates specialized agents and allows Flight, Hotel, and Itinerary branches to execute independently.

Flight Agent

Handles planned/future and realtime/current flight requests.

Realtime/current searches use Aviationstack.

Future flight searches currently use the project's mock/development flight path.

Normalizes and verifies returned flight data.

Ranks flight options.

Hotel Agent

Uses the live Hotelbeds provider through the Hotel MCP server.

Validates destination, stay dates, and returned hotel data.

Preserves the provider-supplied currency exactly.

Ranks hotel options using available price, rating, and location information.

Itinerary Agent

Uses Tavily through a remote MCP server for destination research.

Research can cover attractions, culture/history, food, neighborhoods, activities, transportation, and day-trip options.

Verifies destination relevance and research coverage.

Can retry research when retrieved information is insufficient.

Grounded Synthesis

The final synthesis layer is intentionally constrained to use the supplied verified information. It should not invent:

hotels

flights

prices

currencies

restaurants

activities

schedules

transport details

unsupported itinerary details

Final Response Validation

A final validation layer checks important consistency rules such as:

requested sections

itinerary coverage

date consistency

hotel check-in/check-out

provider currency preservation

Observability

LangSmith is used for tracing the LangGraph workflow, LLM calls, tool execution, metadata, and latency analysis.

🔌 MCP Architecture

TripAI uses MCP to separate agent logic from external provider integrations.

Flight Agent
    │
    ▼
Flight MCP Server
    │
    ▼
Aviationstack

Hotel Agent
    │
    ▼
Hotel MCP Server
    │
    ▼
Hotelbeds

Itinerary Agent
    │
    ▼
Remote Tavily MCP
    │
    ▼
Tavily Web Research

This keeps the agents focused on decision-making while MCP handles tool/provider access.

🧰 Tech Stack

Layer

Technology

Frontend

Streamlit

API

FastAPI

Orchestration

LangGraph

LLM Framework

LangChain

Tool Protocol

MCP / FastMCP

Flight Provider

Aviationstack

Hotel Provider

Hotelbeds

Web Research

Tavily Remote MCP

Observability

LangSmith

Database Infrastructure

PostgreSQL

Cache Infrastructure

Redis

Deployment

Docker / Docker Compose

Python Package Manager

uv

📁 Project Structure

TripAI/
│
├── app/
│   ├── agents/
│   │   ├── supervisor/
│   │   ├── flight/
│   │   ├── hotel/
│   │   └── itinerary/
│   │
│   ├── graph/
│   │   ├── graph.py
│   │   ├── state.py
│   │   ├── nodes.py
│   │   └── synthesizer.py
│   │
│   ├── mcp/
│   │   ├── registry.py
│   │   └── servers/
│   │
│   ├── api/
│   ├── db/
│   ├── models/
│   └── utils/
│
├── migrations/
├── tests/
├── ui/
│
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
├── alembic.ini
├── .env.example
├── README.md
└── requirements.txt

🐳 Docker Architecture

The local Compose deployment contains the main application and supporting services:

tripai-api
flight-mcp
hotel-mcp
streamlit
postgres
redis

Typical exposed ports:

FastAPI       → 8000
Flight MCP    → 8001
Hotel MCP     → 8002
Streamlit     → 8501
PostgreSQL    → 5432
Redis         → 6379

⚙️ Setup

1. Clone

git clone https://github.com/<your-username>/tripai.git
cd tripai

2. Create environment file

cp .env.example .env

On Windows PowerShell:

Copy-Item .env.example .env

Add your own provider credentials to .env.

Never commit .env to GitHub.

3. Build and start

docker compose build
docker compose up -d

4. Check services

docker compose ps

5. Open the application

Streamlit:
http://localhost:8501

FastAPI:
http://localhost:8000

FastAPI docs:
http://localhost:8000/docs

🔑 Environment Variables

Use .env.example as the source of truth for required variables. The project uses credentials/configuration for services such as:

GROQ_API_KEY=
HOTELBEDS_API_KEY=
HOTELBEDS_SECRET=
AVIATIONSTACK_API_KEY=

LANGSMITH_TRACING=true
LANGSMITH_API_KEY=
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_PROJECT=tripAI

DATABASE_URL=
REDIS_URL=

Do not commit real secrets.

🧪 Testing

Run the complete test suite:

uv run python -m pytest -s

Run a specific end-to-end test:

uv run python -m pytest tests/graph/test_flight_end_to_end.py -s

Some tests depend on external providers and can therefore be affected by:

provider quotas

rate limits

network availability

external API changes

Provider-dependent tests should be separated from deterministic unit tests as the project evolves.

🔍 Observability with LangSmith

TripAI uses LangSmith to trace the workflow and inspect:

LangGraph execution

agent calls

MCP/tool execution

LLM calls

token usage

latency

provider metadata

failure points

LangSmith tracing was particularly useful during development for identifying final synthesis as a major latency bottleneck in some runs.

⚠️ Current Limitations

TripAI is a working AI engineering project, not a fully production-scale booking platform.

Future Flight Data

Realtime/current flight requests use Aviationstack, but future planned flight searches currently use the project's mock/development flight path. Therefore future flight availability and pricing are not fully live.

External Provider Dependency

Aviationstack, Hotelbeds, Tavily, and LLM providers can introduce:

rate limits

quotas

latency

outages

incomplete results

Hotel Coverage

Hotelbeds availability depends on provider coverage and inventory for the requested destination and dates.

Itinerary Research

Tavily is an external web-research layer. Retrieved information can be incomplete or geographically irrelevant, so relevance and coverage verification are required.

Latency

End-to-end latency can be significant on some requests. During development, LangSmith traces showed final LLM synthesis becoming the dominant bottleneck for some runs.

Currency Conversion

Hotel provider currencies are preserved as returned. Automatic FX conversion is not currently implemented because no dedicated exchange-rate provider is wired into the system.

No Booking / Payment

TripAI currently supports:

search

research

ranking

verification

itinerary planning

It does not currently perform:

flight booking

hotel booking

payment processing

Persistence / Caching

PostgreSQL and Redis are included in the infrastructure, but the current core travel-planning path does not depend on them for one-shot trip generation. They are available for future persistence, caching, sessions, analytics, and related production features.

Robustness

Highly ambiguous prompts, unsupported destinations, unusual date expressions, and incomplete provider research still require additional hardening.

🎯 Example Prompts

Realtime / all-live-provider example

Plan a 3-day trip from Delhi to Mumbai starting today.
Find current live flights, live hotel availability, and create
a food and sightseeing itinerary using current web research.
Do not use mock or fallback data.

Expected provider paths:

Flight    → Aviationstack
Hotel     → Hotelbeds
Itinerary → Tavily Remote MCP

Future / development flight path

I want to travel from Delhi to Tokyo from 2026-09-15 to 2026-09-20.
Find flights, hotels and create a food and culture itinerary.

Current expected paths:

Flight    → Future/mock development path
Hotel     → Hotelbeds
Itinerary → Tavily Remote MCP

🧠 Engineering Lessons

Building TripAI highlighted several practical AI engineering challenges:

Multi-agent systems need explicit state and clear responsibility boundaries.

Tool access should be isolated from agent reasoning.

Successful API calls do not guarantee useful results; verification is necessary.

Retrieval quality directly affects downstream synthesis quality.

Grounding should not be sacrificed simply to make responses look more complete.

Latency should be profiled using traces rather than optimized by guesswork.

External provider failures need to be handled separately from application logic failures.

A robust AI system should prefer verified incompleteness over confident fabrication.

🔮 Future Improvements

Possible next improvements include:

Live future-flight provider integration

Adaptive multi-query itinerary research

Stronger destination and airport resolution

Hotel/flight recommendation scoring

Redis-based provider caching with TTLs

PostgreSQL-backed trip history and persistence

Larger automated evaluation datasets

Streaming intermediate workflow status

Booking and payment integrations

👨‍💻 Project

TripAI — Multi-agent AI travel planning system built to explore production-oriented GenAI architecture, MCP-based tool integration, verification, observability, and grounded generation.