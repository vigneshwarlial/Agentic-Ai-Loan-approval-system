"""
Test script for the Loan Approval System
Run sample applications through the analysis engine
"""
import os
from datetime import datetime
from dotenv import load_dotenv
from loan_approval_agent import (
    LoanApplication,
    analyze_loan_application,
    format_decision_for_display
)

# Load environment variables
load_dotenv()


def create_test_applications():
    """Create diverse test applications."""
    return [
        LoanApplication(
            application_id="TEST-APPROVED-001",
            age=35,
            income=75000,
            employment_type="Salaried",
            credit_score=750,
            loan_amount=250000,
            tenure_months=60,
            existing_liabilities=0,
            location="New York, NY",
            timestamp=datetime.now().isoformat()
        ),
        LoanApplication(
            application_id="TEST-RISKY-002",
            age=28,
            income=50000,
            employment_type="Self-Employed",
            credit_score=620,
            loan_amount=300000,
            tenure_months=84,
            existing_liabilities=80000,
            location="Los Angeles, CA",
            timestamp=datetime.now().isoformat()
        ),
        LoanApplication(
            application_id="TEST-REJECTED-003",
            age=55,
            income=40000,
            employment_type="Freelancer",
            credit_score=550,
            loan_amount=400000,
            tenure_months=120,
            existing_liabilities=200000,
            location="Rural Area, TX",
            timestamp=datetime.now().isoformat()
        ),
        LoanApplication(
            application_id="TEST-GOOD-004",
            age=42,
            income=120000,
            employment_type="Salaried",
            credit_score=800,
            loan_amount=300000,
            tenure_months=60,
            existing_liabilities=50000,
            location="Seattle, WA",
            timestamp=datetime.now().isoformat()
        ),
        LoanApplication(
            application_id="TEST-YOUNG-005",
            age=24,
            income=60000,
            employment_type="Salaried",
            credit_score=700,
            loan_amount=150000,
            tenure_months=48,
            existing_liabilities=20000,
            location="Boston, MA",
            timestamp=datetime.now().isoformat()
        ),
    ]


def print_decision(application, decision):
    """Pretty print decision."""
    formatted = format_decision_for_display(decision)

    print("\n" + "=" * 70)
    print(f"APPLICATION: {application.application_id}")
    print("=" * 70)

    print(f"\n📋 APPLICANT DETAILS:")
    print(f"  Age: {application.age} years old")
    print(f"  Income: ${application.income:,.2f}/year")
    print(f"  Employment: {application.employment_type}")
    print(f"  Credit Score: {application.credit_score}")
    print(f"  Location: {application.location}")

    print(f"\n💰 LOAN DETAILS:")
    print(f"  Amount: ${application.loan_amount:,.2f}")
    print(f"  Tenure: {application.tenure_months} months")
    print(f"  Existing Liabilities: ${application.existing_liabilities:,.2f}")

    print(f"\n🔍 ANALYSIS RESULT:")
    print(f"  Status: {formatted['status']}")
    print(f"  Interest Rate: {formatted['interest_rate']}")
    print(f"  Confidence: {formatted['confidence']}")

    print(f"\n⚠️  RISK FACTORS:")
    for i, risk in enumerate(formatted['risk_factors'], 1):
        print(f"  {i}. {risk}")

    print(f"\n📝 RECOMMENDATION:")
    print(f"  {formatted['recommendation']}")
    print("=" * 70)


def run_tests():
    """Run test applications through the system."""
    api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        print("❌ Error: ANTHROPIC_API_KEY not found in environment")
        print("Please set your API key in .env file")
        return

    print("🚀 Starting Loan Approval System Tests...")
    print(f"API Key: {api_key[:10]}..." if len(api_key) > 10 else "API Key: *")

    test_apps = create_test_applications()
    print(f"\nRunning {len(test_apps)} test applications...")

    results = []

    for i, application in enumerate(test_apps, 1):
        print(f"\n[{i}/{len(test_apps)}] Processing {application.application_id}...")

        try:
            decision = analyze_loan_application(application, api_key)
            results.append((application, decision))
            print_decision(application, decision)
        except Exception as e:
            print(f"❌ Error processing {application.application_id}: {e}")

    # Print summary
    print("\n\n" + "🎯 TEST SUMMARY " + "=" * 55)
    print(f"Total Tests Run: {len(results)}")

    approved = sum(1 for _, d in results if d.status.value == "APPROVED")
    rejected = sum(1 for _, d in results if d.status.value == "REJECTED")
    under_review = sum(1 for _, d in results if d.status.value == "UNDER_REVIEW")

    print(f"✅ Approved: {approved}")
    print(f"❌ Rejected: {rejected}")
    print(f"⏳ Under Review: {under_review}")

    if len(results) > 0:
        approval_rate = (approved / len(results)) * 100
        print(f"\nApproval Rate: {approval_rate:.1f}%")

    print("\n💡 Interpretation Guide:")
    print("  - APPROVED: Ready to proceed with loan disbursement")
    print("  - REJECTED: Application does not meet lending criteria")
    print("  - UNDER_REVIEW: Requires manual review or additional info")

    print("\n✨ Test completed successfully!")


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════════════════════════╗
║          🏦 AI LOAN APPROVAL SYSTEM - TEST SUITE                      ║
║                                                                        ║
║  This test will run 5 diverse loan applications through the AI        ║
║  analysis engine to verify system functionality.                      ║
╚════════════════════════════════════════════════════════════════════════╝
    """)

    run_tests()
