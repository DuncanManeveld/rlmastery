RL Mastery - Monorepo (Backend + Frontend)

This repository contains a minimal starter for the RL Mastery project: a FastAPI backend and a React (Vite) frontend.

Structure:
- backend/: FastAPI service (app/)
- frontend/: Vite + React frontend

Quickstart (dev):

1) Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# optionally set TRN_API_KEY to test real TRN calls
uvicorn app.main:app --reload
```

2) Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the frontend (vite will show the URL) and backend docs at http://localhost:8000/docs

Deployment notes:
- Backend can be packaged with AWS Lambda using a container image (or Mangum adapter) or deployed to Fargate/ECS.
- Frontend can be built and hosted on S3 + CloudFront.
- Keep TRN_API_KEY and DB credentials in Secrets Manager and do not expose them to the client.

Next recommended steps:
- Add authentication and JWT-based protected endpoints.
- Add Alembic for DB migrations and point DATABASE_URL to PostgreSQL (Aurora Serverless recommended).
- Expand recommendation engine and wire training pack library (seed or admin ingestion from CSV).
- Add unit tests for recommendation logic.
# rlmastery
