# 🏗️ System Architecture

## Overview

The AI-Powered Loan Approval System is built on a modular architecture using Claude AI for intelligent decision-making and Streamlit for a user-friendly interface.

## System Components

```
┌─────────────────────────────────────────────────────────┐
│                  Streamlit Web UI                        │
│  (app.py - Main Interface & User Interaction)           │
└────────────────────┬────────────────────────────────────┘
                     │
         ┌───────────┴────────────┬──────────────┐
         │                        │              │
    ┌────▼───────┐    ┌──────────▼───┐   ┌─────▼──────┐
    │ Input Tab  │    │ Tracker Tab  │   │Analytics   │
    │(New Apps)  │    │(Status View) │   │(Reports)   │
    └────┬───────┘    └──────────┬───┘   └─────┬──────┘
         │                       │              │
         └───────────────┬───────┴──────────────┘
                         │
         ┌───────────────▼────────────────────┐
         │   AI Agent Engine                  │
         │ (loan_approval_agent.py)           │
         │ • LoanApplication (Data Model)     │
         │ • Prompt Builder                   │
         │ • Decision Generator               │
         │ • Response Parser                  │
         └───────────────┬────────────────────┘
                         │
                    ┌────▼───────┐
                    │  Claude AI  │
                    │ (Anthropic) │
                    │  Opus 4.8   │
                    └────┬───────┘
                         │
         ┌───────────────┴───────────────────┐
         │   Utility Modules                 │
         │                                   │
         │ • batch_processor.py              │
         │ • test_system.py                  │
         │ • Environment Config              │
         └───────────────────────────────────┘
```

## Module Descriptions

### 1. **app.py** - Streamlit Web Application

**Purpose**: Main user interface for the system

**Key Responsibilities**:
- User input collection and validation
- Application form handling
- Result display and formatting
- Session state management
- Data persistence (JSON storage)
- Analytics dashboard

**Key Features**:
- Multi-tab interface (New Application, Status Tracker, Analytics)
- Form validation with error handling
- Real-time analysis results
- Application history tracking
- Responsive design with custom CSS

**Key Functions**:
- `initialize_session()`: Set up Streamlit session variables
- `validate_application_data()`: Validate user inputs
- `save_application()`: Store application data
- `save_applications_to_file()`: Persist to JSON
- `main()`: Main application flow

### 2. **loan_approval_agent.py** - AI Analysis Engine

**Purpose**: Core logic for loan application analysis

**Key Responsibilities**:
- Application data modeling
- Prompt engineering for Claude
- API communication with Anthropic
- Response parsing and decision formatting
- Risk assessment logic

**Data Models**:

```python
LoanApplication:
  - application_id
  - age, income, employment_type
  - credit_score
  - loan_amount, tenure_months
  - existing_liabilities
  - location
  - timestamp

LoanDecision:
  - application_id
  - status (APPROVED/REJECTED/UNDER_REVIEW)
  - interest_rate
  - recommendation
  - risk_factors
  - confidence_score
```

**Analysis Criteria**:
- Debt-to-Income Ratio (DTI)
- Credit Score Assessment
- Loan-to-Income Ratio
- Employment Stability
- Geographic Factors

**Key Functions**:
- `analyze_loan_application()`: Main analysis function
- `create_loan_analysis_prompt()`: Generate analysis prompt
- `format_decision_for_display()`: Format output

### 3. **batch_processor.py** - Bulk Processing

**Purpose**: Process multiple applications at once

**Supported Formats**:
- CSV files
- JSON files

**Key Functions**:
- `load_applications_from_csv()`: Load from CSV
- `load_applications_from_json()`: Load from JSON
- `process_batch()`: Process all applications
- `create_sample_csv()`: Generate sample data

**Command Line Usage**:
```bash
python batch_processor.py applications.csv api_key output.json
python batch_processor.py --create-sample
```

### 4. **test_system.py** - System Testing

**Purpose**: Validate system functionality

**Test Cases**:
1. Approved Application (Good Profile)
2. Risky Application (Moderate Risk)
3. Rejected Application (High Risk)
4. High Income Application (Excellent Profile)
5. Young Applicant (Good Score)

**Usage**:
```bash
python test_system.py
```

## Data Flow

### 1. Application Submission Flow
```
User Input (Streamlit Form)
    ↓
Input Validation
    ↓
Create LoanApplication Object
    ↓
Send to Claude AI Analysis Engine
    ↓
Parse Claude Response
    ↓
Create LoanDecision Object
    ↓
Display Result + Save to Storage
    ↓
Update Session State
```

### 2. Status Tracking Flow
```
User Requests Status
    ↓
Load from applications.json
    ↓
Display in Status Tracker Tab
    ↓
Allow Search/Filter
    ↓
Show Full Details on Click
```

### 3. Analytics Flow
```
Gather All Applications
    ↓
Calculate Metrics:
  • Total Count
  • Approval Rate
  • Rejection Rate
  • Average Scores
    ↓
Display Dashboard
    ↓
Render Charts & Stats
```

## Claude AI Interaction

### Prompt Structure
The system sends a structured prompt to Claude containing:
1. Applicant Information (age, income, employment)
2. Credit Assessment (credit score)
3. Loan Details (amount, tenure)
4. Financial Health (liabilities, DTI)
5. Analysis Requirements
6. Expected JSON Output Format

