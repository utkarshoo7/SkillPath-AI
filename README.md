# SkillPath AI

> Repository initialization: documentation is available; the full source package has not yet been pushed.
## An AI-Based Personalized Learning Roadmap Generator

SkillPath AI converts a learning goal into a personalized, hierarchical, prerequisite-aware curriculum. It includes an interactive graph, skill-gap classifications, resources, completion tracking, study history and transparent rule-based adaptation.

**Project team:** Utkarsh Chougule , Mohak Sahare , Harshal Surwase , Neha Patil . Guide: Mr. Chirag V. Patekar. Batch B3, T.Y. B.Tech AI & DS.

## Read this first

Two runtime modes are deliberately distinct:

- **Demo mode (default):** curated Python, Machine Learning and React curricula; no external model or paid API required. The backend, database, progress tracking and planner are real. Other targets receive a clear message rather than fabricated AI results. An offline React interface with an SVG dependency graph is included for this mode.
- **Live mode:** arbitrary free-text target via a configured OpenAI GPT-family API, LangGraph orchestration, schema-validated generation and a versioned graph cache. It requires an API key and the full backend dependencies. The main Vite frontend uses React 18, TypeScript entry point, React Flow and Tailwind utility support.

**Verification recorded in this package:** 125 automated backend tests passed, including simulated provider responses, and the actual Uvicorn HTTP smoke test passed. Package registry access and browser navigation were blocked in the build environment. Live GPT calls, actual LangGraph execution, the npm/Vite build, browser interactions and PostgreSQL/hosting are therefore not verified here. The files include reproducible instructions and test scripts. Do not treat the test count as measured AI accuracy or a claim that all original manual acceptance cases have been executed.

## 1. Quick demo (no API key)

Install Python 3.12 (3.11+ should also work), then extract this ZIP. Open a terminal inside `skillpath-ai/backend`.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-demo.txt
$env:AI_MODE="demo"
$env:SERVE_OFFLINE_UI="1"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**macOS/Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-demo.txt
AI_MODE=demo SERVE_OFFLINE_UI=1 .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**. The local SQLite database is created automatically. The API documentation is at http://127.0.0.1:8000/docs.

Create an account, select a demo example or type `Machine Learning`, enter `Python, basic Statistics`, choose Beginner, enter `2 hours on weekdays and 5 hours on Sunday`, and generate a roadmap. The seeded demo estimates 42 hours over 3 weeks (15 hours/week), with six unresolved learning tasks. Select Regression to inspect its locked prerequisites. Complete Statistics and Linear Algebra, then log study activity for Regression. Complete the remaining eligible tasks to reach 100%. Save another roadmap and confirm that progress is separate. The demo works without npm; its bundled React 16 libraries are for local testing only, not the main deployment frontend.

## 2. Full project locally (React Flow + LangGraph + OpenAI)

Requirements: Python 3.12, Node.js 22 LTS or compatible, npm, an OpenAI API account with API access and available billing/quota. ChatGPT subscription alone does not provide API credits.

**Backend:** in `backend/`, create a virtual environment, then install:

```bash
python -m pip install -r requirements.txt
```

Use the virtual environment's Python. Copy `.env.example` to `.env` and edit it (PowerShell: `Copy-Item .env.example .env`; Bash: `cp .env.example .env`).

```dotenv
AI_MODE=live
OPENAI_API_KEY=your_actual_key_here
OPENAI_MODEL=gpt-4.1-mini
DATABASE_URL=sqlite:///./skillpath.db
FRONTEND_URL=http://localhost:5173,http://127.0.0.1:5173
SERVE_OFFLINE_UI=0
```

The default `gpt-4.1-mini` is a documented API model supporting Chat Completions and JSON output. Change `OPENAI_MODEL` to a compatible model actually available to your account; the previously discussed GPT-5.6 name is not hard-coded. API calls use JSON mode, Pydantic validation, graph checks, a bounded retry and a token limit. No fake API responses are substituted in live mode.

