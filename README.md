# PromptAutomator

**Safety-aware automation analysis across e-commerce, medical workflows and quantum computing.**

PromptAutomator is an original full-stack implementation for the Prompt Automation Challenge. It uses a React + TypeScript frontend, FastAPI backend, LangChain LCEL orchestration, Gemini structured output and Pydantic validation.

## Capabilities

- **CommerceGuard:** medium-criticality e-commerce feasibility, five automation examples, three risks and three corresponding mitigations.
- **MedGuard:** medical automation feasibility, exactly five pros and five cons, three risks and three matching mitigations, with clinician oversight boundaries.
- **QuantumLens:** low-, medium- and high-criticality feasibility plus five AI and five quantum comparison points.
- Markdown and JSON report export.
- Typed API errors, request validation, response request IDs, configurable model timeout and optional distinct fallback model.
- Automated backend tests and frontend production build in GitHub Actions.

## Architecture

```text
React + TypeScript + Vite
          |
      REST / JSON
          |
FastAPI (validation, routing, safe errors)
          |
Task-specific LCEL pipelines
          |
ChatPromptTemplate | Gemini structured output
          |
Pydantic response validation
          |
Markdown / JSON report response
```

## Requirements

- Python 3.11+
- Node.js 20+
- Gemini API key for live analysis

## Run locally

### 1. Backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add your Gemini key to `backend/.env`, then run:

```bash
uvicorn app.main:app --reload --port 8000
```

API health: http://localhost:8000/api/v1/health  
Interactive API docs (development): http://localhost:8000/docs

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

If the backend is hosted elsewhere, set `VITE_API_BASE_URL` at frontend build time.

## Run tests

```bash
cd backend
pytest
```

Frontend production build:

```bash
cd frontend
npm install
npm run build
```

Tests use deterministic mock runnables; they do not require a Gemini key. Live provider verification must be run separately with a valid key and network access.

## Configuration

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Secret Gemini credential; never expose to the frontend |
| `GEMINI_MODEL` | Primary model name |
| `FALLBACK_MODEL` | Distinct fallback model (default: `gemini-3.5-flash-lite`); set empty to disable |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins |
| `REQUEST_TIMEOUT_SECONDS` | Provider timeout |
| `MAX_QUERY_LENGTH` | Backend prompt length limit |
| `APP_ENV` | `development` or `production` |

## Security and responsible-use notes

- User content is validated and kept separate from system instructions.
- Pattern detection is a supplementary signal, not a complete prompt-injection defense.
- Provider credentials remain on the backend.
- Request bodies are not logged by the application middleware.
- Medical output is informational and does not replace clinical judgment, diagnosis or treatment.
- AI-generated assessments can be incomplete or incorrect. Verify domain-specific claims before operational use.
- Configure production CORS with exact trusted origins and deploy behind HTTPS, an appropriate gateway and managed secrets.

## CI

GitHub Actions runs the backend test suite and frontend production build on pushes and pull requests. A green CI run verifies the tested code paths; it does not guarantee live Gemini availability or a perfect model response.

## License

Choose and add a license before public distribution.

