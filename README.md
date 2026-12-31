# AlgoSense

**A C++ practice workspace with execution-aware, retrieval-augmented AI coaching and persistent practice sessions.**

AlgoSense connects a hint to the code that prompted it. Run a solution, ask for a nudge, then keep editing while Gemini responds. If the code changes, the workspace flags the earlier context. Reopen an attempt to compare the saved editor buffer, individual submissions and the code behind each hint.

**Current Version: v0.5.0**

AlgoSense v0.5 introduces hint-level-aware semantic retrieval, a curated algorithmic knowledge base, incremental embedding ingestion and persistent retrieval metadata using PostgreSQL and pgvector.

AlgoSense v0.4 introduces structured, progressive AI coaching,
hybrid mistake classification, context-aware hint progression,
response guardrails and persistent coaching metadata.

AlgoSense v0.3 introduces persistent practice sessions, automatic
code saving, historical submission review, AI hint history and
configurable execution providers.

End-to-end execution and submission evaluation have been verified
using Wandbox in the local development environment.

## Practice workflow

| Action | What happens |
| --- | --- |
| Open a problem | Resume the active session or start a new attempt. The included problem is Two Sum. |
| Edit | Save the latest C++ source after a short pause. Check the save indicator before leaving. |
| Run Code | Execute custom input. A successful run leaves the session active. |
| Ask for a hint | Choose Nudge, Direction, Approach, Implementation or Walkthrough, subject to progression policies. Review structured coaching feedback alongside its source snapshot and retrieved knowledge references when available. |
| Submit | Evaluate cases in order and stop at the first failure. An accepted submission completes the session. |
| Abandon | Close an unfinished attempt and preserve its history for review. |

## Architecture

```mermaid
flowchart TD
    UI[Next.js · React · Monaco] --> API[FastAPI · Pydantic]
    API --> Services[Practice and history services]
    Services --> ORM[SQLAlchemy repositories]
    ORM --> DB[(PostgreSQL)]
    API --> Eval[Submission evaluator]
    Eval --> Router[Execution provider selection]
    API -->|Custom run| Router
    Router --> Judge[Judge0]
    Router --> Wand[Wandbox adapter]
    API --> Coach[Hint service]
    Coach --> Retrieval[Semantic retrieval service]
    Retrieval --> Embeddings[Gemini embeddings]
    Retrieval --> DB
    Coach --> Gemini[Google Gemini]
    Knowledge[Markdown knowledge base] --> Ingestion[Knowledge ingestion]
    Ingestion --> Embeddings
    Ingestion --> DB
```

The frontend uses TypeScript and Tailwind CSS. The backend uses HTTPX for execution requests and Alembic for database migrations. Each problem has test cases and practice sessions. Each session owns its submissions and hints. A database constraint allows one active attempt per user and problem.

## Local setup on Windows

Use Python 3.11 or newer, Node.js with npm, Git and a running PostgreSQL server with psql. The development database used PostgreSQL 18. Install pgvector on the PostgreSQL server before applying migrations. Run the following commands from a fresh clone.

```powershell
git clone https://github.com/henilShah110/AlgoSense.git
Set-Location AlgoSense
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
python -m pip check
```

For a new local database, connect as a PostgreSQL administrator with `psql -U postgres`. Skip creation if you already have a suitable database and role. Run these commands in psql.

```sql
CREATE ROLE algosense_user LOGIN;
\password algosense_user
CREATE DATABASE algosense OWNER algosense_user;
\c algosense
CREATE EXTENSION IF NOT EXISTS vector;
\q
```

For an existing database, connect using `psql -U postgres -d algosense` and execute `CREATE EXTENSION IF NOT EXISTS vector;` if the extension has not already been enabled.

### Backend

From the repository root, create your local configuration once.

```powershell
Set-Location backend
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Edit `backend/.env`. Keep credentials out of Git and the frontend.

| Setting | Purpose |
| --- | --- |
| DATABASE_URL | Use `postgresql+psycopg://algosense_user:PASSWORD@localhost:5432/algosense`. URL-encode special characters in the password. |
| GEMINI_API_KEY, GEMINI_MODEL | Set your own key and a model available to your account for live hints. |
| RUN_EXECUTION_PROVIDER | Select `judge0` or `wandbox` for custom runs. |
| SUBMIT_EXECUTION_PROVIDER | Select the provider for judged cases separately. The template defaults to `judge0`. |
| JUDGE0_API_URL, JUDGE0_LANGUAGE_ID | Point to a working Judge0 instance and a C++ compiler ID supported by that instance. |
| WANDBOX_COMPILER | The tested compiler is `gcc-13.2.0`. |

For the verified local development configuration, use:

```env
RUN_EXECUTION_PROVIDER=wandbox
SUBMIT_EXECUTION_PROVIDER=wandbox
WANDBOX_COMPILER=gcc-13.2.0
```

Judge0 remains available as an alternative execution provider.

