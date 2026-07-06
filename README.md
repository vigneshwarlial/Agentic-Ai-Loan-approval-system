# 🏦 AI-Powered Loan Approval System

An intelligent loan approval system powered by Claude AI with a modernized **microservices architecture** featuring multi-agent orchestration, FastAPI backend, and LangGraph workflow engine.

## Overview

This system leverages Claude AI to analyze loan applications automatically, evaluating applicants based on:
- **Applicant Profile**: Age, income, employment type
- **Credit Assessment**: Credit score evaluation
- **Loan Parameters**: Amount, tenure, terms
- **Financial Health**: Existing liabilities, debt-to-income ratio
- **Geographic Factors**: Location-based economic considerations

## 🏗️ Architecture (v2.0 - Microservices)

```
┌─────────────────────────────────────────────────────────────────┐
│                     PRESENTATION LAYER                          │
│                    (Streamlit Chatbot UI)                       │
│              📱 Submit Application → Track Status               │
└────────────────────┬────────────────────────────────────────────┘
                     │ HTTP
                     ↓
┌────────────────────────────────────────────────────────────────┐
│                  MICROSERVICE LAYER (FastAPI)                  │
│    POST /api/submit-application                               │
│    GET  /api/application/{app_id}                             │
│    GET  /api/applications                                     │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ↓
┌────────────────────────────────────────────────────────────────┐
│              ORCHESTRATION LAYER (LangGraph)                   │
│    Workflow: Profile → Risk → Decision → Compliance           │
└────┬───────────────┬────────────┬─────────────┬────────────────┘
     │               │            │             │
     ↓               ↓            ↓             ↓
┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
│ Profile  │  │Financial │  │  Loan    │  │Compliance│
│  Agent   │  │   Risk   │  │Decision  │  │  Agent   │
│          │  │  Agent   │  │  Agent   │  │          │
└────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘
     │            │             │             │
     └─────┬──────┴─────────────┴─────────────┘
           │ All agents call Claude AI
           ↓
┌──────────────────────────────────────────────────────────────────┐
│             MCP SERVERS (Data APIs - Optional)                   │
│  • Applicant DB  • Risk Rules  • Decision Synthesis • Notification
└──────────────────────────────────────────────────────────────────┘
```

## Features

### 🤖 Multi-Agent AI System
- **Applicant Profile Agent**: Analyzes demographics and employment stability
- **Financial Risk Agent**: Evaluates income, debt ratios, financial capability  
- **Loan Decision Agent**: Makes approval/rejection decision with interest rates
- **Compliance Agent**: Verifies regulatory requirements and logs audit trail

### 📋 Core Functionality
- **AI-Powered Multi-Agent Analysis**: Each agent specializes in one aspect
- **Real-time Processing**: Applications analyzed in 7-14 seconds
- **Risk Assessment**: Comprehensive risk factors from all angles
- **Interest Rate Calculation**: AI-determined rates based on risk profile
- **State Tracking**: Complete audit trail at each workflow step

### 💻 User Interface & API
- **Streamlit Web App**: Responsive UI for loan submission and tracking
- **RESTful API**: Third-party integration ready (FastAPI)
- **Real-time Status**: Polls for decision as agents complete
- **Analytics Dashboard**: System architecture and approval statistics

### 📊 Data Management & Scalability
- **Persistent Storage**: JSON files (upgradeable to PostgreSQL)
- **Stateful Workflow**: State saved at each agent step
- **Background Processing**: Applications processed asynchronously
- **Database Abstraction**: Easy upgrade to production databases
- **Status Monitoring**: Real-time updates on application status

## Installation

