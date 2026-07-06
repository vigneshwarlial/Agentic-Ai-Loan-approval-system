"""
Streamlit-based Loan Approval System Chatbot
Provides a user-friendly interface for loan applications and status tracking
"""
import streamlit as st
import json
import os
import requests
import time
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Backend API configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_SUBMIT_ENDPOINT = f"{API_BASE_URL}/api/submit-application"
API_STATUS_ENDPOINT = f"{API_BASE_URL}/api/application"
API_LIST_ENDPOINT = f"{API_BASE_URL}/api/applications"

# Page configuration
st.set_page_config(
    page_title="AI Loan Approval System",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    .decision-approved {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
    }
    .decision-rejected {
        background-color: #f8d7da;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #dc3545;
    }
    .decision-review {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
    }
    </style>
""", unsafe_allow_html=True)


def initialize_session():
    """Initialize session state variables."""
    if "applications" not in st.session_state:
        st.session_state.applications = {}
    if "decisions" not in st.session_state:
        st.session_state.decisions = {}
    if "refresh_counter" not in st.session_state:
        st.session_state.refresh_counter = 0
    # Check API connectivity
    if "api_connected" not in st.session_state:
        st.session_state.api_connected = check_api_health()


def save_application(app_id, application_data):
    """Save application to session state."""
    st.session_state.applications[app_id] = application_data


def save_decision(app_id, decision):
    """Save decision to session state."""
    st.session_state.decisions[app_id] = decision


def load_applications_from_file():
    """Load applications from JSON file if it exists."""
    if os.path.exists("applications.json"):
        with open("applications.json", "r") as f:
            return json.load(f)
    return {}


def save_applications_to_file():
    """Save all applications to JSON file."""
    data_to_save = {}
    for app_id, app_data in st.session_state.applications.items():
        data_to_save[app_id] = {
            **app_data,
            "decision": st.session_state.decisions.get(app_id, {})
        }
    with open("applications.json", "w") as f:
        json.dump(data_to_save, f, indent=2)


def check_api_health() -> bool:
    """Check if backend API is healthy."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def submit_application_to_api(app_data: dict) -> dict:
    """Submit application to backend API.

    Args:
        app_data: Application data dictionary

    Returns:
        API response with application ID and status
    """
    try:
        response = requests.post(
            API_SUBMIT_ENDPOINT,
            json=app_data,
            timeout=5
        )
        if response.status_code in [200, 201]:
            return response.json()
        else:
            raise Exception(f"API Error: {response.status_code} - {response.text}")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to connect to API: {str(e)}")


def get_application_status(app_id: str) -> dict:
    """Get application status and decision from API.

    Args:
        app_id: Application ID

    Returns:
        Application status and decision if available
    """
    try:
        response = requests.get(
            f"{API_STATUS_ENDPOINT}/{app_id}",
            timeout=5
        )
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"API Error: {response.status_code}")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to fetch status: {str(e)}")


def get_all_applications() -> dict:
    """Get all applications from API.

    Returns:
        List of all applications with statuses
    """
    try:
        response = requests.get(
            API_LIST_ENDPOINT,
            timeout=5
        )
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"API Error: {response.status_code}")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to fetch applications: {str(e)}")


def validate_application_data(age, income, credit_score, loan_amount, tenure):
    """Validate application input data."""
    errors = []
    if age < 18 or age > 65:
        errors.append("Age must be between 18 and 65")
    if income <= 0:
        errors.append("Income must be positive")
    if not (300 <= credit_score <= 900):
        errors.append("Credit score must be between 300 and 900")
    if loan_amount <= 0:
        errors.append("Loan amount must be positive")
    if tenure <= 0 or tenure > 360:
        errors.append("Tenure must be between 1 and 360 months")
    return errors


