# AlgoSense

AI-Powered Adaptive Competitive Programming Coach

AlgoSense is an intelligent competitive programming workspace designed to improve independent algorithmic problem-solving through contextual AI guidance rather than direct solution generation.

## Current Version — V0.1

Minimum Viable Product (MVP)

### Features

- Interactive competitive programming workspace
- Monaco Editor with C++ syntax highlighting
- Context-aware AI coaching using Gemini
- Problem statement, examples and constraints
- AI-generated hints based on the user's current code
- Request validation, loading states and error handling
- LLM response latency measurement

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Styling | Tailwind CSS |
| Code Editor | Monaco Editor |
| Backend | Python, FastAPI |
| LLM | Google Gemini |
| Validation | Pydantic |

## Architecture

Next.js Frontend → FastAPI Backend → Gemini API → Contextual AI Hint

## Local Setup

### Backend

1. Navigate to the backend directory.
2. Create and activate a Python virtual environment.
3. Install dependencies using `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and configure your Gemini API key.
5. Start the server using `python -m uvicorn main:app --reload`.

### Frontend

1. Navigate to the frontend directory.
2. Install dependencies using `npm ci`.
3. Copy `.env.example` to `.env.local`.
4. Start the development server using `npm run dev`.
5. Open http://localhost:3000.

## Current Limitations

- Single hardcoded programming problem
- No code execution engine
- Stateless AI interactions
- No persistent user data
- Variable LLM response latency
- Prompt-based solution leakage prevention

## Development Roadmap

- V0.1 — Full-stack AI coaching MVP
- V0.2 — Sandboxed code execution
- V0.3 — PostgreSQL and persistent sessions
- V0.4 — Progressive hints and structured outputs
- V0.5 — Retrieval-Augmented Generation
- V0.6 — Telemetry and struggle detection
- V0.7 — Agentic workflows
- V0.8 — Knowledge tracing and personalization
- V0.9 — ML-based adaptive coaching
- V1.0 — Production deployment and evaluation