### Prerequisites
- Python 3.8+
- Anthropic API Key ([Get one here](https://console.anthropic.com))

### Setup Steps

1. **Clone or navigate to the project:**
```bash
cd "/home/ubuntu/Desktop/Loan Approval System"
```

2. **Create and activate a virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables:**
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

5. **Run the Streamlit app:**
```bash
streamlit run app.py
```

The app will be available at `http://localhost:8501`

## Usage

### Submitting a Loan Application

1. Open the **"📋 New Application"** tab
2. Fill in the applicant information:
   - Age, annual income, employment type
   - Location
3. Enter loan details:
   - Credit score
   - Requested loan amount
   - Loan tenure (months)
   - Existing liabilities
4. Click **"🚀 Analyze Application"**
5. View the instant analysis with approval decision and interest rate

### Tracking Applications

1. Go to **"📊 Status Tracker"** tab
2. Search by Application ID (optional)
3. Click **"📄 View Details"** to see full analysis
4. Monitor status: Approved ✅ | Rejected ❌ | Under Review ⏳

### Viewing Analytics

1. Open **"📈 Analytics"** tab
2. See key metrics:
   - Total applications processed
   - Approval/rejection counts
   - Overall approval rate
   - Average applicant metrics

## Loan Analysis Criteria

The AI agent evaluates applications using:

### Credit Score Assessment
- **300-600**: High risk (typically rejected unless exceptional circumstances)
- **600-750**: Moderate risk (approval possible with higher rates)
- **750-900**: Low risk (higher approval probability)

### Debt-to-Income Ratio
- **Below 36%**: Excellent
- **36-43%**: Good
- **Above 43%**: High risk (typically rejected)

### Loan-to-Income Ratio
- Should not exceed 5x annual income for approval

### Employment Stability
- **Salaried**: Most favorable
- **Self-Employed**: Moderate (requires more scrutiny)
- **Freelancer**: Higher risk
- **Retired/Student**: May require guarantor

### Geographic Factors
- Economic conditions by location
- Regional lending standards
- Cost of living adjustments

## File Structure

```
Loan Approval System/
├── app.py                      # Main Streamlit application
├── loan_approval_agent.py      # AI agent logic and analysis
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variable template
├── applications.json          # Stored applications (auto-generated)
├── README.md                  # This file
└── Python_program.py          # Original basic API example
```

## API Integration

The system uses the Anthropic Claude API with the following configuration:

- **Model**: Claude Opus 4.8 (for complex analysis)
- **Max Tokens**: 1024 (for detailed responses)
- **Temperature**: Default (for consistent decisions)

### Key Classes

**LoanApplication**: Dataclass containing applicant and loan information
**LoanDecision**: Dataclass with approval status, interest rate, and recommendation
**ApprovalStatus**: Enum with APPROVED, REJECTED, UNDER_REVIEW states

## Response Format

The AI agent returns structured JSON with:

```json
{
    "approval_status": "APPROVED|REJECTED|UNDER_REVIEW",
    "interest_rate": 7.5,
    "recommendation": "Detailed analysis explanation...",
    "risk_factors": ["Factor 1", "Factor 2", ...],
    "confidence_score": 0.92,
    "monthly_emi": 4500.00,
    "conditions": ["Condition 1", "Condition 2", ...]
}
```

## Customization

### Adjusting Analysis Criteria

Edit the `create_loan_analysis_prompt()` function in `loan_approval_agent.py` to:
- Change DTI thresholds
- Modify credit score tiers
- Adjust loan-to-income ratios
- Add custom rules

### Changing AI Model

Update the model in `analyze_loan_application()`:
```python
model="claude-opus-4-8"  # Change to another Claude model
```

Available models:
- `claude-opus-4-8` (Recommended for complex analysis)
- `claude-sonnet-5` (Balance of speed and capability)
- `claude-haiku-4-5` (Fast, lightweight)

## Security Considerations

1. **API Key Management**:
   - Never commit `.env` file
   - Use environment variables in production
   - Rotate keys regularly

2. **Data Protection**:
   - Store `applications.json` securely
   - Implement encryption for sensitive data in production
   - Consider database instead of JSON for production

3. **Rate Limiting**:
   - Implement API rate limiting for production deployment
   - Monitor token usage

## Troubleshooting

### Issue: "API key not found"
**Solution**: Ensure your `.env` file contains `ANTHROPIC_API_KEY=your-key`

### Issue: "ModuleNotFoundError"
**Solution**: Ensure all dependencies are installed: `pip install -r requirements.txt`

### Issue: "Connection timeout"
**Solution**: Check internet connection and API endpoint availability

### Issue: JSON parsing error
**Solution**: The agent falls back to UNDER_REVIEW status if response format is unexpected

## Performance

- **Analysis Time**: ~2-5 seconds per application
- **Storage**: ~1KB per application (JSON)
- **Concurrent Users**: Limited by Streamlit (single-threaded by default)

## Future Enhancements

- [ ] Database integration (PostgreSQL/MongoDB)
- [ ] Multi-user support with authentication
- [ ] Advanced ML-based scoring
- [ ] Document upload and verification
- [ ] API endpoints for integration
- [ ] Batch processing
- [ ] Webhooks for approval notifications
- [ ] Audit trail and compliance reporting
- [ ] Custom business rules engine
- [ ] Integration with external credit bureaus

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation at [console.anthropic.com](https://console.anthropic.com)
3. Check Streamlit documentation at [docs.streamlit.io](https://docs.streamlit.io)

## License

This project is provided as-is for educational and commercial use.

## Disclaimer

This system is for demonstration purposes. For production use in actual lending:
- Consult with financial compliance experts
- Implement proper KYC/AML procedures
- Ensure FCRA and other regulatory compliance
- Use proper data encryption and storage
- Implement comprehensive audit trails
- Consider human review of high-value decisions

---

Built with ❤️ using Claude AI and Streamlit
