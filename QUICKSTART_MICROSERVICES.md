# Quick Start - Microservices Architecture

## 🚀 5-Minute Setup

### Prerequisites
- Python 3.8+
- Anthropic API key

### Step 1: Install Dependencies
```bash
cd "Loan Approval System"
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Configure API Key
Create or update `.env` file:
```bash
ANTHROPIC_API_KEY=your_key_here
```

### Step 3: Start Services (in separate terminals)

**Terminal 1 - FastAPI Backend**:
```bash
cd "Loan Approval System"
source venv/bin/activate
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
✅ API ready at `http://localhost:8000`

**Terminal 2 - Streamlit UI**:
```bash
cd "Loan Approval System"
source venv/bin/activate
streamlit run app.py
```
✅ UI ready at `http://localhost:8501`

### Step 4: Test the System

**Via Streamlit UI**:
1. Open http://localhost:8501
2. Fill in the loan application form
3. Click "🚀 Analyze Application"
4. Wait for the multi-agent analysis (7-14 seconds)
5. View decision and risk factors

**Via API (curl)**:
```bash
# Submit application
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

# Get application status (replace APP-ID with returned application_id)
curl http://localhost:8000/api/application/APP-20260703015217

# List all applications
curl http://localhost:8000/api/applications
```

## 📊 What's Different?

### Monolithic (Original)
```
Streamlit → Claude API → Decision
```

### Microservices (New)
```
Streamlit → FastAPI → Orchestrator
              ↓
         ┌────┴────┬──────────┬─────────────┐
         ↓         ↓          ↓             ↓
    Profile    Financial   Decision   Compliance
    Agent      Agent       Agent      Agent
         ↓         ↓          ↓             ↓
    Claude    Claude      Claude        Claude
         ↓         ↓          ↓             ↓
         └────┬────┴──────────┴─────────────┘
              ↓
         Final Decision
```

## 🎯 Key Features

### 1. Multi-Agent Analysis
- **Applicant Profile Agent**: Analyzes demographics and employment
- **Financial Risk Agent**: Evaluates income and debt ratios
- **Loan Decision Agent**: Makes final approval decision
- **Compliance Agent**: Ensures regulatory requirements

### 2. Real-Time Status Tracking
- Submit application and get ID immediately
- Streamlit polls for status every 1 second
- Watch as each agent completes its analysis
- See final decision as soon as ready

### 3. Production-Ready API
- RESTful endpoints for third-party integration
- Pydantic validation for type safety
- Background task processing
- Full state tracking

### 4. State Management
- Applications saved to database
- Processing status tracked at each step
- Complete audit trail
- Can resume failed workflows

## 📁 Project Structure

```
Loan Approval System/
├── app.py                          # Modified Streamlit UI
├── backend/
│   ├── main.py                     # FastAPI backend
│   ├── models.py                   # Pydantic schemas
│   ├── config.py                   # Configuration
│   ├── database.py                 # Data persistence
│   └── routes/                     # API routes
├── orchestration/
│   └── orchestrator.py             # Multi-agent workflow
├── agents/
│   ├── base_agent.py               # Agent base class
│   ├── applicant_profile_agent.py
│   ├── financial_risk_agent.py
│   ├── loan_decision_agent.py
│   └── compliance_action_agent.py
├── mcp_servers/                    # Data API servers
│   ├── applicant_db_server.py
│   ├── risk_rules_server.py
│   ├── decision_synthesis_server.py
│   └── notification_server.py
└── tests/                          # Test files
```

## 🔧 Common Tasks

### Test API Health
```bash
curl http://localhost:8000/health
```

### View Processing Status in Real-Time
```bash
watch -n 1 'curl -s http://localhost:8000/api/application/APP-20260703015217 | jq .processing_status'
```

### Clear All Applications
```bash
rm applications.json application_states.json
# Files will be recreated on next submission
```

### View Application Data
```bash
cat applications.json | jq
cat application_states.json | jq
```

### Run Application Locally (No API)
```bash
# Use the original monolithic version
python Python_program.py
```

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| **API connection refused** | Make sure FastAPI is running: `ps aux \| grep uvicorn` |
| **Model access denied** | Check ANTHROPIC_API_KEY and available models in account |
| **Streamlit crashes** | Check that FastAPI is running first |
| **Long processing time** | Claude API latency is normal (2-4s per agent) |
| **JSON parse errors** | Restart FastAPI backend |

## 📚 Next Steps

### Learn the Architecture
- Read `MICROSERVICES.md` for detailed documentation
- Review agent code in `agents/` directory
- Study the orchestrator workflow in `orchestration/orchestrator.py`

### Extend the System
1. **Add a new agent**: Create file in `agents/`, inherit from `BaseAgent`
2. **Modify decision logic**: Edit agent prompts in respective files
3. **Add MCP server**: Create file in `mcp_servers/`, agents can query it
4. **Customize UI**: Modify `app.py` tabs and forms

### Deploy to Production
1. Set up PostgreSQL database
2. Configure environment variables
3. Use Docker for containerization
4. Set up Kubernetes for orchestration
5. Add monitoring and logging

## 💡 Pro Tips

**Monitor all logs**:
```bash
tail -f /tmp/api.log /tmp/streamlit.log
```

**Test agents independently**:
```python
from agents.applicant_profile_agent import ApplicantProfileAgent
agent = ApplicantProfileAgent()
result = agent.analyze({"age": 35, "income": 75000, ...})
print(result)
```

**Benchmark performance**:
```bash
time curl -X POST http://localhost:8000/api/submit-application -H "Content-Type: application/json" -d '{...}'
```

## 📞 Support

For issues or questions:
1. Check `MICROSERVICES.md` for detailed docs
2. Review logs in `/tmp/api.log` and `/tmp/streamlit.log`
3. Check agent prompts for customization
4. Verify API key permissions

---

**Ready to go!** 🎉

Open http://localhost:8501 and start analyzing loan applications!