### Response Format
Claude returns structured JSON with:
```json
{
    "approval_status": "APPROVED|REJECTED|UNDER_REVIEW",
    "interest_rate": 7.5,
    "recommendation": "...",
    "risk_factors": ["..."],
    "confidence_score": 0.92,
    "monthly_emi": 4500,
    "conditions": ["..."]
}
```

## Storage Architecture

### JSON Structure (applications.json)
```json
{
  "APP-20240702120000": {
    "age": 35,
    "income": 75000,
    "employment_type": "Salaried",
    "credit_score": 750,
    "loan_amount": 250000,
    "tenure_months": 60,
    "existing_liabilities": 0,
    "location": "New York, NY",
    "timestamp": "2024-07-02T12:00:00",
    "decision": {
      "status": "APPROVED",
      "interest_rate": "6.5%",
      "recommendation": "...",
      "risk_factors": [],
      "confidence": "92%"
    }
  }
}
```

## Security Considerations

### API Key Management
- Stored in environment variables (.env file)
- Not logged or displayed in UI
- Masked in sidebar preview
- Never committed to version control

### Data Protection
- Session-level storage in Streamlit
- JSON file storage on disk
- In production: Use encrypted database
- Implement data retention policies

### Input Validation
- Age range: 18-65
- Credit score: 300-900
- Income/Amount: Positive values
- Tenure: 1-360 months
- All inputs sanitized before use

## Performance Characteristics

### Analysis Time
- **Average**: 2-5 seconds per application
- **Range**: 1-10 seconds depending on API latency
- **Bottleneck**: Claude API response time

### Storage Requirements
- **Per Application**: ~1KB JSON
- **100 Applications**: ~100KB
- **1000 Applications**: ~1MB

### Concurrent Usage
- **Current Architecture**: Single-user (Streamlit default)
- **For Multi-user**: Requires WebSocket deployment
- **Scalability**: Use Docker + cloud deployment

## Design Patterns

### 1. **Agentic Pattern**
The system uses Claude as an autonomous agent that:
- Analyzes complex information
- Makes reasoned decisions
- Explains its reasoning
- Handles edge cases intelligently

### 2. **Prompt Engineering**
- Structured analysis requirements
- Explicit output format specification
- Context-rich descriptions
- Decision criteria clearly stated

### 3. **MVC Pattern**
- **Model**: LoanApplication, LoanDecision
- **View**: Streamlit UI components
- **Controller**: Streamlit form handlers

### 4. **Factory Pattern**
- `create_loan_analysis_prompt()` generates analysis
- Factory functions for application creation

## Extensibility Points

### 1. **Analysis Criteria**
Edit `create_loan_analysis_prompt()` to modify:
- DTI thresholds
- Credit score tiers
- Income requirements
- Custom business rules

### 2. **Storage Backend**
Replace JSON with:
- PostgreSQL database
- MongoDB
- AWS DynamoDB
- Any SQL/NoSQL database

### 3. **Notification System**
Add integration with:
- Email alerts
- SMS notifications
- Webhook callbacks
- Dashboard updates

### 4. **Authentication**
Implement:
- User accounts
- Role-based access
- Multi-tenant support
- Audit logging

### 5. **AI Model Selection**
Swap Claude model:
```python
model="claude-sonnet-5"  # Faster
model="claude-haiku-4-5" # Lightweight
```

## Deployment Architecture

### Local Development
```
Developer Machine
├── Virtual Environment
├── Streamlit App
├── Local API Connection
└── Local JSON Storage
```

### Production (Basic)
```
Cloud Server (AWS/GCP/Azure)
├── Streamlit Cloud
├── Docker Container
├── Environment Variables
├── PostgreSQL/RDS
└── Backup Storage
```

### Production (Enterprise)
```
Load Balancer
├── Multiple App Instances
├── Database Cluster
├── Cache Layer (Redis)
├── Message Queue (for batch jobs)
├── Monitoring & Logging
├── Backup & DR
└── API Gateway
```

## Error Handling

### At Each Layer

**Input Validation**:
- Check data types
- Verify ranges
- Sanitize inputs
- Return clear errors

**API Communication**:
- Retry failed requests
- Handle timeouts
- Log API errors
- Fall back to UNDER_REVIEW

**Data Processing**:
- JSON parsing with fallback
- Exception handling per function
- Graceful degradation

**UI Presentation**:
- User-friendly error messages
- Suggestions for resolution
- Logging for debugging

## Testing Strategy

### Unit Tests
- Input validation tests
- Data model tests
- Formatting tests

### Integration Tests
- API communication tests
- End-to-end workflows
- Batch processing

### Manual Tests
- Sample applications (provided)
- Edge cases
- UI/UX verification

## Future Enhancements

### Phase 1
- [ ] Database integration
- [ ] User authentication
- [ ] Advanced filtering/search

### Phase 2
- [ ] Multi-language support
- [ ] Document upload verification
- [ ] Integration with credit bureaus

### Phase 3
- [ ] Machine learning model ensemble
- [ ] Custom workflow builder
- [ ] Advanced analytics/reporting

### Phase 4
- [ ] Real-time dashboard
- [ ] Mobile app
- [ ] API endpoints for partners

---

## Conclusion

This architecture provides a scalable, maintainable foundation for an AI-powered loan approval system. The modular design allows for easy customization and integration with additional systems while keeping the core logic clean and focused.

For specific implementation questions, refer to the inline code documentation and the README.md file.
