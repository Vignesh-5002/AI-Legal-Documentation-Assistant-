# LexiCraft AI — AI-Powered Legal Documentation Assistant

**LexiCraft AI** is a full-stack legal drafting, statutory compliance auditing, and document review application tailored for Indian commercial and civil agreements. It combines **Retrieval-Augmented Generation (RAG)** over Indian statutory provisions with **Gang of Four (GoF)** and **AI Agentic Design Patterns** inside a FastAPI + React (Vite) workspace.

> **Disclaimer:** LexiCraft AI generates structured drafts and plain-language clause explanations grounded in public Indian statutes for educational and drafting-assistance purposes. It does not replace review by an enrolled advocate.

---

## Key Features

- **5 Specialized Legal Agreement Generators**
  - **Rental Agreement** (*Transfer of Property Act, 1882; Registration Act, 1908; Indian Stamp Act, 1899*)
  - **Non-Disclosure Agreement (NDA)** (*Information Technology Act, 2000; Indian Contract Act, 1872; Specific Relief Act, 1963*)
  - **Employment Contract** (*Indian Contract Act, 1872 Sec 27; Copyright Act, 1957 Sec 17; Specific Relief Act, 1963*)
  - **Service Agreement (MSA)** (*Indian Contract Act, 1872 Sec 124–125; Arbitration and Conciliation Act, 1996*)
  - **Partnership Agreement** (*Indian Partnership Act, 1932; Income Tax Act, 1961 Sec 40(b); Arbitration and Conciliation Act, 1996*)
- **Observable 5-Stage Prompt Chaining Pipeline**
  - Visualizes input validation, statutory clause mapping, RAG retrieval, contextual drafting, and autonomous reflection scoring step-by-step.
- **3 Runtime-Switchable AI Strategies (Including 100% Offline Mode)**
  - Run completely offline with the **Deterministic Statutory Rule Engine** (ideal for reliable demos and testing) or switch live in the UI/API to **Google Gemini** or **OpenAI**.
- **Split-Screen Editor, Clause Explainer & Missing-Clause Repair**
  - Edit contracts live, request plain-English explanations of any clause, and one-click append recommended missing statutory clauses.
- **Ground-Truth Benchmark Validation**
  - Mathematically scores generated drafts against registered model agreements (`backend/app/data/real_benchmarks.json`) using TF-IDF cosine similarity, mandatory clause coverage, entity preservation, and statutory citation verification.
- **Professional PDF & DOCX Export**
  - Exports formatted legal documents to `.pdf` (via ReportLab) and editable `.docx` (via `python-docx`).
- **PostgreSQL + Graceful SQLite Fallback**
  - Automatically connects to PostgreSQL (creating the target database if missing) and seamlessly falls back to local SQLite (`legal_assistant_fallback.db`) when PostgreSQL credentials are not configured.
- **Interactive Patterns Showcase (Architecture Inspector)**
  - Built-in modal inspecting live Singleton instance pointers, Factory products, Strategy switching, Observer event streams, and RAG corpus telemetry.

---

## Architecture & Design Patterns

### Software Design Patterns (GoF)

| Pattern | Category | Implementation | Role in LexiCraft AI |
| :--- | :--- | :--- | :--- |
| **Factory** | Creational | [`DocumentFactory`](backend/app/core/factory.py) | Decouples the API/UI from concrete document generators (`RentalAgreementGenerator`, `NDAGenerator`, `EmploymentContractGenerator`, `ServiceAgreementGenerator`, `PartnershipAgreementGenerator`). |
| **Strategy** | Behavioral | [`AIStrategyContext`](backend/app/core/strategy.py) | Encapsulates `DeterministicLegalRuleStrategy`, `GeminiStrategy`, and `OpenAIStrategy` behind `AIModelStrategy` for hot-swapping at runtime. |
| **Singleton** | Creational | [`AIServiceManager`](backend/app/core/singleton.py), [`Settings`](backend/app/config.py), [`DatabaseManager`](backend/app/database.py), [`LegalVectorStore`](backend/app/core/rag.py) | Thread-safe single instances for telemetry, app configuration, DB pools, and the in-memory statutory vector index. |
| **Observer** | Behavioral | [`DocumentSubject`](backend/app/core/observer.py) | Automatically dispatches `DOCUMENT_CREATED`, `DOCUMENT_UPDATED`, and `DOCUMENT_EXPORTED` events to `StorageObserver` (version snapshots), `HistoryObserver` (DB audit trails), and `AuditNotificationObserver`. |

