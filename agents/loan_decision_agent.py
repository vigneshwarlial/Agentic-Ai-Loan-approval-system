"""Loan decision making agent."""
from typing import Dict, Any, Optional
from agents.base_agent import BaseAgent
from backend.config import config


class LoanDecisionAgent(BaseAgent):
    """Makes final loan approval decision based on all assessments."""

    def __init__(self):
        """Initialize loan decision agent with decision model."""
        super().__init__("LoanDecisionAgent", model=config.ANTHROPIC_MODEL_DECISION)

    def analyze(
        self,
        application_data: Dict[str, Any],
        profile_assessment: Dict[str, Any],
        financial_assessment: Dict[str, Any],
        credit_score: int = 750
    ) -> Dict[str, Any]:
        """Make final loan decision.

        Args:
            application_data: Loan application details
            profile_assessment: Results from applicant profile agent
            financial_assessment: Results from financial risk agent
            credit_score: Credit score from application

        Returns:
            Final loan decision with approval status and terms
        """
        context = self._format_application_context(application_data)

        # Determine credit risk
        if credit_score >= 750:
            credit_risk = "LOW"
        elif credit_score >= 600:
            credit_risk = "MEDIUM"
        else:
            credit_risk = "HIGH"

        profile_risk = profile_assessment.get('profile_risk_level', 'MEDIUM')
        financial_risk = financial_assessment.get('financial_risk_level', 'MEDIUM')

        instructions = f"""Make final loan approval decision based on comprehensive risk assessment.

RISK ASSESSMENT SUMMARY:
- Credit Risk: {credit_risk} (Score: {credit_score})
- Profile Risk: {profile_risk}
- Financial Risk: {financial_risk}
- Profile Factors: {', '.join(profile_assessment.get('profile_factors', []))}
- Financial Factors: {', '.join(financial_assessment.get('financial_factors', []))}

DECISION GUIDELINES:
- All LOW risks → Consider APPROVED
- Any HIGH risk + others HIGH → Likely REJECTED
- Mixed risks → UNDER_REVIEW or APPROVED with conditions
- HIGH credit score (750+) can offset some financial risk
- DTI > 50% typically leads to rejection or conditions

Provide response as JSON with:
{{
    "approval_status": "APPROVED|REJECTED|UNDER_REVIEW",
    "interest_rate": null or float (6.0-15.0 based on risk),
    "recommendation": "detailed explanation of decision",
    "risk_factors": ["factor1", "factor2", ...],
    "confidence": 0.0 to 1.0,
    "monthly_emi": float,
    "conditions": ["condition1", "condition2", ...] (empty for approved/rejected)
}}"""

        prompt = self._create_prompt(context, instructions)
        response = self._call_claude(prompt, max_tokens=2048)
        return self._parse_json_response(response)