def main():
    """Main Streamlit application."""
    initialize_session()

    st.title("🏦 AI-Powered Loan Approval System")
    st.markdown("---")

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        if st.session_state.api_connected:
            st.success("✅ Backend API Connected")
        else:
            st.error("❌ Backend API Unavailable")
            st.info(f"Trying to connect to: {API_BASE_URL}")
        st.info("Using Streamlit + FastAPI + Multi-Agent Orchestration")

    # Load existing applications
    if not st.session_state.applications:
        st.session_state.applications = load_applications_from_file()

    # Main tabs
    tab1, tab2, tab3 = st.tabs(["📋 New Application", "📊 Status Tracker", "📈 Analytics"])

    with tab1:
        st.header("Submit a New Loan Application")

        with st.form("loan_application_form"):
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Applicant Information")
                age = st.number_input(
                    "Age",
                    min_value=18,
                    max_value=65,
                    value=35,
                    help="Applicant's age in years"
                )
                income = st.number_input(
                    "Annual Income ($)",
                    min_value=0.0,
                    value=75000.0,
                    step=1000.0,
                    help="Annual gross income"
                )
                employment_type = st.selectbox(
                    "Employment Type",
                    ["Salaried", "Self-Employed", "Freelancer", "Retired", "Student"],
                    help="Type of employment"
                )
                location = st.text_input(
                    "Location",
                    value="New York, NY",
                    help="City, State"
                )

            with col2:
                st.subheader("Credit & Loan Information")
                credit_score = st.number_input(
                    "Credit Score",
                    min_value=300,
                    max_value=900,
                    value=750,
                    help="Credit score (300-900)"
                )
                loan_amount = st.number_input(
                    "Loan Amount ($)",
                    min_value=0.0,
                    value=250000.0,
                    step=5000.0,
                    help="Requested loan amount"
                )
                tenure_months = st.number_input(
                    "Tenure (Months)",
                    min_value=1,
                    max_value=360,
                    value=60,
                    help="Loan tenure in months"
                )
                existing_liabilities = st.number_input(
                    "Existing Liabilities ($)",
                    min_value=0.0,
                    value=0.0,
                    step=1000.0,
                    help="Current outstanding debts"
                )

            submit_button = st.form_submit_button("🚀 Analyze Application", use_container_width=True)

            if submit_button:
                # Validate inputs
                errors = validate_application_data(age, income, credit_score, loan_amount, tenure_months)
                if errors:
                    st.error("Validation errors:")
                    for error in errors:
                        st.error(f"• {error}")
                else:
                    # Create application
                    app_id = f"APP-{datetime.now().strftime('%Y%m%d%H%M%S')}"

                    application = LoanApplication(
                        application_id=app_id,
                        age=age,
                        income=income,
                        employment_type=employment_type,
                        credit_score=credit_score,
                        loan_amount=loan_amount,
                        tenure_months=tenure_months,
                        existing_liabilities=existing_liabilities,
                        location=location,
                        timestamp=datetime.now().isoformat()
                    )

                    if not st.session_state.api_connected:
                        st.error("❌ Cannot process application - Backend API is not connected")
                        st.info(f"Make sure the FastAPI backend is running on {API_BASE_URL}")
                    else:
                        with st.spinner("🔄 Submitting application to backend..."):
                            try:
                                # Prepare application data
                                app_data = {
                                    "age": age,
                                    "income": income,
                                    "employment_type": employment_type,
                                    "credit_score": credit_score,
                                    "loan_amount": loan_amount,
                                    "tenure_months": tenure_months,
                                    "existing_liabilities": existing_liabilities,
                                    "location": location,
                                }

                                # Submit to API
                                response = submit_application_to_api(app_data)
                                app_id = response.get("application_id", f"APP-{datetime.now().strftime('%Y%m%d%H%M%S')}")

                                st.success(f"✅ Application Submitted - ID: {app_id}")
                                st.info("📋 Your application is being analyzed by the AI Orchestration Engine...")
                                st.info("Status: " + response.get("processing_status", "SUBMITTED"))

                                # Show status placeholder
                                status_placeholder = st.empty()
                                decision_placeholder = st.empty()

                                # Poll for decision (max 30 seconds)
                                max_polls = 30
                                poll_count = 0

                                while poll_count < max_polls:
                                    poll_count += 1
                                    time.sleep(1)

                                    # Get status
                                    status_response = get_application_status(app_id)
                                    processing_status = status_response.get("processing_status", "SUBMITTED")

                                    status_placeholder.info(f"⏳ Processing... ({poll_count}s) - Status: {processing_status}")

                                    # Check if decision is ready
                                    if status_response.get("decision"):
                                        decision = status_response["decision"]
                                        status_placeholder.empty()

                                        # Display decision
                                        st.success(f"✅ Analysis Complete!")

                                        status = decision.get("status", "UNDER_REVIEW")
                                        interest_rate = decision.get("interest_rate", "N/A")
                                        confidence = decision.get("confidence", 0)

                                        if status == "APPROVED":
                                            decision_placeholder.markdown(
                                                f"""<div class="decision-approved">
                                                <h3>✅ Application Approved</h3>
                                                <p><b>Interest Rate:</b> {interest_rate}%</p>
                                                <p><b>Confidence:</b> {confidence*100:.1f}%</p>
                                                </div>""",
                                                unsafe_allow_html=True
                                            )
                                        elif status == "REJECTED":
                                            decision_placeholder.markdown(
                                                f"""<div class="decision-rejected">
                                                <h3>❌ Application Rejected</h3>
                                                <p><b>Confidence:</b> {confidence*100:.1f}%</p>
                                                </div>""",
                                                unsafe_allow_html=True
                                            )
                                        else:
                                            decision_placeholder.markdown(
                                                f"""<div class="decision-review">
                                                <h3>⏳ Under Review</h3>
                                                <p><b>Confidence:</b> {confidence*100:.1f}%</p>
                                                </div>""",
                                                unsafe_allow_html=True
                                            )

                                        with st.expander("📝 Full Analysis Report", expanded=True):
                                            col1, col2 = st.columns(2)
                                            with col1:
                                                st.subheader("Decision Details")
                                                st.write(f"**Status:** {decision.get('status')}")
                                                st.write(f"**Interest Rate:** {decision.get('interest_rate', 'N/A')}")
                                                st.write(f"**Confidence:** {decision.get('confidence', 0)*100:.1f}%")
                                                if decision.get('monthly_emi'):
                                                    st.write(f"**Monthly EMI:** ${decision.get('monthly_emi'):,.2f}")
                                            with col2:
                                                st.subheader("Risk Factors")
                                                for i, risk in enumerate(decision.get("risk_factors", []), 1):
                                                    st.write(f"{i}. {risk}")

                                            st.subheader("Recommendation")
                                            st.info(decision.get('recommendation', 'No recommendation'))

                                            if decision.get('conditions'):
                                                st.subheader("Conditions")
                                                for condition in decision.get('conditions', []):
                                                    st.write(f"• {condition}")

                                        break

                                if poll_count >= max_polls:
                                    st.warning("⏱️ Analysis is taking longer than expected. Check status in the Status Tracker tab.")

                            except Exception as e:
                                st.error(f"❌ Error submitting application: {str(e)}")

    with tab2:
        st.header("Track Application Status")

        # Refresh button
        col1, col2 = st.columns([3, 1])
        with col1:
            search_id = st.text_input(
                "Search by Application ID",
                placeholder="APP-20240702..."
            )
        with col2:
            if st.button("🔄 Refresh", use_container_width=True):
                st.session_state.refresh_counter += 1
                st.rerun()

        try:
            # Get all applications from API
            if st.session_state.api_connected:
                apps_response = get_all_applications()
                applications = apps_response.get("applications", [])

                if not applications:
                    st.info("No applications submitted yet. Create a new application to get started!")
                else:
                    st.info(f"📋 Showing {len(applications)} application(s)")

                    # Display applications
                    for app in applications:
                        app_id = app.get("application_id")
                        processing_status = app.get("processing_status", "UNKNOWN")

                        if search_id and search_id not in app_id:
                            continue

                        with st.container(border=True):
                            col1, col2, col3 = st.columns([2, 2, 1])

                            with col1:
                                st.subheader(app_id)
                                st.caption(f"📅 {app.get('submission_time', 'N/A')}")
                                st.caption(f"Status: {processing_status}")

                            with col2:
                                decision = app.get("decision")
                                if decision:
                                    status = decision.get("status", "UNKNOWN")
                                    if status == "APPROVED":
                                        st.success(f"✅ {status}")
                                    elif status == "REJECTED":
                                        st.error(f"❌ {status}")
                                    else:
                                        st.warning(f"⏳ {status}")
                                else:
                                    st.info(f"⏳ {processing_status}")

                            with col3:
                                if st.button("📄 View Details", key=f"view_{app_id}"):
                                    st.session_state[f"expand_{app_id}"] = True

                            if st.session_state.get(f"expand_{app_id}", False):
                                st.divider()

                                # Get full details
                                full_app = get_application_status(app_id)

                                # Parse stored application data
                                submission_time = full_app.get("submission_time", "N/A")
                                last_updated = full_app.get("last_updated", "N/A")

                                st.write(f"**Submission Time:** {submission_time}")
                                st.write(f"**Last Updated:** {last_updated}")
                                st.write(f"**Processing Status:** {processing_status}")

                                if full_app.get("error_message"):
                                    st.error(f"Error: {full_app['error_message']}")

                                decision = full_app.get("decision")
                                if decision:
                                    st.divider()
                                    col1, col2 = st.columns(2)

                                    with col1:
                                        st.write("**Decision Details:**")
                                        st.write(f"Status: {decision.get('status')}")
                                        st.write(f"Interest Rate: {decision.get('interest_rate', 'N/A')}")
                                        st.write(f"Confidence: {decision.get('confidence', 0)*100:.1f}%")
                                        if decision.get('monthly_emi'):
                                            st.write(f"Monthly EMI: ${decision.get('monthly_emi'):,.2f}")

                                    with col2:
                                        st.write("**Risk Factors:**")
                                        for risk in decision.get("risk_factors", []):
                                            st.write(f"• {risk}")

                                    st.write("**Recommendation:**")
                                    st.info(decision.get('recommendation', 'No recommendation'))

                                    if decision.get('conditions'):
                                        st.write("**Conditions:**")
                                        for cond in decision.get('conditions', []):
                                            st.write(f"• {cond}")

            else:
                st.error("❌ Cannot load applications - Backend API is not connected")

        except Exception as e:
            st.error(f"❌ Error loading applications: {str(e)}")

    with tab3:
        st.header("Analytics Dashboard")

        try:
            if not st.session_state.api_connected:
                st.error("❌ Cannot load analytics - Backend API is not connected")
            else:
                # Get all applications from API
                apps_response = get_all_applications()
                applications = apps_response.get("applications", [])

                if not applications:
                    st.info("No data available yet. Submit applications to see analytics.")
                else:
                    # Calculate statistics
                    total_apps = len(applications)
                    approved = sum(1 for a in applications if a.get("decision", {}).get("status") == "APPROVED")
                    rejected = sum(1 for a in applications if a.get("decision", {}).get("status") == "REJECTED")
                    under_review = sum(1 for a in applications if a.get("decision", {}).get("status") == "UNDER_REVIEW")
                    processing = total_apps - approved - rejected - under_review

                    col1, col2, col3, col4, col5 = st.columns(5)
                    with col1:
                        st.metric("Total Applications", total_apps)
                    with col2:
                        st.metric("✅ Approved", approved)
                    with col3:
                        st.metric("❌ Rejected", rejected)
                    with col4:
                        st.metric("⏳ Under Review", under_review)
                    with col5:
                        st.metric("🔄 Processing", processing)

                    # Approval rate
                    if approved + rejected > 0:
                        decided = approved + rejected
                        approval_rate = (approved / decided) * 100
                        st.progress(min(approval_rate / 100, 1.0))
                        st.caption(f"Approval Rate (Decided): {approval_rate:.1f}% ({approved}/{decided})")

                    st.divider()

                    # System Architecture info
                    st.subheader("🏗️ System Architecture")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.info("""
                        **Multi-Layer Microservices:**
                        1. **Presentation**: Streamlit UI
                        2. **API**: FastAPI Microservice
                        3. **Orchestration**: LangGraph Workflow
                        4. **Agents**: Specialized analyzers
                        5. **MCP Servers**: Data APIs
                        """)
                    with col2:
                        st.info("""
                        **Workflow Steps:**
                        1️⃣ Applicant Profile Analysis
                        2️⃣ Financial Risk Assessment
                        3️⃣ Loan Decision Making
                        4️⃣ Compliance Verification
                        """)

                    st.divider()
                    st.subheader("📊 Application Statistics")

                    if total_apps > 0:
                        # Note: We don't have raw applicant data from the API, so show decision stats
                        avg_confidence = sum(a.get("decision", {}).get("confidence", 0) for a in applications if a.get("decision")) / total_apps if applications else 0

                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Average Confidence Score", f"{avg_confidence*100:.1f}%")
                        with col2:
                            st.metric("Processing Completion Rate", f"{(decided/total_apps)*100:.1f}%")

        except Exception as e:
            st.error(f"❌ Error loading analytics: {str(e)}")


if __name__ == "__main__":
    main()
