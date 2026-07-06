"""
Loan Approval Agent using Claude AI
Analyzes loan applications and provides approval recommendations
"""
import anthropic
import json
from dataclasses import dataclass
from typing import Optional
from enum import Enum


class ApprovalStatus(Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    UNDER_REVIEW = "UNDER_REVIEW"


@dataclass
class LoanApplication:
    application_id: str
    age: int
    income: float
    employment_type: str
    credit_score: int
    loan_amount: float
    tenure_months: int
    existing_liabilities: float
    location: str
    timestamp: str


@dataclass
class LoanDecision:
    application_id: str
    status: ApprovalStatus
    interest_rate: Optional[float]
    recommendation: str
    risk_factors: list
    confidence_score: float


def create_loan_analysis_prompt(application: LoanApplication) -> str:
    """Create a detailed prompt for loan analysis."""
    prompt = f"""
You are an expert loan approval analyst. Analyze this loan application and provide a decision.

APPLICATION DETAILS:
- Application ID: {application.application_id}
- Applicant Age: {application.age} years
- Annual Income: ${application.income:,.2f}
- Employment Type: {application.employment_type}
- Credit Score: {application.credit_score}
- Requested Loan Amount: ${application.loan_amount:,.2f}
- Loan Tenure: {application.tenure_months} months
- Existing Liabilities: ${application.existing_liabilities:,.2f}
- Location: {application.location}
- Application Timestamp: {application.timestamp}

ANALYSIS REQUIREMENTS:
1. Calculate Debt-to-Income Ratio (including proposed loan)
2. Assess credit risk based on credit score
3. Evaluate employment stability
4. Consider geographic economic factors
5. Determine approval status: APPROVED, REJECTED, or UNDER_REVIEW

PROVIDE YOUR RESPONSE IN THIS JSON FORMAT:
{{
    "approval_status": "APPROVED|REJECTED|UNDER_REVIEW",
    "interest_rate": <float or null>,
    "recommendation": "<detailed explanation>",
    "risk_factors": ["<factor1>", "<factor2>", ...],
    "confidence_score": <0.0 to 1.0>,
    "monthly_emi": <calculated EMI or null>,
    "conditions": ["<condition1>", "<condition2>", ...]
}}

Base your decision on standard lending criteria:
- DTI Ratio: Should be below 40% for approval
- Credit Score: Below 600 is high risk, 600-750 is moderate, above 750 is low risk
- Loan-to-Income Ratio: Loan amount should not exceed 5x annual income
- Employment: Stable employment increases approval chances
"""
    return prompt


def analyze_loan_application(application: LoanApplication, api_key: str) -> LoanDecision:
    """
    Analyze a loan application using Claude AI.

    Args:
        application: LoanApplication object with applicant details
        api_key: Anthropic API key

    Returns:
        LoanDecision object with approval recommendation
    """
    client = anthropic.Anthropic(api_key=api_key)

    prompt = create_loan_analysis_prompt(application)

    try:
        message = client.messages.create(
            model="claude-opus-4-8",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        response_text = message.content[0].text

        # Parse JSON response
        try:
            # Extract JSON from response
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                json_str = response_text[json_start:json_end]
                analysis = json.loads(json_str)
            else:
                raise ValueError("No JSON found in response")
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            analysis = {
                "approval_status": "UNDER_REVIEW",
                "interest_rate": None,
                "recommendation": response_text,
                "risk_factors": ["Unable to parse response"],
                "confidence_score": 0.5
            }

        # Create decision object
        decision = LoanDecision(
            application_id=application.application_id,
            status=ApprovalStatus[analysis.get("approval_status", "UNDER_REVIEW")],
            interest_rate=analysis.get("interest_rate"),
            recommendation=analysis.get("recommendation", ""),
            risk_factors=analysis.get("risk_factors", []),
            confidence_score=analysis.get("confidence_score", 0.5)
        )

        return decision

    except Exception as e:
        # Return under review decision if API call fails
        return LoanDecision(
            application_id=application.application_id,
            status=ApprovalStatus.UNDER_REVIEW,
            interest_rate=None,
            recommendation=f"Error during analysis: {str(e)}",
            risk_factors=["API Error"],
            confidence_score=0.0
        )


def format_decision_for_display(decision: LoanDecision) -> dict:
    """Format decision for display in UI."""
    return {
        "status": decision.status.value,
        "interest_rate": f"{decision.interest_rate:.2f}%" if decision.interest_rate else "N/A",
        "recommendation": decision.recommendation,
        "risk_factors": decision.risk_factors,
        "confidence": f"{decision.confidence_score * 100:.1f}%"
    }
