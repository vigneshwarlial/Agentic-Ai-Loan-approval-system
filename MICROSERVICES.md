# Microservices Architecture Implementation

## Overview

This document describes the modernized microservices architecture of the Loan Approval System, which has been refactored from a monolithic Streamlit application into a scalable multi-layer system with specialized agents and MCP servers.

## Architecture Layers

### 1. Presentation Layer (Streamlit)
**File**: `app.py` (modified)

The Streamlit chatbot UI has been updated to communicate with the backend API instead of making direct Claude API calls.

**Key Changes**:
- API client functions for backend communication
- Async polling for application status
- Real-time decision display as processing completes
- Status tracker with comprehensive filtering
- Analytics dashboard with system architecture info

**API Endpoints Used**:
- `POST /api/submit-application` - Submit new loan application
- `GET /api/application/{app_id}` - Get application status and decision
- `GET /api/applications` - List all applications

### 2. Microservice Layer (FastAPI)
**Files**: `backend/main.py`, `backend/models.py`, `backend/config.py`, `backend/database.py`

RESTful API backend that receives applications and orchestrates the multi-agent workflow.

**Key Endpoints**:
```
GET  /health                           - Health check
POST /api/submit-application           - Submit application (returns immediately)
GET  /api/application/{app_id}         - Get application status and decision
GET  /api/applications                 - List all applications
```

**Features**:
- Request validation using Pydantic models
- JSON-based database storage (applications.json, application_states.json)
- Background task processing
- CORS support for Streamlit communication
- State tracking at each workflow stage

**Processing Status States**:
- `SUBMITTED` - Application received
- `PROFILE_ANALYZED` - Applicant profile analyzed
- `RISK_ANALYZED` - Financial risk assessed
- `DECISION_MADE` - Final decision determined
- `NOTIFICATION_SENT` - Notification sent (if enabled)
- `FAILED` - Error during processing

### 3. Orchestration Layer (LangGraph-based)
**Files**: `orchestration/orchestrator.py`

Coordinates the multi-agent workflow, managing state transitions and agent communication.

**Workflow Steps**:
```
Application Submitted
    ↓
[1] Applicant Profile Agent
    ├─ Analyzes demographics
    ├─ Evaluates employment stability
    └─ Returns profile risk assessment
    ↓
[2] Financial Risk Agent
    ├─ Calculates DTI ratio
    ├─ Evaluates income sufficiency
    └─ Returns financial risk assessment
    ↓
[3] Loan Decision Agent
    ├─ Synthesizes all assessments
    ├─ Makes approval/rejection decision
    └─ Sets interest rate
    ↓
[4] Compliance Action Agent
    ├─ Verifies regulatory compliance
    ├─ Prepares notification
    └─ Logs audit trail
    ↓
Decision Saved & Returned to UI
```

### 4. Agent Layer
**Files**: `agents/base_agent.py`, `agents/applicant_profile_agent.py`, `agents/financial_risk_agent.py`, `agents/loan_decision_agent.py`, `agents/compliance_action_agent.py`

Specialized agents that each make independent Claude API calls for their domain of expertise.

#### ApplicantProfileAgent
- Analyzes applicant demographics and employment
- Returns profile risk level (LOW/MEDIUM/HIGH)
- Considers location economic factors

#### FinancialRiskAgent
- Evaluates income and debt ratios
- Calculates DTI and LTI
- Assesses income sufficiency
- Returns financial risk assessment

#### LoanDecisionAgent
- Takes inputs from both previous agents
- Makes final approval/rejection/under_review decision
- Calculates interest rate based on risk profile
- Uses more capable Claude model (claude-opus-4-5)

#### ComplianceActionAgent
- Verifies regulatory compliance
- Ensures all required checks passed
- Prepares notifications and audit logs
- Returns compliance verification status

