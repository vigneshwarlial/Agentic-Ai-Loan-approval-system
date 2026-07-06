"""MCP Decision Synthesis Server - helps synthesize loan decisions."""
from fastapi import FastAPI
import uvicorn

app = FastAPI(title="MCP Decision Synthesis Server", version="1.0.0")


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/decisions/approval-rules")
async def get_approval_rules():
    """Get approval decision rules."""
    return {
        "approval_rules": {
            "auto_approved": {
                "conditions": [
                    "All risk factors LOW",
                    "Credit score >= 750",
                    "DTI ratio < 40%",
                    "LTI ratio < 3.0x"
                ],
                "approval_probability": 0.95,
                "interest_rate_adjustment": -0.5
            },
            "approved_with_conditions": {
                "conditions": [
                    "Profile risk MEDIUM or lower",
                    "Credit score >= 650",
                    "DTI ratio < 50%",
                    "LTI ratio < 5.0x",
                    "Employment stable"
                ],
                "approval_probability": 0.75,
                "interest_rate_adjustment": 0.0,
                "conditions_required": [
                    "Income verification document",
                    "Employment letter",
                    "Bank statements (3 months)"
                ]
            },
            "under_review": {
                "conditions": [
                    "Mix of HIGH and MEDIUM risks",
                    "Credit score 600-750",
                    "DTI ratio 40-60%",
                    "Need manual underwriter review"
                ],
                "approval_probability": 0.5,
                "review_timeline_days": 3
            },
            "rejected": {
                "conditions": [
                    "Multiple HIGH risk factors",
                    "Credit score < 600",
                    "DTI ratio > 60%",
                    "Recent bankruptcy or defaults"
                ],
                "approval_probability": 0.05
            }
        }
    }


@app.get("/decisions/{app_id}/history")
async def get_decision_history(app_id: str):
    """Get past decision patterns (mock data)."""
    return {
        "application_id": app_id,
        "decision_history": [],
        "similar_applications_approved": 85,
        "similar_applications_total": 100
    }


@app.post("/synthesize")
async def synthesize_decision(assessment_data: dict):
    """Synthesize multiple risk assessments into a decision.

    This is a helper endpoint for the orchestrator.
    """
    profile_risk = assessment_data.get("profile_risk", "MEDIUM")
    financial_risk = assessment_data.get("financial_risk", "MEDIUM")
    credit_risk = assessment_data.get("credit_risk", "MEDIUM")

    # Simple synthesis logic
    risk_scores = {
        "LOW": 1,
        "MEDIUM": 2,
        "HIGH": 3
    }

    avg_risk = (risk_scores.get(profile_risk, 2) +
                risk_scores.get(financial_risk, 2) +
                risk_scores.get(credit_risk, 2)) / 3

    if avg_risk < 1.5:
        recommended_status = "APPROVED"
        base_rate = 7.0
    elif avg_risk < 2.5:
        recommended_status = "APPROVED"
        base_rate = 10.5
    else:
        recommended_status = "UNDER_REVIEW"
        base_rate = 12.0

    return {
        "recommended_status": recommended_status,
        "risk_level": "LOW" if avg_risk < 1.5 else ("MEDIUM" if avg_risk < 2.5 else "HIGH"),
        "suggested_interest_rate": base_rate,
        "confidence": 0.85
    }


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8003)
