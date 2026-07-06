"""
Enhanced Streamlit Loan Approval System - Chatbot Interface
Real-time status updates and conversational loan application analysis
"""
import streamlit as st
import requests
import time
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Backend API configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_SUBMIT_ENDPOINT = f"{API_BASE_URL}/api/submit-application"
API_STATUS_ENDPOINT = f"{API_BASE_URL}/api/application"

# Page configuration
st.set_page_config(
    page_title="🏦 AI Loan Chatbot",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for chatbot styling
st.markdown("""
    <style>
    .chatbot-container {
        max-width: 900px;
        margin: 0 auto;
    }
    .message-user {
        background-color: #e3f2fd;
        padding: 12px;
        border-radius: 8px;
        margin: 10px 0;
        border-left: 4px solid #2196F3;
    }
    .message-bot {
        background-color: #f5f5f5;
        padding: 12px;
        border-radius: 8px;
        margin: 10px 0;
        border-left: 4px solid #4CAF50;
    }
    .message-status {
        background-color: #fff9c4;
        padding: 12px;
        border-radius: 8px;
        margin: 10px 0;
        border-left: 4px solid #FBC02D;
    }
    .decision-approved {
        background-color: #d4edda;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #28a745;
        margin: 10px 0;
    }
    .decision-rejected {
        background-color: #f8d7da;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #dc3545;
        margin: 10px 0;
    }
    .decision-review {
        background-color: #fff3cd;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #ffc107;
        margin: 10px 0;
    }
    .analysis-step {
        padding: 10px;
        margin: 5px 0;
        border-left: 3px solid #2196F3;
        background-color: #f0f7ff;
    }
    </style>
""", unsafe_allow_html=True)


def check_api_health():
    """Check if backend API is healthy."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=10)
        return response.status_code == 200
    except:
        return False


def submit_application_to_api(app_data):
    """Submit application to backend API."""
    try:
        response = requests.post(API_SUBMIT_ENDPOINT, json=app_data, timeout=30)
        if response.status_code in [200, 201]:
            return response.json()
        else:
            raise Exception(f"API Error: {response.status_code}")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to connect to API: {str(e)}")


def get_application_status(app_id):
    """Get application status from API."""
    try:
        response = requests.get(f"{API_STATUS_ENDPOINT}/{app_id}", timeout=30)
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"API Error: {response.status_code}")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to fetch status: {str(e)}")


def format_decision_message(decision):
    """Format decision into readable message."""
    status = decision.get('status', 'UNKNOWN')
    interest_rate = decision.get('interest_rate', 'N/A')
    confidence = decision.get('confidence', 0) * 100
    recommendation = decision.get('recommendation', '')
    risk_factors = decision.get('risk_factors', [])
    conditions = decision.get('conditions', [])
    monthly_emi = decision.get('monthly_emi')

    message = f"""
**Decision: {status}**

📊 **Decision Details:**
- Interest Rate: {interest_rate}%
- Confidence Score: {confidence:.1f}%
- Monthly EMI: ${monthly_emi:,.2f} if approved

📝 **Analysis:**
{recommendation}

⚠️ **Risk Factors Identified:**
"""
    for risk in risk_factors:
        message += f"\n• {risk}"

    if conditions:
        message += "\n\n✅ **Conditions Required:**"
        for condition in conditions:
            message += f"\n• {condition}"

    return message


def initialize_session():
    """Initialize session state variables."""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "current_application" not in st.session_state:
        st.session_state.current_application = None
    if "api_connected" not in st.session_state:
        st.session_state.api_connected = check_api_health()
    # Mark that this is the main app (for session state sharing with analytics page)
    if "app_page" not in st.session_state:
        st.session_state.app_page = "main"


def add_chat_message(role, content, message_type="default"):
    """Add message to chat history."""
    st.session_state.chat_history.append({
        "role": role,
        "content": content,
        "type": message_type,
        "timestamp": datetime.now()
    })


def display_chat_history():
    """Display chat history."""
    for message in st.session_state.chat_history:
        if message["role"] == "user":
            st.markdown(f'<div class="message-user"><strong>You:</strong> {message["content"]}</div>',
                       unsafe_allow_html=True)
        elif message["role"] == "status":
            st.markdown(f'<div class="message-status"><strong>📊 Status:</strong> {message["content"]}</div>',
                       unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="message-bot"><strong>🤖 Loan Bot:</strong><br>{message["content"]}</div>',
                       unsafe_allow_html=True)


def main():
    """Main chatbot application."""
    initialize_session()

    # Header
    st.title("🏦 AI Loan Approval Chatbot")
    st.markdown("Chat with our AI to get instant loan approval decisions")

    # Sidebar
    with st.sidebar:
        st.header("⚙️ System Status")
        if st.session_state.api_connected:
            st.success("✅ Backend Connected")
        else:
            st.error("❌ Backend Unavailable")
            st.info(f"Trying to connect to: {API_BASE_URL}")

        st.divider()

        if st.button("🗑️ Clear Chat History"):
            st.session_state.chat_history = []
            st.session_state.current_application = None
            st.rerun()

        st.divider()

        st.subheader("📋 Navigation")
        st.markdown("[📊 View Analytics →](./analytics)")
        st.markdown("*View all loan applications with status & recommendations*")

    # Main chat interface
    st.markdown("---")

    # Display welcome message
    if len(st.session_state.chat_history) == 0:
        add_chat_message("bot",
            "👋 Hello! I'm your AI Loan Approval Assistant. I can help you:\n\n"
            "1. **Apply for a loan** - Tell me your income, age, and credit score\n"
            "2. **Check application status** - Ask about a submitted application\n"
            "3. **View test scenarios** - See how our AI approves/rejects loans\n\n"
            "What would you like to do?",
            "default")

    # Display chat history
    display_chat_history()

    # Chat input area
    st.markdown("---")

    # Two options: Quick form or chat
    col1, col2 = st.columns([2, 1])

    with col2:
        input_method = st.radio("Input Method", ["Chat", "Form"], horizontal=True)

    if input_method == "Form":
        # Display current application status if exists
        if st.session_state.get("current_application"):
            current_app = st.session_state.current_application
            st.markdown(f"""
            <div style="background-color: #e3f2fd; padding: 15px; border-radius: 8px; margin-bottom: 20px; border-left: 4px solid #2196F3;">
            <h3 style="margin-top: 0;">✅ Application Submitted</h3>
            <p><strong>Application ID:</strong> <code>{current_app['application_id']}</code></p>
            <p><strong>Status:</strong> {current_app['status']}</p>
            <p><strong>Submitted at:</strong> {current_app['submitted_at']}</p>
            </div>
            """, unsafe_allow_html=True)

        # Quick application form
        st.subheader("📋 Quick Application Form")
        with st.form("quick_app_form"):
            col1, col2 = st.columns(2)

            with col1:
                age = st.number_input("Age", min_value=18, max_value=65, value=35)
                income = st.number_input("Annual Income ($)", min_value=0, value=75000, step=1000)
                employment = st.selectbox("Employment Type",
                    ["Salaried", "Self-Employed", "Freelancer", "Retired", "Student"])

            with col2:
                credit_score = st.number_input("Credit Score", min_value=300, max_value=900, value=750)
                loan_amount = st.number_input("Loan Amount ($)", min_value=0, value=250000, step=5000)
                tenure = st.number_input("Tenure (Months)", min_value=1, max_value=360, value=60)

            liabilities = st.number_input("Existing Liabilities ($)", min_value=0, value=0, step=1000)
            location = st.text_input("Location", value="New York, NY")

            if st.form_submit_button("🚀 Submit Application", use_container_width=True):
                # Add user message
                add_chat_message("user",
                    f"I want to apply for a loan:\n"
                    f"- Age: {age}\n"
                    f"- Income: ${income:,}\n"
                    f"- Credit Score: {credit_score}\n"
                    f"- Loan Amount: ${loan_amount:,}\n"
                    f"- Tenure: {tenure} months")

                # Store form data for API submission
                st.session_state.pending_submission = {
                    "age": age,
                    "income": income,
                    "employment_type": employment,
                    "credit_score": credit_score,
                    "loan_amount": loan_amount,
                    "tenure_months": tenure,
                    "existing_liabilities": liabilities,
                    "location": location
                }

                # Add processing message
                add_chat_message("bot",
                    "🔄 Received your application! Let me analyze it...",
                    "default")

                st.rerun()

    else:
        # Chat input
        user_input = st.text_input(
            "Your message:",
            placeholder="E.g., 'I want to apply for a loan with $100k income' or 'Check my application status'",
            key=f"chat_input_{len(st.session_state.chat_history)}"
        )

        if user_input:
            # Add user message
            add_chat_message("user", user_input)

            # Process user input
            if "apply" in user_input.lower() or "loan" in user_input.lower():
                # Show application form
                add_chat_message("bot",
                    "Great! Let me help you apply for a loan. Please fill out the form on the right side "
                    "or tell me your details:\n\n"
                    "I need to know:\n"
                    "• Your age (18-65)\n"
                    "• Annual income\n"
                    "• Employment type\n"
                    "• Credit score (300-900)\n"
                    "• Desired loan amount\n"
                    "• Loan tenure in months",
                    "default")
            else:
                add_chat_message("bot",
                    "I can help you with:\n"
                    "1. **Apply for a loan** - Tell me your financial details\n"
                    "2. **Check status** - Tell me your application ID\n"
                    "3. **View examples** - Ask to see test scenarios\n\n"
                    "What would you like?",
                    "default")

            st.rerun()

    # Process pending application submission
    if st.session_state.api_connected:
        # Check if we need to process a form submission
        if "pending_submission" in st.session_state:
            app_data = st.session_state.pending_submission

            # Submit to API
            try:
                add_chat_message("status", "Submitting application to AI analysis engine...")

                response = submit_application_to_api(app_data)
                app_id = response.get("application_id")
                submission_time = response.get("submission_time", datetime.now().isoformat())

                # Store current application in session
                st.session_state.current_application = {
                    "application_id": app_id,
                    "status": "SUBMITTED",
                    "submitted_at": submission_time
                }

                add_chat_message("status",
                    f"Application submitted! ID: {app_id}\n"
                    "Processing status: SUBMITTED")

                # Polling for results
                progress_bar = st.progress(0)
                status_text = st.empty()

                max_polls = 30
                for poll_count in range(max_polls):
                    time.sleep(1)

                    # Get status
                    status_response = get_application_status(app_id)
                    processing_status = status_response.get("processing_status", "UNKNOWN")

                    # Update progress
                    progress = (poll_count + 1) / max_polls
                    progress_bar.progress(progress)

                    status_messages = {
                        "SUBMITTED": "⏳ Received application",
                        "PROFILE_ANALYZED": "👤 Analyzed applicant profile",
                        "RISK_ANALYZED": "📊 Assessed financial risk",
                        "DECISION_MADE": "✅ Made approval decision",
                        "NOTIFICATION_SENT": "📧 Preparing decision letter"
                    }

                    status_text.text(f"🔄 {status_messages.get(processing_status, processing_status)}")

                    # Update current application status
                    if st.session_state.get("current_application"):
                        st.session_state.current_application["status"] = status_messages.get(processing_status, processing_status)

                    # Check if decision is ready
                    if status_response.get("decision"):
                        progress_bar.progress(1.0)
                        status_text.empty()

                        decision = status_response["decision"]

                        # Display decision
                        status_value = decision.get("status", "UNKNOWN")

                        if status_value == "APPROVED":
                            st.markdown(
                                f'<div class="decision-approved">'
                                f'<h3>✅ APPROVED!</h3>'
                                f'{format_decision_message(decision)}'
                                f'</div>',
                                unsafe_allow_html=True
                            )
                        elif status_value == "REJECTED":
                            st.markdown(
                                f'<div class="decision-rejected">'
                                f'<h3>❌ Not Approved</h3>'
                                f'{format_decision_message(decision)}'
                                f'</div>',
                                unsafe_allow_html=True
                            )
                        else:
                            st.markdown(
                                f'<div class="decision-review">'
                                f'<h3>⏳ Under Review</h3>'
                                f'{format_decision_message(decision)}'
                                f'</div>',
                                unsafe_allow_html=True
                            )

                        add_chat_message("bot",
                            f"📋 Application {app_id}\n"
                            f"Status: {status_value}\n"
                            f"Interest Rate: {decision.get('interest_rate', 'N/A')}%\n"
                            f"Confidence: {decision.get('confidence', 0)*100:.1f}%",
                            "default")

                        # Clear pending submission
                        del st.session_state.pending_submission

                        break

                if poll_count >= max_polls - 1:
                    add_chat_message("status",
                        "⏱️ Analysis taking longer than expected. Please check back shortly.")
                    progress_bar.empty()
                    status_text.empty()

            except Exception as e:
                add_chat_message("bot", f"❌ Error: {str(e)}", "default")
                if "pending_submission" in st.session_state:
                    del st.session_state.pending_submission



if __name__ == "__main__":
    main()