### 5. MCP Servers (Data APIs)
**Files**: `mcp_servers/applicant_db_server.py`, `mcp_servers/risk_rules_server.py`, `mcp_servers/decision_synthesis_server.py`, `mcp_servers/notification_server.py`

RESTful APIs that provide data and rules to agents. In production, these can be upgraded to true MCP servers or external services.

#### Applicant DB Server (Port 8001)
```
GET /applicants/{app_id}
GET /applicants/{app_id}/history
GET /applicants/{app_id}/demographics
```
Returns applicant reference data, employment history, demographics.

#### Risk Rules Server (Port 8002)
```
GET /risk-bands/credit-scores
GET /risk-factors/employment
GET /thresholds/dti
GET /thresholds/loan-to-income
GET /interest-rates/base
```
Returns lending criteria, risk bands, and interest rate adjustments.

#### Decision Synthesis Server (Port 8003)
```
GET /decisions/approval-rules
GET /decisions/{app_id}/history
POST /synthesize
```
Provides approval logic and decision synthesis helpers.

#### Notification Server (Port 8004)
```
GET /notification-templates
POST /notify
POST /log-action
GET /audit-trail/{app_id}
```
Handles notifications and compliance audit logging.

## Data Flow

### Submission Flow
```
1. User fills form in Streamlit UI
   ↓
2. Form submitted to POST /api/submit-application
   ↓
3. FastAPI validates and saves application
   ↓
4. Background task queued with orchestrator
   ↓
5. Returns application ID immediately to user
   ↓
6. User sees "Processing..." status
```

### Processing Flow
```
1. Orchestrator receives application ID
   ↓
2. Calls ApplicantProfileAgent.analyze()
   ├─ Agent creates Claude prompt
   ├─ Agent calls Claude API
   ├─ Agent returns profile assessment
   ├─ State saved as PROFILE_ANALYZED
   ↓
3. Calls FinancialRiskAgent.analyze()
   ├─ Agent queries MCP risk rules
   ├─ Agent calls Claude API
   ├─ Agent returns financial assessment
   ├─ State saved as RISK_ANALYZED
   ↓
4. Calls LoanDecisionAgent.analyze()
   ├─ Agent takes both assessments as input
   ├─ Agent queries MCP decision synthesis
   ├─ Agent calls Claude with decision prompt
   ├─ Agent returns final decision
   ├─ State saved as DECISION_MADE
   ↓
5. Calls ComplianceActionAgent.analyze()
   ├─ Agent verifies compliance
   ├─ Agent queries MCP notification server
   ├─ Agent returns compliance status
   ├─ State saved (NOTIFICATION_SENT if enabled)
   ↓
6. Orchestrator returns final decision to API
   ↓
7. Decision saved to database
   ↓
8. Streamlit polls and displays decision
```

### Status Polling Flow
```
Streamlit (every 1 second)
   ↓
GET /api/application/{app_id}
   ↓
FastAPI queries database for state and decision
   ↓
Returns current processing status and decision (if ready)
   ↓
Streamlit updates UI
```

## Technology Stack

### Frontend
- **Streamlit 1.41.1** - Web UI framework
- **Requests 2.32.3** - HTTP client

### Backend API
- **FastAPI 0.109.0** - Web framework
- **Uvicorn 0.27.0** - ASGI server
- **Pydantic 2.6.0** - Data validation

### Orchestration & Agents
- **Anthropic SDK 0.42.0** - Claude API client
- **Custom LangGraph-style orchestration** - Workflow engine

### Configuration
- **python-dotenv 1.0.1** - Environment variable management

## Running the System

### Prerequisites
```bash
cd "Loan Approval System"
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Start All Services

#### 1. Start FastAPI Backend
```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
API available at `http://localhost:8000`
Health check: `curl http://localhost:8000/health`

#### 2. Start Streamlit UI
```bash
streamlit run app.py
```
UI available at `http://localhost:8501`

