RL Mastery - Backend (FastAPI)

This is a minimal FastAPI backend skeleton for RL Mastery. It includes:
- SQLAlchemy models and simple DB wiring (default: sqlite dev.db)
- Endpoints: /health, /auth/register, /profile/link, /mmr/fetch, /recommendations
- A small recommendation module and a TRN fetcher helper

Quickstart (local)

1) Create a virtualenv and install:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2) (Optional) Set TRN API key to test real fetch:

```bash
export TRN_API_KEY="your-tracker-network-api-key"
```

3) Run the app:

```bash
uvicorn app.main:app --reload
```

4) API docs available at http://localhost:8000/docs

Notes
- The project defaults to SQLite for quick dev. Set DATABASE_URL to a Postgres connection string (e.g. postgres://user:pw@host:5432/db) in production.
- Do NOT expose TRN_API_KEY to the client. The backend should call tracker.gg and persist MMR entries.
- This skeleton seeds a few training packs on startup for demo purposes.

Next steps (recommended):
- Add authentication (JWT or Cognito integration)
- Use Alembic for migrations
- Harden error handling & validation
- Add tests for the recommendation engine
