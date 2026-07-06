"""LangGraph-based orchestration engine for loan approval workflow."""
from typing import Dict, Any, Optional
from agents.applicant_profile_agent import ApplicantProfileAgent
from agents.financial_risk_agent import FinancialRiskAgent
from agents.loan_decision_agent import LoanDecisionAgent
from agents.compliance_action_agent import ComplianceActionAgent
from backend.database import db
from backend.models import ProcessingStatus
from datetime import datetime


class LoanOrchestrator:
    """Orchestrates multi-agent workflow for loan approval."""

    def __init__(self):
        """Initialize orchestrator with all agents."""
        self.profile_agent = ApplicantProfileAgent()
        self.financial_agent = FinancialRiskAgent()
        self.decision_agent = LoanDecisionAgent()
        self.compliance_agent = ComplianceActionAgent()

    async def process_application(
        self,
        app_id: str,
        application_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process loan application through agent workflow.

        Workflow steps:
        1. Applicant Profile Analysis
        2. Financial Risk Analysis
        3. Loan Decision Making
        4. Compliance Verification

        Args:
            app_id: Application ID
            application_data: Loan application details

        Returns:
            Final decision dictionary
        """

        try:
            print(f"🔄 Starting workflow for application {app_id}")

            # Step 1: Applicant Profile Analysis
            print(f"  1️⃣ Analyzing applicant profile...")
            db.update_state(app_id, ProcessingStatus.PROFILE_ANALYZED, {"status": "analyzing"})
            profile_result = self.profile_agent.analyze(application_data)
            db.update_state(app_id, ProcessingStatus.PROFILE_ANALYZED, profile_result)
            print(f"  ✅ Profile analysis complete: Risk={profile_result.get('profile_risk_level')}")

            # Step 2: Financial Risk Analysis
            print(f"  2️⃣ Analyzing financial risk...")
            db.update_state(app_id, ProcessingStatus.RISK_ANALYZED, {"status": "analyzing"})
            financial_result = self.financial_agent.analyze(application_data)
            db.update_state(app_id, ProcessingStatus.RISK_ANALYZED, financial_result)
            print(f"  ✅ Financial analysis complete: Risk={financial_result.get('financial_risk_level')}")

            # Step 3: Loan Decision Making
            print(f"  3️⃣ Making loan decision...")
            credit_score = application_data.get('credit_score', 750)
            decision = self.decision_agent.analyze(
                application_data,
                profile_result,
                financial_result,
                credit_score
            )
            print(f"  ✅ Decision made: {decision.get('approval_status')}")

            # Step 4: Compliance Verification
            print(f"  4️⃣ Verifying compliance...")
            compliance_result = self.compliance_agent.analyze(application_data, decision)
            print(f"  ✅ Compliance verified: {compliance_result.get('compliance_status')}")

            # Prepare final response
            final_decision = {
                'application_id': app_id,
                'status': decision.get('approval_status'),
                'interest_rate': decision.get('interest_rate'),
                'recommendation': decision.get('recommendation'),
                'risk_factors': decision.get('risk_factors', []),
                'confidence': decision.get('confidence', 0.0),
                'monthly_emi': decision.get('monthly_emi'),
                'conditions': decision.get('conditions', []),
                'compliance_status': compliance_result.get('compliance_status'),
                'workflow_completed_at': datetime.now().isoformat(),
                'audit_log': compliance_result.get('audit_log', ''),
                'profile_assessment': profile_result,
                'financial_assessment': financial_result,
                'compliance_assessment': compliance_result,
            }

            print(f"✅ Workflow complete for {app_id}")
            return final_decision

        except Exception as e:
            print(f"❌ Workflow error for {app_id}: {str(e)}")
            # Update state with error
            db.update_state(app_id, ProcessingStatus.FAILED, {
                'error': str(e),
                'failed_at': datetime.now().isoformat()
            })
            raise