Restart the backend after changing the provider configuration.
External execution services receive submitted source code and
test inputs. Review their usage policies before deploying publicly
or using confidential test cases.

Run the following commands from `backend` against your development database.

```powershell
python -m alembic upgrade head
python -m alembic current
python -m scripts.seed_problems
python -m scripts.ingest_knowledge
python -m uvicorn main:app --reload
```

Visit [API documentation](http://127.0.0.1:8000/docs) and check [the problem list](http://127.0.0.1:8000/problems).

### Frontend

Open a second terminal at the repository root. Check that the API address in `frontend/.env.local` points to the running backend.

```powershell
Set-Location frontend
if (!(Test-Path .env.local)) { Copy-Item .env.example .env.local }
npm ci
npm run dev
```

Open [Practice](http://localhost:3000/practice). Edit the starter code, wait for Saved and reload. The active attempt should reopen with your edit.

## API guide

| Area | Routes |
| --- | --- |
| Service | GET / and GET /health |
| Problems | GET /problems and GET /problems/{id} |
| Sessions | POST /sessions, GET /sessions, GET /sessions/{id} |
| Editor and lifecycle | PATCH /sessions/{id}/code and POST /sessions/{id}/abandon |
| Execution | POST /run and POST /submit |
| History | GET /submissions and GET /submissions/{id} |
| Coaching | POST /hint, GET /hints and GET /hints/{id} |

Use the active session ID to associate requests with an attempt. A standalone run without a session ID can execute without creating a history record.

## Verification

Use a dedicated development or test database. From `backend` with the virtual environment active, run the local checks.

```powershell
python -m alembic check
$checks = @(
  "db", "models", "schema", "repository", "problem_api",
  "session_api", "submission_api", "hint_api", "execution_context",
  "execution_provider", "wandbox_executor",
  "embeddings", "knowledge_parser", "retrieval", "rag_coaching",
  "coaching_engine", "coaching_safety", "structured_hint_api"
)
foreach ($check in $checks) {
    python "test_$check.py"
    if ($LASTEXITCODE -ne 0) { throw "Failed check $check" }
}
```

Live scripts are separate. `test_wandbox_evaluator.py` sends synthetic cases to Wandbox. `test_judge0.py`, `test_evaluator.py` and `test_llm.py` can contact external services. Review provider configuration and quotas before running them.

From `frontend`, run the static checks and production build.

```powershell
npx tsc --noEmit
npm run lint
npm run build
```

## Limitations and data handling

- Local single-user workflow. Authentication and multi-user isolation remain future work.
- Source code and input go to the configured execution service. Hints send code and relevant context to Gemini. Use non-sensitive examples.
- Hidden case details are removed from client-facing results. The execution provider still receives the inputs. Review provider terms before using private tests.
- Wandbox output comparison normalizes line endings and trailing whitespace. Its observed responses omit runtime and memory. Missing measurements display as N/A. Compiler error classification is heuristic.
- The evaluator runs cases sequentially. Provider availability affects execution. A provider error does not establish that a solution is wrong.
- Retrieval queries may send relevant coaching context to the configured embedding provider. Retrieved references are not proof of correctness.
- Execution context supplied by the client is advisory. The current implementation does not independently authenticate that evidence.

## v0.4.0 — Intelligent AI Coaching

AlgoSense introduces a progressive, execution-aware AI
coaching engine designed to encourage independent
competitive programming problem-solving.

### Key Features

- Five progressive assistance levels:
  Nudge, Direction, Approach, Implementation, Walkthrough.
- Structured LLM responses validated using Pydantic.
- Hybrid rule-based and LLM-driven mistake classification.
- Context-aware coaching using previous hint history.
- Socratic questioning and algorithm complexity estimation.
- Level-specific response policies and output guardrails.
- Evidence-aware fallback responses.
- PostgreSQL persistence of structured coaching metadata.
- Session-aware hint progression and frontend history restoration.

### AI Evaluation

Model: Gemini 3.1 Flash-Lite

| Metric | Baseline | Optimized |
|---|---:|---:|
| Classification accuracy | 60% | 100% |
| Model-dependent classification accuracy | 50% | 100% |
| Guardrail fallback rate | 33.33% | 0% |
| Request success rate | 100% | 100% |
| Mean latency | 1.391s | 1.354s |
| P95 latency | 1.635s | 1.592s |

The results are from a preliminary six-case evaluation
covering five labeled mistake-classification cases,
including two model-dependent classification cases.

Run the benchmark from the backend directory:

```powershell
python evaluate_coaching.py
```

These results are preliminary and do not establish general
model accuracy or guaranteed semantic solution-leakage
prevention.

### Known Limitations

- Heuristic guardrails cannot guarantee complete prevention
  of solution leakage.
- Hint progression is currently history-based rather than
  proficiency-based.
- LLM confidence scores are not statistically calibrated.
- Automatic LLM model fallback is not yet implemented.
- The legacy hint API does not enforce structured progression.

## Retrieval-Augmented AI Coaching (v0.5.0)

AlgoSense integrates Retrieval-Augmented Generation (RAG) into its progressive AI coaching pipeline. The system retrieves relevant algorithmic knowledge from a curated competitive programming knowledge base before generating structured coaching responses.

### Retrieval architecture

```mermaid
flowchart TD
    A[Student code and question] --> B[Coaching context]
    B --> C[Progressive hint policy]
    C --> D[Retrieval query construction]
    D --> E[Gemini query embedding]
    E --> F[PostgreSQL and pgvector]
    F --> G[Hint-level filtering]
    G --> H[Cosine similarity ranking]
    H --> I[Retrieved knowledge context]
    I --> J[Structured Gemini coaching]
    C --> J
    J --> K[Response validation and guardrails]
    K --> L[Hint and retrieval persistence]
    L --> M[Frontend coaching card]
```

### Knowledge pipeline

- Curated Markdown knowledge documents
- Structured parsing and bounded chunk sizes
- Deterministic chunk identifiers
- Content-hash-based change detection
- Incremental embedding generation
- Idempotent database ingestion
- Hint-level-aware semantic retrieval
- Retrieval metadata and reference history
- Graceful degradation when retrieval is unavailable

### Retrieval configuration

| Parameter | Configuration |
|---|---|
| Embedding model | gemini-embedding-001 |
| Embedding dimensions | 768 |
| Vector database | PostgreSQL + pgvector |
| Similarity metric | Cosine similarity |
| Minimum similarity | 0.65 |
| Maximum retrieved chunks | 3 |
| Initial knowledge chunks | 20 |
| Knowledge topics | 7 |
| Hint levels | 5 |

### Supported knowledge topics

- Arrays
- Search
- Graphs
- Dynamic programming
- Time complexity
- Debugging
- Stacks

### Database setup and knowledge ingestion

Follow the pgvector installation, database migration and knowledge ingestion commands in [Local setup on Windows](#local-setup-on-windows). With the backend environment configured, ingestion can be repeated using:

```powershell
python -m scripts.ingest_knowledge
```

Repeated ingestion skips unchanged knowledge chunks, avoiding unnecessary embedding generation requests.

### Retrieval evaluation

```powershell
python evaluate_retrieval.py --min-similarity 0.65
```

Initial retrieval benchmark using seven relevant queries and one unrelated query:

| Metric | Result |
|---|---:|
| Successful requests | 8/8 |
| Topic-level Hit@3 | 100% |
| Mean Reciprocal Rank | 1.000 |
| Hint-level eligibility | 100% |
| Unrelated query rejection | 1/1 |
| Mean retrieval latency | 446.5 ms |

The selected similarity threshold reduced retrieved chunk count by 33.3% compared with a threshold of 0.55 while preserving topic-level Hit@3 on this dataset.

### Comparative coaching evaluation

```powershell
python evaluate_rag.py
```

Six paired evaluation cases were executed using `gemini-3.1-flash-lite` with retrieval enabled and disabled.

| Metric | Baseline | RAG |
|---|---:|---:|
| Successful requests | 6/6 | 6/6 |
| Classification accuracy | 5/5 | 5/5 |
| Guardrail fallback rate | 0% | 0% |
| Returned guardrail pass rate | 100% | 100% |
| Mean latency | 1189 ms | 1462 ms |
| Median latency | 1193 ms | 1498 ms |

RAG introduced approximately 273 ms of additional mean end-to-end latency across the paired evaluation.

No retrieved knowledge chunks exceeded the permitted hint level during the evaluation.

These results represent a small curated benchmark. Broader generalization and improvements in educational quality require additional evaluation. The benchmark does not demonstrate an improvement in classification accuracy over the baseline.

Retrieved references describe the context supplied to the model and do not independently verify every generated claim.

### Testing

From the backend directory:

```powershell
python test_embeddings.py
python test_knowledge_parser.py
python test_retrieval.py
python test_rag_coaching.py
python test_coaching_engine.py
python test_coaching_safety.py
python test_hint_api.py
python test_structured_hint_api.py
```

Review API credentials, database configuration and provider quotas before running tests or benchmarks that contact external services.

### Future improvements

- Expanded competitive programming knowledge corpus
- Hybrid lexical and semantic retrieval
- Retrieval reranking
- Larger held-out evaluation datasets
- Adaptive student-level personalization
- Retrieval quality and latency monitoring

## Roadmap

| Milestone | Focus | Status |
| --- | --- | --- |
| v0.1–v0.2 | AI coaching, execution and contextual feedback | Completed |
| v0.3 | Persistent sessions, history and configurable execution | Completed |
| v0.4 | Structured AI coaching, mistake classification and guardrails | Completed |
| v0.5 | Semantic retrieval and pgvector integration | Completed |
| v0.6–v0.7 | Struggle detection and coaching workflows | Planned |
| v0.8–v0.9 | Knowledge tracing and adaptive recommendations | Planned |
| v1.0 | Deployment, security and evaluation | Planned |
