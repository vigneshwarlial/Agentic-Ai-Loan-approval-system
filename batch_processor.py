"""
Batch processing for loan applications
Allows processing multiple applications from CSV or JSON files
"""
import csv
import json
import os
from datetime import datetime
from typing import List, Dict
from loan_approval_agent import (
    LoanApplication,
    analyze_loan_application,
    format_decision_for_display
)


def load_applications_from_csv(filepath: str) -> List[LoanApplication]:
    """Load applications from a CSV file."""
    applications = []
    try:
        with open(filepath, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                app = LoanApplication(
                    application_id=row.get('application_id', f"APP-{datetime.now().isoformat()}"),
                    age=int(row['age']),
                    income=float(row['income']),
                    employment_type=row['employment_type'],
                    credit_score=int(row['credit_score']),
                    loan_amount=float(row['loan_amount']),
                    tenure_months=int(row['tenure_months']),
                    existing_liabilities=float(row.get('existing_liabilities', 0)),
                    location=row.get('location', 'Unknown'),
                    timestamp=datetime.now().isoformat()
                )
                applications.append(app)
    except Exception as e:
        print(f"Error loading CSV: {e}")
    return applications


def load_applications_from_json(filepath: str) -> List[LoanApplication]:
    """Load applications from a JSON file."""
    applications = []
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)
            if isinstance(data, list):
                items = data
            else:
                items = data.get('applications', [])

            for item in items:
                app = LoanApplication(
                    application_id=item.get('application_id', f"APP-{datetime.now().isoformat()}"),
                    age=int(item['age']),
                    income=float(item['income']),
                    employment_type=item['employment_type'],
                    credit_score=int(item['credit_score']),
                    loan_amount=float(item['loan_amount']),
                    tenure_months=int(item['tenure_months']),
                    existing_liabilities=float(item.get('existing_liabilities', 0)),
                    location=item.get('location', 'Unknown'),
                    timestamp=datetime.now().isoformat()
                )
                applications.append(app)
    except Exception as e:
        print(f"Error loading JSON: {e}")
    return applications


def process_batch(
    applications: List[LoanApplication],
    api_key: str,
    output_file: str = "batch_results.json"
) -> Dict:
    """
    Process a batch of loan applications.

    Args:
        applications: List of LoanApplication objects
        api_key: Anthropic API key
        output_file: File to save results

    Returns:
        Dictionary with processing results and statistics
    """
    results = {
        "processed_at": datetime.now().isoformat(),
        "total_applications": len(applications),
        "decisions": []
    }

    approved = 0
    rejected = 0
    under_review = 0

    for i, application in enumerate(applications, 1):
        print(f"Processing {i}/{len(applications)}: {application.application_id}...")

        try:
            decision = analyze_loan_application(application, api_key)
            formatted_decision = format_decision_for_display(decision)

            result = {
                "application_id": application.application_id,
                "decision": formatted_decision,
                "applicant": {
                    "age": application.age,
                    "income": application.income,
                    "employment_type": application.employment_type,
                    "credit_score": application.credit_score,
                    "location": application.location
                },
                "loan": {
                    "amount": application.loan_amount,
                    "tenure_months": application.tenure_months,
                    "liabilities": application.existing_liabilities
                }
            }

            results["decisions"].append(result)

            # Update statistics
            status = formatted_decision["status"]
            if status == "APPROVED":
                approved += 1
            elif status == "REJECTED":
                rejected += 1
            else:
                under_review += 1

        except Exception as e:
            print(f"Error processing {application.application_id}: {e}")
            results["decisions"].append({
                "application_id": application.application_id,
                "error": str(e)
            })

    # Add summary
    results["summary"] = {
        "approved": approved,
        "rejected": rejected,
        "under_review": under_review,
        "approval_rate": f"{(approved / len(applications) * 100):.1f}%" if applications else "0%"
    }

    # Save results
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {output_file}")

    return results


def create_sample_csv():
    """Create a sample CSV file for testing."""
    sample_data = [
        {
            'application_id': 'APP-SAMPLE-001',
            'age': 35,
            'income': 75000,
            'employment_type': 'Salaried',
            'credit_score': 750,
            'loan_amount': 250000,
            'tenure_months': 60,
            'existing_liabilities': 0,
            'location': 'New York, NY'
        },
        {
            'application_id': 'APP-SAMPLE-002',
            'age': 28,
            'income': 65000,
            'employment_type': 'Self-Employed',
            'credit_score': 680,
            'loan_amount': 200000,
            'tenure_months': 48,
            'existing_liabilities': 50000,
            'location': 'San Francisco, CA'
        },
        {
            'application_id': 'APP-SAMPLE-003',
            'age': 55,
            'income': 45000,
            'employment_type': 'Freelancer',
            'credit_score': 580,
            'loan_amount': 300000,
            'tenure_months': 120,
            'existing_liabilities': 150000,
            'location': 'Rural, TX'
        }
    ]

    with open('sample_applications.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=sample_data[0].keys())
        writer.writeheader()
        writer.writerows(sample_data)

    print("Sample CSV created: sample_applications.csv")


def main():
    """Example usage of batch processor."""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python batch_processor.py <input_file> [api_key] [output_file]")
        print("       python batch_processor.py --create-sample  # Create sample CSV")
        print("       python batch_processor.py --help          # Show this help")
        sys.exit(1)

    command = sys.argv[1]

    if command == "--create-sample":
        create_sample_csv()
    elif command == "--help":
        print("Batch Loan Application Processor")
        print("=" * 50)
        print("Commands:")
        print("  --create-sample        Create sample CSV file")
        print("  <input_file>           Process CSV or JSON file")
        print("  --help                 Show this help message")
        print("\nExample:")
        print("  python batch_processor.py applications.csv your-api-key")
    else:
        # Process file
        input_file = command
        api_key = sys.argv[2] if len(sys.argv) > 2 else os.getenv("ANTHROPIC_API_KEY", "")
        output_file = sys.argv[3] if len(sys.argv) > 3 else "batch_results.json"

        if not api_key:
            print("Error: API key required. Set ANTHROPIC_API_KEY or pass as argument.")
            sys.exit(1)

        if not os.path.exists(input_file):
            print(f"Error: Input file '{input_file}' not found.")
            sys.exit(1)

        # Load applications
        if input_file.endswith('.csv'):
            print("Loading applications from CSV...")
            applications = load_applications_from_csv(input_file)
        elif input_file.endswith('.json'):
            print("Loading applications from JSON...")
            applications = load_applications_from_json(input_file)
        else:
            print("Error: File must be CSV or JSON")
            sys.exit(1)

        if not applications:
            print("No applications loaded.")
            sys.exit(1)

        print(f"Loaded {len(applications)} applications")
        print(f"Starting batch processing... Results will be saved to {output_file}")

        results = process_batch(applications, api_key, output_file)

        print("\n" + "=" * 50)
        print("BATCH PROCESSING SUMMARY")
        print("=" * 50)
        print(f"Total Applications: {results['summary']['approved'] + results['summary']['rejected'] + results['summary']['under_review']}")
        print(f"✅ Approved:        {results['summary']['approved']}")
        print(f"❌ Rejected:        {results['summary']['rejected']}")
        print(f"⏳ Under Review:    {results['summary']['under_review']}")
        print(f"Approval Rate:     {results['summary']['approval_rate']}")


if __name__ == "__main__":
    main()
