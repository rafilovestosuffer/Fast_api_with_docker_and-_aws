# CLAUDE.md

## Project Overview

Insurance Premium Prediction API built with FastAPI, containerized with Docker, and deployed on AWS.

## Tech Stack

- **Framework:** FastAPI
- **Server:** Uvicorn
- **Validation:** Pydantic v2
- **ML:** scikit-learn
- **Containerization:** Docker (Python 3.11-slim)

## Project Structure

```
app.py                  # FastAPI app entry point
Dockerfile              # Docker build config
requirements.txt        # Python dependencies
schema/
  user_input.py         # Input validation model (computes bmi, lifestyle_risk, age_group, city_tier)
  prediction_response.py # Response model
config/
  city_tier.py          # City tier mappings (tier 1, 2, 3)
model/
  predict.py            # ML model loading and prediction logic
```

## API Endpoints

| Method | Path       | Description                        |
|--------|------------|------------------------------------|
| GET    | `/`        | Human-readable health message      |
| GET    | `/health`  | Model status and version           |
| POST   | `/predict` | Predict insurance premium category |

## Running Locally

```bash
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

## Running with Docker

```bash
docker build -t insurance-api .
docker run -p 8000:8000 insurance-api
```

## Input Fields (`/predict`)

| Field        | Type    | Description                          |
|--------------|---------|--------------------------------------|
| `age`        | int     | Age (1–119)                          |
| `weight`     | float   | Weight in kg                         |
| `height`     | float   | Height in meters (< 2.5)             |
| `income_lpa` | float   | Annual income in LPA                 |
| `smoker`     | bool    | Whether the user smokes              |
| `city`       | str     | City name (used to derive city tier) |
| `occupation` | Literal | One of: retired, freelancer, student, government_job, business_owner, unemployed, private_job |

Computed fields (auto-derived): `bmi`, `lifestyle_risk`, `age_group`, `city_tier`

## Output (`/predict`)

```json
{
  "predicted_category": "High",
  "confidence": 0.84,
  "class_probabilities": {
    "Low": 0.01,
    "Medium": 0.15,
    "High": 0.84
  }
}
```
