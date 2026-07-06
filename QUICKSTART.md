# 🚀 Quick Start Guide

Get the Loan Approval System running in 5 minutes!

## Step 1: Get Your API Key

1. Visit [console.anthropic.com](https://console.anthropic.com)
2. Sign up or log in
3. Navigate to **API Keys** section
4. Create a new API key
5. Copy your API key (save it safely!)

## Step 2: Set Up the Environment

```bash
# Navigate to project directory
cd "/home/ubuntu/Desktop/Loan Approval System"

# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate  # Windows
```

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 4: Configure API Key

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and paste your API key
nano .env  # or use your preferred editor
```

Your `.env` file should look like:
```
ANTHROPIC_API_KEY=your_key_here
```

## Step 5: Run the App

```bash
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`

---

## Using the System

### Test Application (Try This First!)

**Applicant Profile:**
- Age: 35
- Income: $75,000
- Employment: Salaried
- Location: New York, NY
- Credit Score: 750

**Loan Details:**
- Amount: $250,000
- Tenure: 60 months
- Existing Liabilities: $0

**Expected Result:** ✅ APPROVED with favorable interest rate

---

### Another Test Case (High Risk)

**Applicant Profile:**
- Age: 55
- Income: $45,000
- Employment: Freelancer
- Location: Rural Area
- Credit Score: 580

**Loan Details:**
- Amount: $300,000
- Tenure: 120 months
- Existing Liabilities: $150,000

**Expected Result:** ❌ REJECTED or ⏳ UNDER REVIEW (high DTI ratio)

---

## Tabs Overview

### 📋 New Application Tab
- Submit loan applications
- Get instant AI-powered decisions
- See interest rates and risk factors
- View detailed analysis reports

### 📊 Status Tracker Tab
- Search applications by ID
- View all submitted applications
- Check current status (Approved/Rejected/Under Review)
- See full application details

### 📈 Analytics Tab
- View approval statistics
- See approval rate percentage
- Check average applicant metrics
- Monitor total applications processed

---

## Common Questions

**Q: How long does analysis take?**
A: Usually 2-5 seconds depending on API response time

**Q: Where are my applications stored?**
A: In `applications.json` in the project folder

**Q: Can I modify the approval criteria?**
A: Yes! Edit the prompt in `loan_approval_agent.py`

**Q: What if I hit API rate limits?**
A: Wait a few seconds and try again. Anthropic provides generous rate limits.

**Q: How do I stop the app?**
A: Press `Ctrl+C` in your terminal

---

## Troubleshooting

**Issue: "ModuleNotFoundError: No module named 'anthropic'"**
```bash
# Make sure virtual environment is activated
pip install -r requirements.txt
```

**Issue: "API key not valid"**
- Verify your key is correct in `.env`
- Make sure there are no extra spaces
- Get a new key from console.anthropic.com

**Issue: Port 8501 already in use**
```bash
streamlit run app.py --server.port 8502
```

**Issue: "Connection error"**
- Check your internet connection
- Verify Anthropic API is accessible
- Try again in a few moments

---

## Next Steps

1. ✅ Test with sample data
2. ✅ Customize approval criteria in `loan_approval_agent.py`
3. ✅ Add your own test cases
4. ✅ Integrate with your systems
5. ✅ Deploy to production (with proper security)

---

## Need Help?

- Check [README.md](README.md) for full documentation
- Visit [claude.ai](https://claude.ai) for Claude AI info
- Check [docs.streamlit.io](https://docs.streamlit.io) for Streamlit help
- Review code comments in `app.py` and `loan_approval_agent.py`

Enjoy using the AI Loan Approval System! 🎉
