# AlgoSense

**AI-Powered Adaptive Competitive Programming Coach**

AlgoSense is an intelligent competitive programming platform designed to help programmers develop algorithmic problem-solving skills through contextual AI guidance, automated code evaluation, and personalized learning.

Unlike conventional coding platforms, AlgoSense aims to understand a programmer's implementation, execution results, mistakes, and learning progress to provide targeted assistance without directly revealing complete solutions.

**Current Version: v0.2.0**

## Features

### Practice Workspace
- Interactive Monaco code editor with C++ syntax highlighting.
- Structured problem statements, examples, and constraints.
- Custom input and output interface.
- Integrated AI coding coach.

### Code Execution and Evaluation
- Sandboxed C++ execution through Judge0.
- Automated public and hidden test case evaluation.
- Accepted, Wrong Answer, Compilation Error, Time Limit Exceeded, and Runtime Error verdicts.
- Execution time and memory reporting.
- Compiler diagnostics and standard error reporting.
- Interactive submission results and test case navigation.

### Execution-Aware AI Coach
- Contextual hints powered by Google Gemini.
- Source code and problem-aware analysis.
- Execution verdict and compiler diagnostic awareness.
- Guidance based on failed public test cases.
- Hidden test data redaction.
- Stale execution context detection.
- Source-specific AI hint snapshots.
- Progressive assistance without directly revealing complete solutions.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Styling | Tailwind CSS |
| Code Editor | Monaco Editor |
| Backend | FastAPI, Python |
| AI Model | Google Gemini |
| Code Execution | Judge0 |
| HTTP Client | HTTPX |
| Validation | Pydantic |

## Architecture

```text
Next.js Practice Workspace
        |
        | REST API
        v
    FastAPI Backend
        |
        +-- Code Execution Service --> Judge0
        |
        +-- Submission Evaluator ----> Judge0
        |
        +-- AI Coaching Service -----> Gemini
```

The frontend associates execution results with the exact source code that produced them. Matching execution evidence is forwarded to the AI coach to support contextual debugging and algorithmic guidance.

## Local Setup

### Backend

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` as a template and configure your Gemini API key.

Start the backend:

```bash
python -m uvicorn main:app --reload
```

Backend: http://127.0.0.1:8000

API Documentation: http://127.0.0.1:8000/docs

### Frontend

```bash
cd frontend
npm install
```

Create `.env.local` using `.env.example` as a template.

Start the frontend:

```bash
npm run dev
```

Frontend: http://localhost:3000

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | API information |
| GET | /health | Backend health check |
| POST | /hint | Generate contextual AI guidance |
| POST | /run | Execute code with custom input |
| POST | /submit | Evaluate code against test cases |

## Development Roadmap

- [x] v0.1 — Basic AI coding coach MVP
- [x] v0.2 — Code execution and execution-aware AI
- [ ] v0.3 — PostgreSQL persistence and database-backed learning history
- [ ] v0.4 — Progressive hint engine and structured AI responses
- [ ] v0.5 — Retrieval-Augmented Generation using pgvector
- [ ] v0.6 — Behavioral telemetry and struggle detection
- [ ] v0.7 — Agentic AI workflows using LangGraph
- [ ] v0.8 — Knowledge tracing and concept graphs
- [ ] v0.9 — Machine learning-powered adaptive recommendations
- [ ] v1.0 — Production deployment, security, and evaluation

## Current Limitations

- Single predefined practice problem.
- No persistent user accounts or submission history.
- Execution and hint snapshots are stored in frontend memory.
- Sequential test case evaluation.
- Dependence on external Judge0 and Gemini services.
- Client-provided execution evidence is not independently authenticated.

## Project Status

AlgoSense is under active development using an iterative, MVP-first approach. Each release introduces a functional capability while preserving the existing end-to-end workflow.