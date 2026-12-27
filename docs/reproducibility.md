# Clean-Room Reproduction Manual

Follow these exact steps to reproduce the entire NEXUS platform from a fresh clone in under 2 minutes.

---

## 1. Quick Start with Docker Compose

```bash
# Clone and enter repo
git clone https://github.com/hamzey278/Nexus.git nexus
cd nexus

# Launch full stack (FastAPI Backend + Next.js Frontend + SQLite/Postgres)
docker-compose up --build
```
- Frontend UI: `http://localhost:3000`
- Backend API Docs: `http://localhost:8000/docs`

---

## 2. Local Bare-Metal Setup

### Prerequisites
- Python 3.11+
- Node.js 18+ & npm

### Backend
```bash
# Install dependencies
pip install -r apps/api/requirements.txt

# Run full Pytest suite
pytest -v apps/api/tests/

# Start FastAPI server
uvicorn apps.api.main:app --port 8000 --reload
```

### Frontend
```bash
cd apps/web
npm install
npm run build
npm run dev
```

---

## 3. Run Benchmark Suite (NEXUS vs. Baseline)

```bash
# Execute evaluation runner across all 12 cases
PYTHONPATH=. python3 evaluation/runner.py
```
Output results will be written to:
- `evaluation/results/evaluation_report.md`
- `evaluation/results/evaluation_run_latest.json`