#### 3. (Optional) Start MCP Servers
Agents can optionally query these:
```bash
python mcp_servers/applicant_db_server.py      # Port 8001
python mcp_servers/risk_rules_server.py        # Port 8002
python mcp_servers/decision_synthesis_server.py # Port 8003
python mcp_servers/notification_server.py      # Port 8004
```

### Environment Variables
```bash
# Create .env file with:
ANTHROPIC_API_KEY=your_key_here

# Optional:
API_BASE_URL=http://localhost:8000
DEBUG=False
SERVICE_HOST=127.0.0.1
SERVICE_PORT=8000
```

## Configuration

### Models Used
- **Specialist Agents** (Profile, Financial, Compliance): `claude-sonnet-4-6`
- **Decision Agent** (Final decision): `claude-opus-4-5-20251101-v1:0`

Configure in `backend/config.py`:
```python
ANTHROPIC_MODEL_SPECIALIST = "claude-sonnet-4-6"
ANTHROPIC_MODEL_DECISION = "claude-opus-4-5-20251101-v1:0"
```

### Database
Default: JSON files
- Applications: `applications.json`
- States: `application_states.json`

Upgrade to production database by modifying `backend/database.py` and implementing a new Database adapter.

## API Examples

### Submit Application
```bash
curl -X POST http://localhost:8000/api/submit-application \
  -H "Content-Type: application/json" \
  -d '{
    "age": 35,
    "income": 75000,
    "employment_type": "Salaried",
    "credit_score": 750,
    "loan_amount": 250000,
    "tenure_months": 60,
    "existing_liabilities": 0,
    "location": "New York, NY"
  }'
```

**Response**:
```json
{
  "application_id": "APP-20260703015217",
  "processing_status": "SUBMITTED",
  "submission_time": "2026-07-03T01:52:17.551911",
  "last_updated": "2026-07-03T01:52:17.551911",
  "decision": null
}
```

### Get Status
```bash
curl http://localhost:8000/api/application/APP-20260703015217
```

**Response** (when decision ready):
```json
{
  "application_id": "APP-20260703015217",
  "processing_status": "DECISION_MADE",
  "submission_time": "2026-07-03T01:52:17.551911",
  "last_updated": "2026-07-03T01:53:04.125075",
  "decision": {
    "application_id": "APP-20260703015217",
    "status": "APPROVED",
    "interest_rate": 7.5,
    "recommendation": "Approved based on strong financial profile and credit score",
    "risk_factors": ["DTI Ratio: 22%", "Stable Employment"],
    "confidence": 0.92,
    "monthly_emi": 4166.67,
    "conditions": []
  }
}
```

### List All Applications
```bash
curl http://localhost:8000/api/applications
```

## Improvements Over Monolithic Architecture

| Aspect | Monolithic | Microservices |
|--------|-----------|---------------|
| **Scalability** | Single process bottleneck | Agents can be scaled independently |
| **Maintainability** | One large file | Organized into layers |
| **Testability** | Difficult to test parts | Each agent/layer testable independently |
| **Extensibility** | Requires full app restart | New agents can be added without redeployment |
| **Fault Isolation** | One failure crashes all | Individual agent failures are contained |
| **API Accessibility** | UI-only | RESTful API for third-party integrations |
| **Auditability** | Limited audit trail | Full state history at each step |
| **Deployment** | Single container | Multiple services for horizontal scaling |

## Future Enhancements

### Phase 2: Production Hardening
- [ ] Database migration to PostgreSQL
- [ ] Authentication and authorization (OAuth2)
- [ ] Rate limiting and request throttling
- [ ] Monitoring and alerting
- [ ] Logging aggregation (ELK stack)
- [ ] Error handling and retry logic

### Phase 3: Advanced Orchestration
- [ ] True LangGraph integration with tool_use
- [ ] Parallel agent execution
- [ ] Conditional branching based on risk scores
- [ ] Feedback loops for continuous improvement
- [ ] A/B testing different agent prompts

