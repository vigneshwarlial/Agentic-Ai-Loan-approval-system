"""Financial risk analysis agent."""
from typing import Dict, Any
from agents.base_agent import BaseAgent


class FinancialRiskAgent(BaseAgent):
    """Analyzes financial risk based on income and liabilities."""

    def __init__(self):
        """Initialize financial risk agent."""
        super().__init__("FinancialRiskAgent")

    def analyze(self, application_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze financial risk and capability.

        Args:
            application_data: Loan application details

        Returns:
            Financial risk assessment
        """
        context = self._format_application_context(application_data)

        # Calculate ratios for context
        income = application_data.get('income', 0)
        loan_amount = application_data.get('loan_amount', 0)
        tenure_months = application_data.get('tenure_months', 0)
        liabilities = application_data.get('existing_liabilities', 0)

        # Simple EMI calculation
        monthly_income = income / 12
        monthly_emi = loan_amount / tenure_months if tenure_months > 0 else 0
        dti_with_new_loan = ((monthly_emi + liabilities) / monthly_income * 100) if monthly_income > 0 else 0
        lti_ratio = (loan_amount / income) if income > 0 else 0

        instructions = f"""Analyze the applicant's financial capacity and risk. Assess:
1. Debt-to-Income (DTI) ratio: {dti_with_new_loan:.1f}% (proposed including new loan)
2. Loan-to-Income (LTI) ratio: {lti_ratio:.2f}x
3. Existing liabilities: ${liabilities:,.2f}
4. Income stability and sufficiency
5. Monthly EMI vs Income ratio

Lending criteria:
- DTI < 40%: Good, 40-50%: Acceptable, > 50%: Risky
- LTI < 3x: Safe, 3-5x: Acceptable, > 5x: Risky

Provide response as JSON with:
{{
    "dti_assessment": "string explaining DTI ratio",
    "lti_assessment": "string explaining LTI ratio",
    "liabilities_concern": "LOW|MEDIUM|HIGH",
    "income_sufficiency": "SUFFICIENT|BORDERLINE|INSUFFICIENT",
    "financial_risk_level": "LOW|MEDIUM|HIGH",
    "financial_factors": ["factor1", "factor2", ...],
    "confidence": 0.0 to 1.0
}}"""

        prompt = self._create_prompt(context, instructions)
        response = self._call_claude(prompt)
        return self._parse_json_response(response)
