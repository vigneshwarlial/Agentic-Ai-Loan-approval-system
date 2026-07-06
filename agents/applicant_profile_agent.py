"""Applicant profile evaluation agent."""
from typing import Dict, Any
from agents.base_agent import BaseAgent


class ApplicantProfileAgent(BaseAgent):
    """Analyzes applicant profile and demographics."""

    def __init__(self):
        """Initialize applicant profile agent."""
        super().__init__("ApplicantProfileAgent")

    def analyze(self, application_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze applicant profile and demographics.

        Args:
            application_data: Loan application details

        Returns:
            Applicant profile assessment
        """
        context = self._format_application_context(application_data)

        instructions = """Analyze the applicant's profile and demographics. Assess:
1. Age appropriateness for loan approval
2. Employment type and stability indicator
3. Location economic factors (basic assessment)
4. Overall profile risk level (LOW, MEDIUM, HIGH)

Provide response as JSON with:
{
    "age_assessment": "string describing age factor",
    "employment_stability": "LOW|MEDIUM|HIGH",
    "location_risk": "LOW|MEDIUM|HIGH",
    "profile_risk_level": "LOW|MEDIUM|HIGH",
    "profile_factors": ["factor1", "factor2", ...],
    "confidence": 0.0 to 1.0
}"""

        prompt = self._create_prompt(context, instructions)
        response = self._call_claude(prompt)
        return self._parse_json_response(response)
