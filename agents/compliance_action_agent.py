"""Compliance and notification agent."""
from typing import Dict, Any
from agents.base_agent import BaseAgent
from datetime import datetime


class ComplianceActionAgent(BaseAgent):
    """Ensures compliance and triggers notifications."""

    def __init__(self):
        """Initialize compliance agent."""
        super().__init__("ComplianceActionAgent")

    def analyze(
        self,
        application_data: Dict[str, Any],
        decision: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Verify compliance and prepare notifications.

        Args:
            application_data: Loan application details
            decision: Final loan decision

        Returns:
            Compliance verification and notification plan
        """
        context = self._format_application_context(application_data)

        approval_status = decision.get('approval_status', 'UNDER_REVIEW')
        interest_rate = decision.get('interest_rate', 'N/A')
        recommendation = decision.get('recommendation', '')

        instructions = f"""Verify compliance requirements and prepare notification actions.

DECISION DETAILS:
- Status: {approval_status}
- Interest Rate: {interest_rate}
- Recommendation: {recommendation}

COMPLIANCE CHECKS:
1. Age verification (must be 18-65)
2. Income validation
3. Credit score compliance rules
4. DTI ratio compliance
5. Regulatory disclosure requirements
6. Data privacy compliance

Prepare notification:
- Action type (APPROVED_NOTIFY, REJECTED_NOTIFY, REVIEW_NOTIFY)
- Required disclosures
- Next steps for applicant

Provide response as JSON with:
{{
    "compliance_status": "COMPLIANT|NON_COMPLIANT",
    "compliance_checks": {{"check_name": true/false, ...}},
    "regulatory_disclosures": ["disclosure1", "disclosure2", ...],
    "notification_action": "APPROVED_NOTIFY|REJECTED_NOTIFY|REVIEW_NOTIFY",
    "applicant_next_steps": ["step1", "step2", ...],
    "audit_log": "compliance audit entry",
    "confidence": 0.0 to 1.0
}}"""

        prompt = self._create_prompt(context, instructions)
        response = self._call_claude(prompt)
        result = self._parse_json_response(response)

        # Add metadata
        result['processed_at'] = datetime.now().isoformat()
        result['application_id'] = application_data.get('application_id', 'UNKNOWN')

        return result
