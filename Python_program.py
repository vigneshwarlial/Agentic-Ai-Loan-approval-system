"""
Quick Start Example - Loan Approval System
Run a single loan application analysis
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

# Get API key from environment
api_key = os.getenv("ANTHROPIC_API_KEY")

if not api_key:
    print("❌ Error: ANTHROPIC_API_KEY not set in environment")
    print("Please set it in .env file or as an environment variable")
    exit(1)

# Create a sample loan application
print("🏦 AI Loan Approval System - Quick Start")
print("=" * 50)

application = LoanApplication(
    application_id="DEMO-APP-001",
    age=35,
    income=75000,
    employment_type="Salaried",
    credit_score=750,
    loan_amount=250000,
    tenure_months=60,
    existing_liabilities=0,
    location="New York, NY",
    timestamp=datetime.now().isoformat()
)

print(f"\n📋 Application Details:")
print(f"  Application ID: {application.application_id}")
print(f"  Age: {application.age}")
print(f"  Income: ${application.income:,.2f}")
print(f"  Employment: {application.employment_type}")
print(f"  Credit Score: {application.credit_score}")
print(f"  Loan Amount: ${application.loan_amount:,.2f}")
print(f"  Tenure: {application.tenure_months} months")

print(f"\n🤔 Analyzing application...")

# Analyze the application
decision = analyze_loan_application(application, api_key)

# Format and display the decision
formatted = format_decision_for_display(decision)

print(f"\n✅ Analysis Complete!")
print(f"  Status: {formatted['status']}")
print(f"  Interest Rate: {formatted['interest_rate']}")
print(f"  Confidence: {formatted['confidence']}")
print(f"\n⚠️  Risk Factors:")
for risk in formatted['risk_factors']:
    print(f"  • {risk}")

print(f"\n📝 Recommendation:")
print(f"  {formatted['recommendation']}")

print("\n" + "=" * 50)
print("✨ For full UI experience, run: streamlit run app.py")