### AI Agentic Patterns

| Pattern | Implementation | Role in LexiCraft AI |
| :--- | :--- | :--- |
| **Retrieval-Augmented Generation (RAG)** | [`LegalVectorStore`](backend/app/core/rag.py) + [`legal_corpus.json`](backend/app/data/legal_corpus.json) | Indexes 15 Indian statutory chunks using TF-IDF (`ngram_range=(1, 2)`) and cosine similarity to ground drafts in real Acts. |
| **Prompt Chaining** | [`PromptChainingPipeline`](backend/app/core/prompt_chain.py) | Breaks drafting into 5 traceable stages: Input Validation → Clause Mapping → RAG Retrieval → Draft Synthesis → Reflection Audit. |
| **Reflection** | [`DocumentReflectionService`](backend/app/core/reflection.py) | Evaluates generated drafts against mandatory statutory clauses, outputs a `0–100` compliance score, flags risks, and suggests repair clauses. |
| **Tool Use** | [`LegalToolRegistry`](backend/app/core/tools.py) | Exposes controlled deterministic tools: `search_legal_database`, `validate_required_fields`, and `calculate_stamp_duty_estimate`. |

---

## Tech Stack

- **Backend:** Python, FastAPI, Uvicorn, SQLAlchemy, Pydantic, scikit-learn, NumPy, ReportLab, python-docx, PyJWT, Passlib/bcrypt, httpx, python-dotenv
- **Database:** PostgreSQL (`psycopg2-binary`) with automatic SQLite fallback
- **Frontend:** React 18, Vite 5, Lucide React, custom Glassmorphism CSS

---

## Project Structure

```text
AI LEGAL/
├── start_app.py                     # Unified launcher for FastAPI backend + Vite frontend
├── .gitignore
├── backend/
│   ├── .env.example                 # Environment variable template (copy to .env)
│   ├── requirements.txt             # Python dependencies
│   ├── run_server.py                # Standalone Uvicorn runner
│   ├── test_suite.py                # Unit test suite covering patterns, RAG, auth, exporters & benchmarks
│   ├── benchmark_test.py            # CLI ground-truth benchmark audit script
│   └── app/
│       ├── main.py                  # FastAPI entrypoint, CORS, startup corpus seeding
│       ├── config.py                # Singleton Settings loader (.env support)
│       ├── database.py              # SQLAlchemy models & Singleton DatabaseManager
│       ├── auth.py                  # Password hashing & JWT token utilities
│       ├── api/
│       │   ├── auth_routes.py       # Register, login, quick-demo-login, /me
│       │   ├── document_routes.py   # Generate, validate, CRUD, explain, suggest, export, benchmark
│       │   ├── pattern_routes.py    # Live GoF & AI pattern telemetry (/api/patterns/overview)
│       │   └── settings_routes.py   # Runtime DB & AI strategy configuration
│       ├── core/
│       │   ├── factory.py           # DocumentFactory & 5 legal document generators
│       │   ├── strategy.py          # AIStrategyContext (Deterministic, Gemini, OpenAI)
│       │   ├── singleton.py         # Thread-safe AIServiceManager
│       │   ├── observer.py          # DocumentSubject & Storage/History/Audit observers
│       │   ├── rag.py               # TF-IDF cosine-similarity statutory vector store
│       │   ├── prompt_chain.py      # 5-stage PromptChainingPipeline
│       │   ├── reflection.py        # Self-critique & missing-clause repair service
│       │   ├── tools.py             # Deterministic legal tools (search, validate, stamp duty)
│       │   ├── benchmark.py         # Ground-truth benchmark comparator
│       │   └── exporter.py          # ReportLab PDF & python-docx DOCX exporters
│       └── data/
│           ├── legal_corpus.json    # 15 Indian statutory knowledge chunks
│           └── real_benchmarks.json # 5 registered model benchmark agreements
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js               # Vite dev server (port 5173) with /api proxy -> :8000
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── api.js                   # Frontend REST client
        ├── index.css                # Dark glassmorphism theme styles
        └── components/
            ├── Navbar.jsx
            ├── DocumentSelector.jsx
            ├── DynamicForm.jsx
            ├── GenerationPipeline.jsx
            ├── DocumentEditor.jsx
            ├── PatternInspectorModal.jsx
            ├── BenchmarkModal.jsx
            ├── ExportModal.jsx
            └── SettingsModal.jsx
```

