"""
Analytics Page - Loan Application Status and Recommendations
"""
import streamlit as st
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Backend API configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_LIST_ENDPOINT = f"{API_BASE_URL}/api/applications"

# Page configuration
st.set_page_config(
    page_title="📊 Loan Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Loan Applications - Status & Recommendations")
st.markdown("View all submitted loan applications with their current status and AI recommendations")

# Custom CSS
st.markdown("""
    <style>
    .status-approved {
        background-color: #d4edda;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #28a745;
        margin: 10px 0;
    }
    .status-rejected {
        background-color: #f8d7da;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #dc3545;
        margin: 10px 0;
    }
    .status-review {
        background-color: #fff3cd;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #ffc107;
        margin: 10px 0;
    }
    .info-box {
        background-color: #e3f2fd;
        padding: 12px;
        border-radius: 8px;
        margin: 10px 0;
        border-left: 4px solid #2196F3;
    }
    </style>
""", unsafe_allow_html=True)


def get_all_applications():
    """Fetch all applications from API."""
    try:
        response = requests.get(API_LIST_ENDPOINT, timeout=30)
        return response.json().get("applications", [])
    except Exception as e:
        st.error(f"Error fetching applications: {str(e)}")
        return []


def display_analytics():
    """Display analytics dashboard - only current application."""

    # Get the most recently submitted application from the database
    try:
        response = requests.get(API_LIST_ENDPOINT, timeout=30)
        if response.status_code != 200:
            st.error("Error fetching applications from API")
            return

        all_apps = response.json().get("applications", [])

        if not all_apps:
            st.warning("📝 No applications submitted yet.")
            st.info("Please go back to the main chatbot and submit a loan application form to see your status and recommendation here.")
            return

        # Get the most recently submitted application (first in the list since they're ordered DESC)
        current_app_id = all_apps[0].get("application_id")

    except Exception as e:
        st.error(f"Error fetching applications: {str(e)}")
        return

    # Fetch only this application's details
    try:
        response = requests.get(f"{API_BASE_URL}/api/application/{current_app_id}", timeout=30)
        if response.status_code != 200:
            st.error(f"Error fetching application: Status {response.status_code}")
            return

        app_data = response.json()
        decision = app_data.get("decision", {})
        status_val = decision.get("status", "PENDING")

    except Exception as e:
        st.error(f"Error fetching application: {str(e)}")
        return

    # Display Application Status
    st.subheader("📋 Your Loan Application")

    # Application ID and Status
    col1, col2, col3 = st.columns(3)

    with col1:
        st.write("**Application ID:**")
        st.code(current_app_id, language="text")

    with col2:
        st.write("**Status:**")
        if status_val == "APPROVED":
            st.success(status_val)
        elif status_val == "REJECTED":
            st.error(status_val)
        else:
            st.warning(status_val)

    with col3:
        st.write("**Submitted:**")
        st.write(app_data.get('submission_time', 'N/A'))

    st.divider()

    # Decision Details
    st.subheader("🎯 Loan Decision")

    if decision:
        decision_col1, decision_col2 = st.columns(2)

        with decision_col1:
            st.write("**Processing Status:**")
            st.write(app_data.get('processing_status', 'N/A'))

        with decision_col2:
            st.write("**Decision Confidence:**")
            confidence = decision.get('confidence', 0) * 100
            st.write(f"**{confidence:.1f}%**")

        if decision.get("interest_rate"):
            interest_col1, interest_col2 = st.columns(2)
            with interest_col1:
                st.write("**Interest Rate:**")
                st.write(f"**{decision['interest_rate']}%**")
            with interest_col2:
                st.write("**Monthly EMI:**")
                st.write(f"**${decision.get('monthly_emi', 0):,.2f}**")

        st.divider()

        # Risk Factors
        st.subheader("⚠️ Risk Factors")
        risk_factors = decision.get("risk_factors", [])
        if risk_factors:
            for risk in risk_factors:
                st.write(f"• {risk}")
        else:
            st.write("*No risk factors identified*")

        st.divider()

        # AI Recommendation
        st.subheader("📝 AI Recommendation")
        recommendation = decision.get("recommendation", "No recommendation available")

        if status_val == "APPROVED":
            st.success(recommendation, icon="✅")
        elif status_val == "REJECTED":
            st.error(recommendation, icon="❌")
        else:
            st.warning(recommendation, icon="⏳")

        # Conditions if any
        conditions = decision.get("conditions", [])
        if conditions:
            st.divider()
            st.subheader("✅ Conditions Required")
            for condition in conditions:
                st.write(f"• {condition}")
    else:
        st.info("Application is being processed. Please refresh the page to see the decision.")


# Main execution
if __name__ == "__main__":
    display_analytics()

    # Auto-refresh info
    st.divider()
    st.info("💡 Tip: Refresh the page to see the latest applications and updates.")
