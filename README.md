# Hybrid Fraud Detection System

A production-grade fraud detection API combining deterministic business rules with machine learning (Logistic Regression). Features JWT authentication, rate limiting, model versioning, Docker deployment, and a simple Flask web frontend.

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy, Pydantic v2
- **Auth:** JWT (python-jose)
- **Rate Limiting:** slowapi (60 req/min)
- **ML:** scikit-learn, joblib
- **Database:** SQLite (dev) / PostgreSQL (prod)
- **Docker:** 3 services — API, Postgres, pgAdmin
- **Frontend (simple):** Flask, HTML

## Architecture

```
┌──────────────┐    ┌──────────────────────────────────────────┐
│  Flask Web   │    │            FastAPI Backend                │
│  Form (app)  │───▶│                                          │
└──────────────┘    │  ┌──────────────┐  ┌──────────────────┐  │
                    │  │   Layer 1    │  │    Layer 2       │  │
┌──────────────┐    │  │ Business     │  │  ML Model        │  │
│   Client     │───▶│  │ Rules (4)    │──▶│  (Logistic Reg)  │  │
│ (cURL/HTTPie)│    │  └──────────────┘  └──────────────────┘  │
└──────────────┘    │         │                    │           │
                    │         ▼                    ▼           │
                    │  ┌────────────────────────────────────┐  │
                    │  │          SQLite / PostgreSQL       │  │
                    │  └────────────────────────────────────┘  │
                    └──────────────────────────────────────────┘
                                   │
                    ┌──────────────┴──────────────┐
                    │         Docker               │
                    │  ┌──────┐ ┌──────┐ ┌──────┐ │
                    │  │ API  │ │Postgres││pgAdmin││
                    │  └──────┘ └──────┘ └──────┘ │
                    └─────────────────────────────┘
```

## Detection Pipeline

### Layer 1 — Business Rules (Hard-coded)

| Rule ID | Condition                                            |
|---------|------------------------------------------------------|
| R1      | Transaction amount > 3× the user's average amount    |
| R2      | Transaction from high-risk country (blocklist)       |
| R3      | Transaction time outside user's typical hours (1AM–5AM) |
| R4      | Multiple transactions to same merchant in <5 minutes |

Any transaction flagged by a Layer 1 rule is immediately rejected. Transactions passing Layer 1 proceed to Layer 2.

### Layer 2 — ML Model (Logistic Regression)

- Feature engineering on transaction metadata (amount, frequency, time, merchant diversity, etc.)
- Pre-trained on synthetically generated data
- Outputs probability score (threshold: 0.7)
- Supports A/B testing and rollback across multiple model versions

## Features

- **Two-tier detection** — Rules + ML hybrid pipeline
- **JWT authentication** — Secure API endpoints
- **Transaction persistence** — All flagged/approved transactions stored in DB
- **Model versioning** — Version metadata for A/B testing and rollback
- **Synthetic data generation** — `ml_pipeline/generate_data.py` for training
- **ML pipeline** — `ml_pipeline/train.py` for training/evaluation
- **Structured logging** — JSON-formatted logs with correlation IDs
- **CORS** — Cross-origin support for web clients
- **Rate limiting** — 60 requests per minute per client
- **Docker Compose** — One-command production deployment
- **Flask web form** — Simple HTML frontend (`app.py`)

## Setup

### Local Development

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) Train the ML model
python ml_pipeline/train.py

# 3. Run the API
uvicorn src.main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` for interactive Swagger documentation.

### Docker (Production)

```bash
docker-compose up --build
```

This starts three services:
| Service   | Port  | Description              |
|-----------|-------|--------------------------|
| API       | 8000  | FastAPI backend          |
| Postgres  | 5432  | Production database      |
| pgAdmin   | 5050  | Database admin interface |

### Running the Flask Web Form

```bash
python app.py
```

Simple HTML form that submits transactions to the FastAPI backend for classification.

## API Endpoints

| Method | Path                     | Auth Required | Description                    |
|--------|--------------------------|---------------|--------------------------------|
| POST   | `/auth/login`            | No            | Obtain JWT token               |
| POST   | `/auth/register`         | No            | Register new user              |
| POST   | `/predict`               | Yes           | Run transaction through pipeline |
| GET    | `/transactions/`         | Yes           | List all transactions          |
| GET    | `/transactions/{id}`     | Yes           | Get transaction details        |
| GET    | `/health`                | No            | Health check                   |

## Project Structure

```
├── app.py                    # Flask web frontend
├── docker-compose.yml        # Docker Compose configuration
├── Dockerfile                # API Docker image
├── requirements.txt          # Python dependencies
├── ml_pipeline/              # Machine learning
│   ├── generate_data.py      # Synthetic data generation
│   ├── train.py              # Model training & evaluation
│   └── models/               # Trained model artifacts (.joblib)
├── src/                      # FastAPI application
│   ├── main.py               # App entry point & routes
│   ├── auth/                 # JWT authentication logic
│   ├── detection/            # Detection pipeline (rules + ML)
│   ├── models/               # SQLAlchemy ORM models
│   ├── schemas/              # Pydantic v2 request/response schemas
│   └── utils/                # Logging, CORS, rate limiting config
└── tests/                    # Test suite
```

## Environment Variables

| Variable          | Default       | Description                        |
|-------------------|---------------|------------------------------------|
| `DATABASE_URL`    | `sqlite:///`  | Database connection string         |
| `SECRET_KEY`      | (generated)   | JWT signing key                    |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 30  | JWT token lifetime           |
| `MODEL_PATH`      | `./ml_pipeline/models/model.joblib` | Path to trained model |
| `RATE_LIMIT`      | `60/minute`   | API rate limit                     |
