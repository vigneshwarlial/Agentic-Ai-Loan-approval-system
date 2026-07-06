"""MCP Applicant Database Server - provides applicant reference data."""
from fastapi import FastAPI, HTTPException
import uvicorn

app = FastAPI(title="MCP Applicant DB Server", version="1.0.0")


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/applicants/{app_id}")
async def get_applicant(app_id: str):
    """Get applicant profile data.

    In a real system, this would query a database.
    For now, returns mock data based on application ID.
    """
    return {
        "application_id": app_id,
        "demographics": {
            "has_dependents": False,
            "marital_status": "Single",
            "education_level": "Bachelor's"
        },
        "address_history": {
            "current_address_years": 3,
            "previous_relocations": 1,
            "stability_score": 0.75
        }
    }


@app.get("/applicants/{app_id}/history")
async def get_employment_history(app_id: str):
    """Get employment history for applicant."""
    return {
        "application_id": app_id,
        "employment_history": [
            {
                "company": "Current Company",
                "position": "Employee",
                "years": 3,
                "status": "active"
            },
            {
                "company": "Previous Company",
                "position": "Employee",
                "years": 2,
                "status": "completed"
            }
        ],
        "employment_stability_score": 0.8
    }


@app.get("/applicants/{app_id}/demographics")
async def get_demographics(app_id: str):
    """Get demographic information."""
    return {
        "application_id": app_id,
        "demographics": {
            "age_group": "30-40",
            "location_tier": "Tier 1 (Metropolitan)",
            "economic_zone": "High Growth Area",
            "location_stability_factor": 1.0
        }
    }


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)
