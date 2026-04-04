<div align="center">

# 🏥 Insurance Premium Prediction API

**A production-ready Machine Learning API for predicting insurance premium categories**

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.12-009688?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![AWS](https://img.shields.io/badge/AWS-Deployed-FF9900?style=for-the-badge&logo=amazonaws&logoColor=white)](https://aws.amazon.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

---

> Given basic user data, this API instantly predicts whether an individual falls into a **Low**, **Medium**, or **High** insurance premium category — powered by a trained ML model served via a blazing-fast FastAPI backend.

[Features](#-features) • [Quick Start](#-quick-start) • [API Reference](#-api-reference) • [Docker](#-docker) • [Project Structure](#-project-structure) • [How It Works](#-how-it-works)

</div>

---

## ✨ Features

- **Instant Predictions** — Submit user data, get a premium category and confidence score in milliseconds
- **Smart Feature Engineering** — Automatically computes BMI, lifestyle risk, age group, and city tier from raw inputs
- **Input Validation** — Pydantic v2 models with strict field validation and helpful error messages
- **Health Monitoring** — Dedicated `/health` endpoint exposing model version and load status
- **Dockerized** — Fully containerized, runs anywhere with a single command
- **AWS Ready** — Designed for cloud deployment from the ground up

---

## 🚀 Quick Start

### Option 1: Local (Python)

```bash
# 1. Clone the repo
git clone https://github.com/rafilovestosuffer/Fast_api_with_docker_and-_aws.git
cd Fast_api_with_docker_and-_aws

# 2. Create and activate virtual environment
python -m venv myenv
source myenv/bin/activate       # Linux/Mac
myenv\Scripts\activate          # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the server
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

### Option 2: Docker

```bash
# Build
docker build -t insurance-api .

# Run
docker run -p 8000:8000 insurance-api
```

Open your browser at **http://localhost:8000/docs** for the interactive Swagger UI.

---

## 📡 API Reference

### `GET /`
Returns a welcome message confirming the API is live.

```json
{ "message": "Insurance Premium Prediction API" }
```

---

### `GET /health`
Returns model status and version info.

```json
{
  "status": "OK",
  "version": "1.0.0",
  "model_loaded": true
}
```

---

### `POST /predict`
**Main endpoint.** Accepts user data and returns a predicted insurance premium category.

#### Request Body

```json
{
  "age": 35,
  "weight": 78.5,
  "height": 1.75,
  "income_lpa": 12.0,
  "smoker": false,
  "city": "Mumbai",
  "occupation": "private_job"
}
```

| Field        | Type    | Required | Constraints                          | Description                  |
|--------------|---------|----------|--------------------------------------|------------------------------|
| `age`        | int     | Yes      | 1 – 119                              | Age of the user              |
| `weight`     | float   | Yes      | > 0                                  | Weight in kilograms          |
| `height`     | float   | Yes      | > 0, < 2.5                           | Height in meters             |
| `income_lpa` | float   | Yes      | > 0                                  | Annual income (Lakhs Per Annum) |
| `smoker`     | bool    | Yes      | true / false                         | Smoking status               |
| `city`       | string  | Yes      | Any Indian city                      | Used to derive city tier     |
| `occupation` | string  | Yes      | See allowed values below             | Type of occupation           |

**Allowed `occupation` values:**
`retired` · `freelancer` · `student` · `government_job` · `business_owner` · `unemployed` · `private_job`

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

| Field                 | Type   | Description                                    |
|-----------------------|--------|------------------------------------------------|
| `predicted_category`  | string | Predicted class: `Low`, `Medium`, or `High`    |
| `confidence`          | float  | Model's confidence score (0 to 1)              |
| `class_probabilities` | object | Full probability distribution across classes   |

---

## 🧠 How It Works

The API performs smart **feature engineering** automatically from raw user inputs before passing them to the ML model:

```
Raw Input
    │
    ├── age          ──►  age_group      (young / adult / middle_aged / senior)
    │
    ├── weight + height ──►  bmi        (weight / height²)
    │
    ├── smoker + bmi ──►  lifestyle_risk (low / medium / high)
    │
    └── city         ──►  city_tier     (1 / 2 / 3)
```

### City Tier Classification

| Tier | Cities |
|------|--------|
| **Tier 1** | Mumbai, Delhi, Bangalore, Chennai, Kolkata, Hyderabad, Pune |
| **Tier 2** | Jaipur, Chandigarh, Lucknow, Noida, Surat, Indore, and 44 more |
| **Tier 3** | All other cities |

### Lifestyle Risk Logic

| Condition               | Risk Level |
|-------------------------|------------|
| Smoker AND BMI > 30     | `high`     |
| Smoker OR BMI > 27      | `medium`   |
| Neither                 | `low`      |

### Age Group Mapping

| Age Range | Group         |
|-----------|---------------|
| < 25      | `young`       |
| 25 – 44   | `adult`       |
| 45 – 59   | `middle_aged` |
| 60+       | `senior`      |

---

## 📁 Project Structure

```
Fast_api_with_docker_and-_aws/
│
├── app.py                      # FastAPI application & route definitions
├── Dockerfile                  # Docker image configuration
├── requirements.txt            # Python dependencies
├── CLAUDE.md                   # Claude Code project context
├── LICENSE
│
├── schema/
│   ├── user_input.py           # Pydantic input model with computed fields
│   └── prediction_response.py  # Pydantic response model
│
├── config/
│   └── city_tier.py            # Tier 1 & Tier 2 city lists
│
└── model/
    └── predict.py              # ML model loading & inference logic
```

---

## 🐳 Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Build & Run:**
```bash
docker build -t insurance-api .
docker run -d -p 8000:8000 --name insurance-api insurance-api
```

**Check logs:**
```bash
docker logs insurance-api
```

---

## ☁️ AWS Deployment

This project is designed for AWS deployment. Recommended setup:

| Service | Usage |
|---------|-------|
| **ECR** | Store Docker image |
| **EC2 / ECS** | Run the container |
| **ALB** | Load balancer & HTTPS termination |
| **Route 53** | Custom domain |

```bash
# Push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-1.amazonaws.com
docker tag insurance-api:latest <account>.dkr.ecr.us-east-1.amazonaws.com/insurance-api:latest
docker push <account>.dkr.ecr.us-east-1.amazonaws.com/insurance-api:latest
```

---

## 🛠️ Tech Stack

| Layer        | Technology          |
|--------------|---------------------|
| API Framework | FastAPI 0.115      |
| Server        | Uvicorn            |
| Validation    | Pydantic v2        |
| ML            | scikit-learn 1.6   |
| Data          | NumPy, Pandas      |
| Container     | Docker (Python 3.11-slim) |
| Cloud         | AWS                |

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

Made with ❤️ by [rafilovestosuffer](https://github.com/rafilovestosuffer)

</div>
