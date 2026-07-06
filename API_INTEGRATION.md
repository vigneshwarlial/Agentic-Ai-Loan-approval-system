# 🔌 API Integration Guide

This document explains how to integrate the Loan Approval System with external applications.

## Current Architecture

### Internal Integration
The system is currently a **Streamlit web application** with internal Python modules. To expose it as an API for external systems, you have several options.

## Option 1: REST API with FastAPI (Recommended)

### Setup

```bash
pip install fastapi uvicorn
```

### Implementation

Create a file called `api_server.py`:

```python
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from datetime import datetime
from dotenv import load_dotenv
from loan_approval_agent import (
    LoanApplication,
    analyze_loan_application,
    format_decision_for_display
)

load_dotenv()

app = FastAPI(
    title="Loan Approval API",
    description="AI-powered loan approval analysis API",
    version="1.0.0"
)

# Enable CORS for external integrations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class LoanApplicationRequest(BaseModel):
    """Request model for loan application submission"""
    application_id: str
    age: int
    income: float
    employment_type: str
    credit_score: int
    loan_amount: float
    tenure_months: int
    existing_liabilities: float = 0.0
    location: str


class LoanDecisionResponse(BaseModel):
    """Response model for loan decision"""
    application_id: str
    status: str
    interest_rate: str
    confidence: str
    risk_factors: list
    recommendation: str


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Loan Approval System"
    }


@app.post("/analyze", response_model=LoanDecisionResponse)
async def analyze_application(request: LoanApplicationRequest):
    """
    Analyze a loan application

    **Parameters:**
    - application_id: Unique identifier for the application
    - age: Applicant age (18-65)
    - income: Annual income in USD
    - employment_type: Salaried, Self-Employed, Freelancer, etc.
    - credit_score: Credit score (300-900)
    - loan_amount: Requested loan amount in USD
    - tenure_months: Loan tenure in months (1-360)
    - existing_liabilities: Current outstanding debts in USD
    - location: Applicant location (City, State)

    **Returns:**
    - status: APPROVED, REJECTED, or UNDER_REVIEW
    - interest_rate: Recommended interest rate percentage
    - confidence: Confidence score of the decision
    - risk_factors: List of identified risk factors
    - recommendation: Detailed analysis explanation
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="API key not configured")

    try:
        # Create LoanApplication object
        application = LoanApplication(
            application_id=request.application_id,
            age=request.age,
            income=request.income,
            employment_type=request.employment_type,
            credit_score=request.credit_score,
            loan_amount=request.loan_amount,
            tenure_months=request.tenure_months,
            existing_liabilities=request.existing_liabilities,
            location=request.location,
            timestamp=datetime.now().isoformat()
        )

        # Analyze application
        decision = analyze_loan_application(application, api_key)
        formatted = format_decision_for_display(decision)

        return LoanDecisionResponse(
            application_id=decision.application_id,
            status=formatted["status"],
            interest_rate=formatted["interest_rate"],
            confidence=formatted["confidence"],
            risk_factors=formatted["risk_factors"],
            recommendation=formatted["recommendation"]
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.get("/info")
async def system_info():
    """Get system information"""
    return {
        "system": "AI-Powered Loan Approval System",
        "version": "1.0.0",
        "endpoints": [
            {
                "method": "GET",
                "path": "/health",
                "description": "Health check"
            },
            {
                "method": "POST",
                "path": "/analyze",
                "description": "Analyze loan application"
            },
            {
                "method": "GET",
                "path": "/docs",
                "description": "Interactive API documentation"
            }
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### Run the API

```bash
python api_server.py
```

The API will be available at `http://localhost:8000`

Interactive documentation: `http://localhost:8000/docs`

### Example API Call

```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "application_id": "EXT-APP-001",
    "age": 35,
    "income": 75000,
    "employment_type": "Salaried",
    "credit_score": 750,
    "loan_amount": 250000,
    "tenure_months": 60,
    "existing_liabilities": 0,
    "location": "New York, NY"
  }'
```

### Python Client Example

```python
import requests
import json

# API endpoint
url = "http://localhost:8000/analyze"

# Application data
payload = {
    "application_id": "EXT-APP-001",
    "age": 35,
    "income": 75000,
    "employment_type": "Salaried",
    "credit_score": 750,
    "loan_amount": 250000,
    "tenure_months": 60,
    "existing_liabilities": 0,
    "location": "New York, NY"
}

# Make request
response = requests.post(url, json=payload)
result = response.json()

# Display result
print(json.dumps(result, indent=2))
```

### JavaScript/Node.js Client Example

```javascript
const axios = require('axios');

const analyzeApplication = async () => {
  const payload = {
    application_id: "EXT-APP-001",
    age: 35,
    income: 75000,
    employment_type: "Salaried",
    credit_score: 750,
    loan_amount: 250000,
    tenure_months: 60,
    existing_liabilities: 0,
    location: "New York, NY"
  };

  try {
    const response = await axios.post(
      'http://localhost:8000/analyze',
      payload
    );
    console.log('Decision:', response.data);
  } catch (error) {
    console.error('Error:', error.response.data);
  }
};

analyzeApplication();
```

## Option 2: GraphQL API

### Setup

```bash
pip install strawberry-graphql uvicorn
```

