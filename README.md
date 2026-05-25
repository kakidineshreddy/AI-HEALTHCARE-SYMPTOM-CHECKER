# AI Healthcare Symptom Checker + Fraud Detection Dashboard

Production-minded full-stack AI monorepo containing two real-world projects:

- **AI Healthcare Symptom Checker**: responsible symptom triage assistant that returns possible conditions, confidence, explanations, follow-up questions, and doctor guidance. It is not a diagnosis system.
- **Fraud Detection Dashboard**: real-time transaction risk scoring dashboard with streaming updates, anomaly detection, analytics, and alerting.

> Healthcare disclaimer: This is not medical advice. Consult a professional.

## Folder Structure

```text
frontend/              Next.js app with 3D landing, chat UI, dashboards
backend/               FastAPI API, auth, services, rate limiting, logging
ml_models/             Training pipelines and model artifact output path
data/                  Dataset instructions and local raw/processed folders
notebooks/             Exploration notebooks placeholder
docker-compose.yml     Local API + PostgreSQL orchestration
```

## Architecture

```text
Client: Next.js + React Three Fiber + Recharts
   |
   | REST + WebSocket
   v
FastAPI API
   |-- routes/healthcare.py -> HealthcareService -> SymptomModelService + LLMExplanationService
   |-- routes/fraud.py      -> FraudService -> FraudModelService + StreamManager
   |-- routes/auth.py       -> JWT auth
   |
   | SQLAlchemy repository layer
   v
PostgreSQL / Supabase

ML training:
Kaggle CSVs -> ml_models training scripts -> serialized artifacts -> backend/app/artifacts
```

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

## API Documentation

When the backend is running:

- Swagger: `http://localhost:8000/docs`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

Important endpoints:

- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/healthcare/predict`
- `POST /api/healthcare/followup`
- `GET /api/healthcare/conditions`
- `GET /api/fraud/transactions`
- `POST /api/fraud/predict`
- `GET /api/fraud/analytics`
- `WS /api/fraud/ws`

## Datasets

Kaggle datasets are not committed because licenses and Kaggle account access vary.

Place downloaded files here:

```text
data/raw/healthcare/symptom_disease.csv
data/raw/healthcare/disease_prediction.csv
data/raw/fraud/creditcard.csv
```

Suggested Kaggle sources:

- Symptom Disease Dataset
- Disease Prediction Using Machine Learning
- Credit Card Fraud Detection Dataset

Then run:

```bash
pip install -r ml_models/requirements.txt
python ml_models/healthcare/train_symptom_model.py
python ml_models/fraud/train_fraud_models.py
```

The backend uses `backend/requirements.txt` for lean API runtime dependencies. Heavy data science packages live in `ml_models/requirements.txt`.

## Local Dev Scripts

On Windows you can start both services with:

```bash
scripts\start-backend.cmd
scripts\start-frontend.cmd
```

## Deployment

- Frontend: Vercel, set `NEXT_PUBLIC_API_URL`
- Backend: Render/AWS, set environment variables from `backend/.env.example`
- Database: Supabase/PostgreSQL, set `DATABASE_URL`
- Artifacts: copy generated `.joblib` model files to `backend/app/artifacts/`

Docker local stack:

```bash
docker compose up --build
```

## Demo Script

1. Open the landing page and show the animated space background and project navigation.
2. Go to Healthcare, enter symptoms such as `fever, cough, fatigue`, and show top condition cards with probabilities.
3. Highlight the visible disclaimer and "when to see a doctor" section.
4. Ask a follow-up question and show the dynamic response.
5. Go to Fraud Dashboard and watch the live transaction stream.
6. Filter by region, inspect risk score bars, fraud alerts, and analytics charts.
7. Explain the architecture: FastAPI routes, ML services, WebSocket stream, PostgreSQL persistence, JWT auth.

## Resume Points

### AI Healthcare Symptom Checker

- Built a responsible AI symptom checker using FastAPI, Next.js, Random Forest-style feature scoring, LLM-ready explanation services, and explainability metadata for top predicted conditions.
- Designed a healthcare-safe UX with multi-condition suggestions, confidence bars, follow-up questioning, escalation guidance, user history, and persistent medical disclaimers.
- Structured a production-ready ML pipeline for Kaggle symptom datasets with artifact loading, fallback inference, modular services, REST APIs, JWT auth, logging, and rate limiting.

### Fraud Detection Dashboard

- Developed a real-time fraud detection dashboard with FastAPI WebSockets, simulated transaction replay, Isolation Forest-style anomaly scoring, supervised risk scoring, and PostgreSQL persistence.
- Created an interactive Next.js analytics UI with live feeds, risk alerts, filters, Recharts visualizations, and a cybersecurity-inspired 3D animated interface.
- Implemented clean full-stack architecture with typed API schemas, service-layer ML isolation, Docker deployment, Supabase/PostgreSQL readiness, and production-oriented error handling.
