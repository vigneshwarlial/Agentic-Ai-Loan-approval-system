"""MCP Risk Rules Server - provides lending criteria and risk assessment rules."""
from fastapi import FastAPI
import uvicorn

app = FastAPI(title="MCP Risk Rules Server", version="1.0.0")


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/risk-bands/credit-scores")
async def get_credit_risk_bands():
    """Get credit score risk classification bands."""
    return {
        "credit_score_bands": [
            {
                "min": 300,
                "max": 599,
                "risk_level": "HIGH",
                "base_interest_rate": 14.0,
                "approval_probability": 0.2,
                "description": "Poor credit history"
            },
            {
                "min": 600,
                "max": 749,
                "risk_level": "MEDIUM",
                "base_interest_rate": 10.5,
                "approval_probability": 0.65,
                "description": "Fair credit score"
            },
            {
                "min": 750,
                "max": 900,
                "risk_level": "LOW",
                "base_interest_rate": 7.0,
                "approval_probability": 0.92,
                "description": "Good to excellent credit"
            }
        ]
    }


@app.get("/risk-factors/employment")
async def get_employment_factors():
    """Get employment stability factors."""
    return {
        "employment_types": {
            "Salaried": {
                "stability_score": 0.9,
                "risk_multiplier": 0.95,
                "description": "High stability"
            },
            "Self-Employed": {
                "stability_score": 0.6,
                "risk_multiplier": 1.2,
                "description": "Moderate-to-high risk"
            },
            "Freelancer": {
                "stability_score": 0.5,
                "risk_multiplier": 1.4,
                "description": "High risk - income variability"
            },
            "Retired": {
                "stability_score": 0.7,
                "risk_multiplier": 1.1,
                "description": "Fixed income"
            },
            "Student": {
                "stability_score": 0.2,
                "risk_multiplier": 2.0,
                "description": "Very high risk"
            }
        }
    }


@app.get("/thresholds/dti")
async def get_dti_thresholds():
    """Get Debt-to-Income ratio thresholds."""
    return {
        "dti_thresholds": {
            "excellent": {
                "max": 20,
                "approval_status": "APPROVED",
                "description": "Strong financial position"
            },
            "good": {
                "max": 40,
                "approval_status": "APPROVED",
                "description": "Acceptable DTI ratio"
            },
            "acceptable": {
                "max": 50,
                "approval_status": "UNDER_REVIEW",
                "description": "May require additional verification"
            },
            "poor": {
                "max": 100,
                "approval_status": "REJECTED",
                "description": "DTI ratio too high"
            }
        }
    }


@app.get("/thresholds/loan-to-income")
async def get_lti_limits():
    """Get Loan-to-Income ratio limits."""
    return {
        "lti_limits": {
            "very_safe": {
                "max_ratio": 2.0,
                "risk_level": "LOW",
                "approval_bias": "APPROVED"
            },
            "safe": {
                "max_ratio": 3.0,
                "risk_level": "LOW",
                "approval_bias": "APPROVED"
            },
            "acceptable": {
                "max_ratio": 5.0,
                "risk_level": "MEDIUM",
                "approval_bias": "APPROVED_WITH_CONDITIONS"
            },
            "risky": {
                "max_ratio": 7.0,
                "risk_level": "HIGH",
                "approval_bias": "UNDER_REVIEW"
            },
            "very_risky": {
                "max_ratio": 100,
                "risk_level": "VERY_HIGH",
                "approval_bias": "REJECTED"
            }
        }
    }


@app.get("/interest-rates/base")
async def get_base_interest_rates():
    """Get base interest rates by risk level."""
    return {
        "base_rates_by_risk": {
            "LOW": {"rate": 7.0, "spread": 1.0},
            "MEDIUM": {"rate": 10.5, "spread": 1.5},
            "HIGH": {"rate": 14.0, "spread": 2.0}
        },
        "adjustment_factors": {
            "credit_score_excellent": -0.5,
            "credit_score_good": 0.0,
            "credit_score_fair": 1.0,
            "credit_score_poor": 2.0,
            "employment_stable": -0.3,
            "employment_unstable": 1.0
        }
    }


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8002)