---

## Getting Started

### Prerequisites

- **Python** 3.10+
- **Node.js** 18+ and **npm**
- *(Optional)* **PostgreSQL** (if omitted, the backend automatically uses local SQLite)

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd "AI LEGAL"
```

### 2. Backend Setup

```bash
cd backend
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

Create your local environment file from the template:

```bash
# Windows (PowerShell)
Copy-Item .env.example .env
# macOS / Linux
# cp .env.example .env
```

Edit `backend/.env` as needed:
- Leave `ACTIVE_STRATEGY=deterministic` to run 100% offline with zero API keys.
- Set `GEMINI_API_KEY` (or `OPENAI_API_KEY`) and `ACTIVE_STRATEGY=gemini` (or `openai`) to use cloud LLMs.
- Leave `POSTGRES_PASSWORD=` blank to use local SQLite automatically, or provide PostgreSQL credentials to use PostgreSQL (`ai_legal_db` is created automatically on startup if missing).

### 3. Frontend Setup

```bash
cd ../frontend
npm install
```

### 4. Run the Application

From the project root, start both the FastAPI backend and the React + Vite frontend with a single command:

```bash
python start_app.py
```

Or run them in separate terminals:

```bash
# Terminal 1 — Backend (http://localhost:8000)
cd backend
python run_server.py

# Terminal 2 — Frontend (http://localhost:5173)
cd frontend
npm run dev
```

Once running:
- **Web App:** http://localhost:5173
- **Interactive API Docs (Swagger UI):** http://localhost:8000/docs

---

## API Overview

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Health check, active DB status, and active AI strategy |
| `POST` | `/api/auth/register` | Register a new user account |
| `POST` | `/api/auth/login` | Authenticate user and return JWT bearer token |
| `POST` | `/api/auth/quick-demo-login` | One-click demo advocate login |
| `GET` | `/api/auth/me` | Inspect currently authenticated user |
| `GET` | `/api/documents/types` | List all 5 `DocumentFactory` schemas and mandatory clauses |
| `POST` | `/api/documents/validate` | Pre-flight schema validation |
| `POST` | `/api/documents/generate` | Run the 5-step RAG + Prompt Chain + Reflection pipeline |
| `GET` | `/api/documents/list` | List recent saved documents |
| `GET` | `/api/documents/{id}` | Retrieve document text, critique, versions, and observer logs |
| `PUT` | `/api/documents/{id}` | Save manual edits and trigger Observer version/audit logging |
| `POST` | `/api/documents/explain-clause` | Plain-English clause explanation |
| `POST` | `/api/documents/suggest-clause` | Generate repair text for a missing statutory clause |
| `GET` | `/api/documents/{id}/export?format=pdf\|docx` | Download formatted PDF or DOCX |
| `GET` | `/api/documents/benchmarks/list` | List registered ground-truth benchmark standards |
| `POST` | `/api/documents/{id}/benchmark-validate` | Score a generated draft against its benchmark standard |
| `GET` | `/api/patterns/overview` | Live introspection data for GoF and AI design patterns |
| `GET` / `POST` | `/api/settings/status`, `/api/settings/update` | Inspect and update DB credentials / AI strategy at runtime |

---

## Testing & Verification

Run the automated backend unit test suite:

```bash
cd backend
python -m unittest test_suite.py -v
```

Run the standalone ground-truth benchmark validation audit:

```bash
cd backend
python benchmark_test.py
```

Build the production frontend bundle:

```bash
cd frontend
npm run build
```