### Example Schema

```python
import strawberry
from datetime import datetime
from typing import List
from loan_approval_agent import (
    LoanApplication,
    analyze_loan_application,
    format_decision_for_display
)
import os
from dotenv import load_dotenv

load_dotenv()


@strawberry.type
class LoanApplicationInput:
    application_id: str
    age: int
    income: float
    employment_type: str
    credit_score: int
    loan_amount: float
    tenure_months: int
    existing_liabilities: float
    location: str


@strawberry.type
class LoanDecision:
    application_id: str
    status: str
    interest_rate: str
    confidence: str
    risk_factors: List[str]
    recommendation: str


@strawberry.type
class Query:
    @strawberry.field
    def analyze_loan(self, application: LoanApplicationInput) -> LoanDecision:
        api_key = os.getenv("ANTHROPIC_API_KEY")

        app = LoanApplication(
            application_id=application.application_id,
            age=application.age,
            income=application.income,
            employment_type=application.employment_type,
            credit_score=application.credit_score,
            loan_amount=application.loan_amount,
            tenure_months=application.tenure_months,
            existing_liabilities=application.existing_liabilities,
            location=application.location,
            timestamp=datetime.now().isoformat()
        )

        decision = analyze_loan_application(app, api_key)
        formatted = format_decision_for_display(decision)

        return LoanDecision(
            application_id=formatted.get("application_id"),
            status=formatted["status"],
            interest_rate=formatted["interest_rate"],
            confidence=formatted["confidence"],
            risk_factors=formatted["risk_factors"],
            recommendation=formatted["recommendation"]
        )


schema = strawberry.Schema(query=Query)
```

## Option 3: AWS Lambda Integration

### Handler Function

```python
import json
import os
from datetime import datetime
from loan_approval_agent import (
    LoanApplication,
    analyze_loan_application,
    format_decision_for_display
)


def lambda_handler(event, context):
    """AWS Lambda handler for loan analysis"""
    try:
        body = json.loads(event['body']) if isinstance(event['body'], str) else event['body']

        api_key = os.getenv("ANTHROPIC_API_KEY")

        application = LoanApplication(
            application_id=body['application_id'],
            age=body['age'],
            income=body['income'],
            employment_type=body['employment_type'],
            credit_score=body['credit_score'],
            loan_amount=body['loan_amount'],
            tenure_months=body['tenure_months'],
            existing_liabilities=body.get('existing_liabilities', 0),
            location=body['location'],
            timestamp=datetime.now().isoformat()
        )

        decision = analyze_loan_application(application, api_key)
        formatted = format_decision_for_display(decision)

        return {
            'statusCode': 200,
            'body': json.dumps({
                'application_id': decision.application_id,
                'status': formatted['status'],
                'interest_rate': formatted['interest_rate'],
                'confidence': formatted['confidence'],
                'risk_factors': formatted['risk_factors'],
                'recommendation': formatted['recommendation']
            })
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
```

## Integration Patterns

### Pattern 1: Webhook Integration

```python
import requests

def send_webhook(application_data, webhook_url):
    """Send application and decision to webhook"""
    response = requests.post(webhook_url, json=application_data)
    return response.status_code == 200
```

### Pattern 2: Message Queue Integration

```python
import boto3

def send_to_sqs(application_data):
    """Send to AWS SQS for async processing"""
    sqs = boto3.client('sqs')
    sqs.send_message(
        QueueUrl='https://sqs.region.amazonaws.com/queue-url',
        MessageBody=json.dumps(application_data)
    )
```

### Pattern 3: Database Integration

```python
import sqlite3

def save_to_database(application_data, decision):
    """Save to SQL database"""
    conn = sqlite3.connect('loan_applications.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO applications VALUES (?, ?, ?, ?)
    ''', (
        application_data['application_id'],
        json.dumps(application_data),
        json.dumps(decision),
        datetime.now().isoformat()
    ))
    conn.commit()
```

## Authentication & Security

### API Key Authentication

```python
from fastapi import Depends, HTTPException
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Depends(api_key_header)):
    if api_key != os.getenv("EXTERNAL_API_KEY"):
        raise HTTPException(status_code=401, detail="Invalid API key")
    return api_key

@app.post("/analyze")
async def analyze_application(
    request: LoanApplicationRequest,
    api_key: str = Depends(verify_api_key)
):
    # Analysis logic
    pass
```

### Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/analyze")
@limiter.limit("10/minute")
async def analyze_application(request: LoanApplicationRequest):
    # Analysis logic
    pass
```

## Deployment

### Docker Deployment

```dockerfile
FROM python:3.9

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt
RUN pip install fastapi uvicorn

COPY . .

ENV ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}

CMD ["python", "api_server.py"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
    volumes:
      - ./applications.json:/app/applications.json
```

## Monitoring & Logging

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.post("/analyze")
async def analyze_application(request: LoanApplicationRequest):
    logger.info(f"Analyzing application {request.application_id}")
    try:
        # Analysis logic
        logger.info(f"Analysis successful for {request.application_id}")
    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}")
        raise
```

---

For production API deployment, consider using:
- AWS API Gateway + Lambda
- Google Cloud Run
- Azure Functions
- Heroku
- Railway
- Render

Refer to deployment-specific documentation for your chosen platform.
