<div align="center">

# 🏥 Insurance Premium Prediction API

**Production-grade Machine Learning API — FastAPI · Docker · AWS · MLOps**

[![CI](https://github.com/rafilovestosuffer/Fast_api_with_docker_and-_aws/actions/workflows/ci.yml/badge.svg)](https://github.com/rafilovestosuffer/Fast_api_with_docker_and-_aws/actions/workflows/ci.yml)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat&logo=docker&logoColor=white)](https://docker.com)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.6-F7931E?style=flat&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![MLflow](https://img.shields.io/badge/MLflow-Tracked-0194E2?style=flat&logo=mlflow)](https://mlflow.org)
[![Terraform](https://img.shields.io/badge/Terraform-IaC-7B42BC?style=flat&logo=terraform)](https://terraform.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=flat)](LICENSE)

> Given basic user data, this API instantly predicts whether a person falls into a **Low**, **Medium**, or **High** insurance premium category — backed by a trained ML model, protected by auth & rate limiting, fully observable via Prometheus + Grafana, and deployable to AWS with a single Terraform command.

[Quick Start](#-quick-start) • [API Reference](#-api-reference) • [How It Works](#-how-it-works) • [Docker](#-docker) • [Monitoring](#-monitoring) • [AWS Deployment](#-aws-deployment) • [Project Structure](#-project-structure)

</div>

---

## ✨ What's Inside

| Layer | Technology | Purpose |
|-------|-----------|---------|
| API | FastAPI + Uvicorn | Async REST API with OpenAPI docs |
| ML | scikit-learn RandomForest | Premium category prediction |
| Validation | Pydantic v2 | Input validation + feature engineering |
| Config | Pydantic Settings | Env-based configuration |
| Logging | Loguru | Structured JSON logs with request tracing |
| Security | API Key + slowapi | Auth + rate limiting (60 req/min) |
| Metrics | Prometheus + Grafana | Real-time API performance dashboards |
| ML Tracking | MLflow | Experiment tracking, model versioning |
| Containers | Docker + Compose | Multi-stage build, non-root, healthcheck |
| CI/CD | GitHub Actions | Auto-test + Docker build + ECR deploy |
| IaC | Terraform | ECR, ECS Fargate, ALB, SSM, CloudWatch |

---

## 🚀 Quick Start

### Local (Python)

```bash
git clone https://github.com/rafilovestosuffer/Fast_api_with_docker_and-_aws.git
cd Fast_api_with_docker_and-_aws

python -m venv myenv && source myenv/bin/activate   # Windows: myenv\Scripts\activate
pip install -r requirements.txt

# Train the model first
python -m model.train

# Copy env and run
cp .env.example .env
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

### Docker (single container)

```bash
docker build -t insurance-api .
docker run -p 8000:8000 -e API_KEY=my-secret insurance-api
```

### Full stack (API + Prometheus + Grafana)

```bash
cp .env.example .env          # set API_KEY=your-secret
docker compose up -d
```

| Service | URL |
|---------|-----|
| API + Swagger | http://localhost:8000/docs |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 (admin/admin) |

---

## 📡 API Reference

### Authentication

All `/predict` requests require an API key header:

```
X-API-Key: your-secret-key
```

Set `API_KEY` in your `.env` file. Default for dev: `changeme-secret-key`.

---

### `GET /`
```json
{ "message": "Insurance Premium Prediction API", "version": "1.0.0" }
```

### `GET /health`
```json
{ "status": "ok", "version": "1.0.0", "model_loaded": true }
```

### `GET /metrics`
Prometheus metrics endpoint — scraped automatically by Prometheus.

### `POST /predict`

#### Request

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -H "X-API-Key: changeme-secret-key" \
  -d '{
    "age": 35,
    "weight": 78.5,
    "height": 1.75,
    "income_lpa": 12.0,
    "smoker": false,
    "city": "Mumbai",
    "occupation": "private_job"
  }'
```

#### Input Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `age` | int | 1–119 | Age in years |
| `weight` | float | > 0 | Weight in kg |
| `height` | float | > 0, < 2.5 | Height in meters |
| `income_lpa` | float | > 0 | Annual income (Lakhs Per Annum) |
| `smoker` | bool | — | Smoking status |
| `city` | string | — | Indian city name |
| `occupation` | string | See below | Type of occupation |

**Occupation values:** `retired` · `freelancer` · `student` · `government_job` · `business_owner` · `unemployed` · `private_job`

**Auto-computed fields** (derived from inputs, not sent by user):
`bmi` · `lifestyle_risk` · `age_group` · `city_tier`

#### Response

```json
{
  "predicted_category": "Medium",
  "confidence": 0.7821,
  "class_probabilities": {
    "Low": 0.1043,
    "Medium": 0.7821,
    "High": 0.1136
  }
}
```

---

## 🧠 How It Works

```
Raw User Input
      │
      ├─ age          →  age_group      (young / adult / middle_aged / senior)
      ├─ weight+height →  bmi           (weight / height²)
      ├─ smoker+bmi    →  lifestyle_risk (low / medium / high)
      └─ city          →  city_tier     (1=metro / 2=secondary / 3=other)
                │
                ▼
      RandomForestClassifier (200 trees, trained on 12k synthetic samples)
                │
                ▼
      { Low | Medium | High } + confidence + class probabilities
```

### Feature Engineering Rules

**Lifestyle Risk:**
| Condition | Risk |
|-----------|------|
| Smoker AND BMI > 30 | `high` |
| Smoker OR BMI > 27 | `medium` |
| Neither | `low` |

**City Tier:**
| Tier | Cities |
|------|--------|
| 1 | Mumbai, Delhi, Bangalore, Chennai, Kolkata, Hyderabad, Pune |
| 2 | Jaipur, Noida, Surat, Lucknow, Indore + 46 others |
| 3 | All other cities |

---

## 🐳 Docker

Multi-stage Dockerfile with:
- Non-root user (`appuser`)
- Model trained at build time
- Container healthcheck
- Minimal runtime image

```bash
docker build -t insurance-api .
docker run -d -p 8000:8000 -e API_KEY=secret insurance-api
docker logs -f insurance-api
```

---

## 📊 Monitoring

**Prometheus** scrapes `/metrics` every 15s.
**Grafana** visualizes latency, request rate, error rate, and model confidence distribution.

```bash
docker compose up -d
# Open http://localhost:3000 → Add Prometheus datasource → Import dashboard
```

**Key metrics exposed:**
- `http_requests_total` — request count by method/path/status
- `http_request_duration_seconds` — latency histogram
- `http_requests_in_progress` — active requests

---

## 🔬 MLflow

Training runs are tracked automatically:

```bash
python -m model.train          # trains + logs to mlruns/
mlflow ui                      # open http://localhost:5000
```

**Logged per run:** accuracy, F1-weighted, hyperparameters, model artifact, training size.

---

## ☁️ AWS Deployment

### Prerequisites
- AWS CLI configured
- Terraform >= 1.6
- Docker

### Deploy infrastructure

```bash
cd terraform

# Create terraform.tfvars
cat > terraform.tfvars <<EOF
vpc_id      = "vpc-xxxxxxxx"
subnet_ids  = ["subnet-aaaa", "subnet-bbbb"]
api_key     = "your-production-api-key"
EOF

terraform init
terraform plan
terraform apply
```

**Resources created:** ECR repository · ECS Fargate cluster + service · Application Load Balancer · CloudWatch log group · SSM SecureString for API key · IAM execution role

### Push image to ECR

```bash
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-1.amazonaws.com

docker build -t insurance-api .
docker tag  insurance-api:latest <ECR_URL>:latest
docker push insurance-api:latest <ECR_URL>:latest
```

CI/CD handles this automatically on every push to `main` via `.github/workflows/deploy.yml`.

---

## 🧪 Tests

```bash
pytest                    # run all tests
pytest tests/test_schema  # schema unit tests only
pytest tests/test_api     # API integration tests only
pytest -v --tb=short      # verbose output
```

Test coverage includes:
- All API endpoints (200, 401, 422, 500)
- Request/response headers (X-Request-ID, X-Response-Time)
- All Pydantic computed fields (bmi, age_group, lifestyle_risk, city_tier)
- Field validation edge cases

---

## 📁 Project Structure

```
├── app.py                          # FastAPI app (async, middleware, error handlers)
├── Dockerfile                      # Multi-stage, non-root, healthcheck
├── docker-compose.yml              # API + Prometheus + Grafana
├── .dockerignore
├── requirements.txt
├── pytest.ini
├── .env.example                    # Config template
│
├── core/
│   ├── config.py                   # Pydantic Settings (env-driven)
│   ├── logging.py                  # Loguru structured logging
│   └── security.py                 # API key auth dependency
│
├── schema/
│   ├── user_input.py               # Input model + computed fields
│   └── prediction_response.py      # Response model
│
├── config/
│   └── city_tier.py                # City tier classification
│
├── model/
│   ├── train.py                    # Training script + MLflow logging
│   └── predict.py                  # Model loading + inference
│
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   └── test_schema.py
│
├── monitoring/
│   └── prometheus.yml              # Prometheus scrape config
│
├── terraform/
│   ├── main.tf                     # ECR, ECS, ALB, SSM, IAM, CloudWatch
│   ├── variables.tf
│   ├── outputs.tf
│   └── locals.tf
│
└── .github/workflows/
    ├── ci.yml                      # Test + Docker build on every push
    └── deploy.yml                  # Push to ECR + rolling ECS deploy
```

---

## 📄 License

[MIT](LICENSE) © [rafilovestosuffer](https://github.com/rafilovestosuffer)