### Phase 4: Real MCP Servers
- [ ] Implement proper MCP protocol for servers
- [ ] Tool definitions for agent use
- [ ] External data source integration
- [ ] Database-backed MCP servers
- [ ] Service discovery

### Phase 5: Enterprise Features
- [ ] Multi-tenant isolation
- [ ] Custom workflow builder UI
- [ ] Batch processing queue
- [ ] Webhooks for external systems
- [ ] Analytics and reporting dashboard
- [ ] Mobile app
- [ ] API gateway with partner access

## Troubleshooting

### Backend API not connecting
```
Error: Backend API Unavailable
Solution: 
1. Check FastAPI is running: ps aux | grep uvicorn
2. Check port 8000: lsof -i :8000
3. Check logs: tail -f /tmp/api.log
```

### Model access denied error
```
Error: key not allowed to access model
Solution:
1. Update ANTHROPIC_MODEL_SPECIALIST and ANTHROPIC_MODEL_DECISION in backend/config.py
2. Use models available in your account
3. Check available models: https://console.anthropic.com
```

### Slow processing
```
Symptom: Application takes >10 seconds
Causes:
1. Claude API latency (most common)
2. Multiple agent calls sequentially
Solution:
1. Use faster models (Claude Sonnet instead of Opus)
2. Implement parallel agent execution
```

### JSON parsing errors
```
Error: ComplianceActionAgent JSON Parse Error
Solution:
1. Ensure Claude returns valid JSON
2. Check agent prompt formatting
3. Add more error recovery to _parse_json_response()
```

## Development Tips

### Adding a New Agent
1. Create `agents/new_agent.py`
2. Inherit from `BaseAgent`
3. Implement `analyze()` method
4. Add to orchestrator workflow
5. Test independently with mock data

### Adding a New MCP Server
1. Create `mcp_servers/new_server.py`
2. Create FastAPI app with endpoints
3. Update orchestrator to query it
4. Add port to `.env` configuration
5. Start server on separate port

### Testing Agents
```python
from agents.applicant_profile_agent import ApplicantProfileAgent

agent = ApplicantProfileAgent()
result = agent.analyze({
    "age": 35,
    "income": 75000,
    "employment_type": "Salaried",
    "credit_score": 750,
    "loan_amount": 250000,
    "tenure_months": 60,
    "existing_liabilities": 0,
    "location": "New York, NY"
})
print(result)
```

## Performance Metrics

### Typical Processing Timeline
- API submission response: <100ms
- Applicant profile analysis: 2-4s
- Financial risk analysis: 2-4s
- Loan decision making: 2-4s
- Compliance verification: 1-2s
- **Total end-to-end**: 7-14 seconds

### Resource Usage
- FastAPI process: ~60-70MB RAM
- Per background task: ~50-100MB RAM
- Claude API calls per application: 4 calls

### Database Size
- Per application record: ~1-2KB
- Per state history: ~500B
- 1000 applications: ~2-3MB

## Security Considerations

### API Key Management
- Store ANTHROPIC_API_KEY in environment variables
- Never commit .env to version control
- Rotate keys regularly
- Use different keys for different environments

### Data Privacy
- JSON files stored locally (upgrade to encrypted database)
- No data sent to third parties except Anthropic
- CORS configured for localhost only (change for production)
- Consider adding authentication layer

### Input Validation
- Pydantic validates all API inputs
- Age: 18-65
- Income: positive
- Credit score: 300-900
- Loan amount: positive
- Tenure: 1-360 months

## Contributing

To extend the system:
1. Create a feature branch
2. Follow the existing architecture patterns
3. Add tests for new agents
4. Update documentation
5. Submit pull request

---

**Last Updated**: 2026-07-03
**Architecture Version**: 2.0 (Microservices)
**Compatibility**: Backwards compatible with monolithic data (applications.json)