```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Frontend:** open another terminal, go to `frontend/`, copy `.env.example` to `.env`, and run:

```bash
npm install
npm run dev
```

Open http://localhost:5173. For a production build, run `npm run build`. Try an arbitrary learning goal such as `Build RAG applications with LangGraph`. Note that learning RAG does not mean the application itself implements a RAG retrieval pipeline.

## 3. Deployment — Railway backend and Vercel frontend

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for exact service root directories, environment variables, PostgreSQL connection and deployment checklist. No actual deployment was performed without your hosting credentials.

## 4. Repository structure

```text
skillpath-ai/
  backend/
    app/
      main.py        FastAPI endpoints, authentication, authorization
      schemas.py     Pydantic input, profile, graph and progress models
      planner.py     LLM prompts, cache, graph checks, gap matching, schedule
      knowledge.py   Demo curricula and curated learning-resource catalog
      db.py          SQLAlchemy tables, password hashing and token storage
    tests/           125 automated tests (includes provider simulations)
    requirements.txt Full backend dependency list
    requirements-demo.txt  Lightweight offline demo dependencies
    Dockerfile / railway.toml
  frontend/
    src/main.tsx     Main React Flow interface entry
    src/ui.js        Shared React UI, topic details, roadmap and tracking
    src/graph-layout.js  Dependency graph layout helpers
    src/offline.js   Local SVG graph fallback
    src/styles.css   Responsive visual styling
    vendor/          MIT-licensed offline React runtime only
    package.json / vite.config.ts / vercel.json
  docs/              Architecture, API, testing evidence and run scripts
```

## 5. Test and validate

In `backend/`, use your virtual environment:

```bash
python -m pip install pytest
python -m pytest -q --junitxml=../docs/backend-test-results.xml
```

From repository root (using the same Python environment):

```bash
python docs/http_smoke.py
```

Browser smoke test on your own computer:

```bash
python -m pip install playwright
python -m playwright install chromium
python docs/browser_smoke.py
```

Set `CHROMIUM_PATH` if you want to use a specific installed Chromium binary. For the main Vite frontend, run `npm run build` and verify the live or demo backend in a browser. Tests use a temporary SQLite database and no paid model calls. `docs/backend-test-results.xml` is the actual JUnit test output from this build. `docs/browser-test-run.txt` records the actual browser blocker.

## 6. Design choices and limitations

- No O*NET, ESCO, FAISS, Sentence Transformers, certifications or full RAG system in V1.
- Hierarchy (contains relationships) and prerequisite graph (must learn first) are separate. NetworkX validates both as acyclic. This verifies structure, not subject-matter truth. GPT-generated educational dependencies remain estimates and may need expert review.
- Generic graph cache keys include normalized target, model and prompt version. User-specific skills and progress stay in separate roadmaps. Changing prompt logic should increment `VERSION` in `planner.py`.
- Resource recommendations come from a small maintained catalog of known documentation, courses and exercises. Links have not been live-checked in this environment. No invented course URLs are generated. New/niche topics may have no catalog match; expand the catalog over time.
- Completion is self-reported; it does not prove mastery. Time is estimated, not guaranteed. If availability is ambiguous the schedule is left flexible. Estimated effort is halved for partial skills as an explicit V1 heuristic.
- Authentication uses scrypt password hashes and expiring opaque bearer tokens, with roadmap ownership checks. Tokens are kept in browser session storage. This is a demonstration-grade app, not a security-audited public service. Before unrestricted public access, add a rate limiter, abuse prevention, email verification/password recovery, backups and migration tooling, monitoring and a review of provider data handling. Keep your API key on Railway only; set a provider spending limit. Do not enter sensitive personal data in the AI fields.
- No claims of actual model accuracy, live link availability, latency, deployment success or user study results are made.

See [SYSTEM_DESIGN.md](docs/SYSTEM_DESIGN.md), [DEPLOYMENT.md](docs/DEPLOYMENT.md), and [TEST_REPORT.md](docs/TEST_REPORT.md).
