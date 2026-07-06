"""Pydantic models for API validation and responses."""
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class ApprovalStatus(str, Enum):
    """Loan approval status."""
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    UNDER_REVIEW = "UNDER_REVIEW"


class ProcessingStatus(str, Enum):
    """Application processing status in workflow."""
    SUBMITTED = "SUBMITTED"
    PROFILE_ANALYZED = "PROFILE_ANALYZED"
    RISK_ANALYZED = "RISK_ANALYZED"
    DECISION_MADE = "DECISION_MADE"
    NOTIFICATION_SENT = "NOTIFICATION_SENT"
    FAILED = "FAILED"


class LoanApplicationRequest(BaseModel):
    """Request model for loan application submission."""
    age: int = Field(..., ge=18, le=65, description="Applicant age in years")
    income: float = Field(..., gt=0, description="Annual gross income")
    employment_type: str = Field(..., description="Type of employment")
    credit_score: int = Field(..., ge=300, le=900, description="Credit score")
    loan_amount: float = Field(..., gt=0, description="Requested loan amount")
    tenure_months: int = Field(..., ge=1, le=360, description="Loan tenure in months")
    existing_liabilities: float = Field(default=0, ge=0, description="Current outstanding debts")
    location: str = Field(default="Unknown", description="Applicant location")

    class Config:
        json_schema_extra = {
            "example": {
                "age": 35,
                "income": 75000,
                "employment_type": "Salaried",
                "credit_score": 750,
                "loan_amount": 250000,
                "tenure_months": 60,
                "existing_liabilities": 0,
                "location": "New York, NY"
            }
        }


class LoanDecisionResponse(BaseModel):
    """Response model for loan decision."""
    application_id: str
    status: ApprovalStatus
    interest_rate: Optional[float] = None
    recommendation: str
    risk_factors: List[str]
    confidence: float = Field(..., ge=0.0, le=1.0)
    monthly_emi: Optional[float] = None
    conditions: List[str] = []


class ApplicationStatusResponse(BaseModel):
    """Response model for application status."""
    application_id: str
    processing_status: ProcessingStatus
    submission_time: str
    last_updated: str
    decision: Optional[LoanDecisionResponse] = None
    error_message: Optional[str] = None


class ApplicationListResponse(BaseModel):
    """Response model for list of applications."""
    total: int
    applications: List[ApplicationStatusResponse]
