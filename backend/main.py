"""FastAPI-based Loan Approval System Microservice."""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from datetime import datetime
from backend.config import config
from backend.models import (
    LoanApplicationRequest,
    ApplicationStatusResponse,
    ApplicationListResponse,
    LoanDecisionResponse,
    ProcessingStatus,
    ApprovalStatus,
)
from backend.database import db
from orchestration.orchestrator import LoanOrchestrator


# Global orchestrator instance
orchestrator: LoanOrchestrator = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management."""
    global orchestrator
    # Startup
    config.validate()
    orchestrator = LoanOrchestrator()
    print(f"✅ Application started. Orchestrator initialized.")
    yield
    # Shutdown
    print("📋 Application shutdown.")


# Initialize FastAPI application
app = FastAPI(
    title=config.API_TITLE,
    version=config.API_VERSION,
    lifespan=lifespan,
)

# Add CORS middleware for Streamlit communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": config.API_VERSION
    }


@app.post("/api/submit-application", tags=["Applications"], response_model=ApplicationStatusResponse)
async def submit_application(
    request: LoanApplicationRequest,
    background_tasks: BackgroundTasks
):
    """
    Submit a new loan application for processing.

    The application is queued for analysis through the multi-agent orchestration engine.
    Returns immediately with an application ID for status tracking.
    """
    try:
        # Generate application ID
        app_id = f"APP-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        # Save initial application
        app_data = request.model_dump()
        app_data['application_id'] = app_id
        app_data['submission_time'] = datetime.now().isoformat()
        db.save_application(app_id, app_data)

        # Initialize state
        db.update_state(app_id, ProcessingStatus.SUBMITTED)

        # Queue for processing
        background_tasks.add_task(process_application, app_id, app_data)

        # Return initial status
        return ApplicationStatusResponse(
            application_id=app_id,
            processing_status=ProcessingStatus.SUBMITTED,
            submission_time=app_data['submission_time'],
            last_updated=app_data['submission_time'],
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


async def process_application(app_id: str, app_data: dict):
    """
    Background task to process loan application through orchestrator.
    """
    try:
        # Process through orchestrator
        decision = await orchestrator.process_application(app_id, app_data)

        # Save decision
        db.save_decision(app_id, decision)

        # Update state to completed
        db.update_state(app_id, ProcessingStatus.DECISION_MADE, decision)

    except Exception as e:
        # Update state to failed with error
        error_state = {
            'error': str(e),
            'failed_at': datetime.now().isoformat()
        }
        db.update_state(app_id, ProcessingStatus.FAILED, error_state)
        print(f"❌ Error processing application {app_id}: {str(e)}")


@app.get("/api/application/{app_id}", tags=["Applications"], response_model=ApplicationStatusResponse)
async def get_application_status(app_id: str):
    """
    Get the status and decision for a loan application.

    Returns the current processing status and decision if available.
    """
    try:
        # Get application data
        app_data = db.get_application(app_id)
        if not app_data:
            raise HTTPException(status_code=404, detail="Application not found")

        # Get state
        state = db.get_state(app_id)
        if not state:
            raise HTTPException(status_code=404, detail="Application state not found")

        # Get decision if available
        decision_data = db.get_decision(app_id)
        decision = None
        if decision_data:
            try:
                decision = LoanDecisionResponse(
                    application_id=app_id,
                    status=decision_data.get('status', 'UNDER_REVIEW'),
                    interest_rate=decision_data.get('interest_rate'),
                    recommendation=decision_data.get('recommendation', ''),
                    risk_factors=decision_data.get('risk_factors', []),
                    confidence=decision_data.get('confidence', 0),
                    monthly_emi=decision_data.get('monthly_emi'),
                    conditions=decision_data.get('conditions', [])
                )
            except Exception as e:
                print(f"⚠️ Error converting decision: {e}")

        # Convert datetime to string
        submission_time = state.get('submission_time', app_data.get('submission_time'))
        if hasattr(submission_time, 'isoformat'):
            submission_time = submission_time.isoformat()

        last_updated = state.get('last_updated', state.get('submission_time'))
        if hasattr(last_updated, 'isoformat'):
            last_updated = last_updated.isoformat()

        return ApplicationStatusResponse(
            application_id=app_id,
            processing_status=ProcessingStatus(state.get('processing_status', ProcessingStatus.SUBMITTED.value)),
            submission_time=submission_time,
            last_updated=last_updated,
            decision=decision,
            error_message=state.get('error_message'),
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in get_application_status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/applications", tags=["Applications"], response_model=ApplicationListResponse)
async def list_applications():
    """
    Get list of all loan applications.

    Returns all applications with their current status and decisions.
    """
    try:
        all_apps = db.get_all_applications()
        applications = []

        for app_id, app_data in all_apps.items():
            state = db.get_state(app_id)
            if not state:
                state = {
                    'processing_status': ProcessingStatus.SUBMITTED.value,
                    'submission_time': app_data.get('submission_time'),
                }

            decision_data = db.get_decision(app_id)

            # Convert decision to proper format
            decision = None
            if decision_data:
                try:
                    decision = LoanDecisionResponse(
                        application_id=app_id,
                        status=decision_data.get('status', 'UNDER_REVIEW'),
                        interest_rate=decision_data.get('interest_rate'),
                        recommendation=decision_data.get('recommendation', ''),
                        risk_factors=decision_data.get('risk_factors', []),
                        confidence=decision_data.get('confidence', 0),
                        monthly_emi=decision_data.get('monthly_emi'),
                        conditions=decision_data.get('conditions', [])
                    )
                except Exception as e:
                    print(f"⚠️ Error converting decision: {e}")
                    decision = None

            # Convert datetime objects to strings
            submission_time = state.get('submission_time', app_data.get('submission_time'))
            if hasattr(submission_time, 'isoformat'):
                submission_time = submission_time.isoformat()

            last_updated = state.get('last_updated', state.get('submission_time'))
            if hasattr(last_updated, 'isoformat'):
                last_updated = last_updated.isoformat()

            applications.append(ApplicationStatusResponse(
                application_id=app_id,
                processing_status=ProcessingStatus(state.get('processing_status', ProcessingStatus.SUBMITTED.value)),
                submission_time=submission_time,
                last_updated=last_updated,
                decision=decision,
            ))

        return ApplicationListResponse(
            total=len(applications),
            applications=applications
        )

    except Exception as e:
        print(f"❌ Error in list_applications: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=config.SERVICE_HOST,
        port=config.SERVICE_PORT,
        reload=config.DEBUG
    )
