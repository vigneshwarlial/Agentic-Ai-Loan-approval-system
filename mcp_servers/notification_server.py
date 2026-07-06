"""MCP Notification Server - handles notifications and compliance logging."""
from fastapi import FastAPI
from datetime import datetime
import uvicorn

app = FastAPI(title="MCP Notification Server", version="1.0.0")


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/notification-templates")
async def get_notification_templates():
    """Get available notification templates."""
    return {
        "templates": {
            "APPROVED_NOTIFY": {
                "subject": "Loan Application Approved",
                "type": "email",
                "includes": [
                    "Approval confirmation",
                    "Interest rate",
                    "Loan amount",
                    "Tenure",
                    "Monthly EMI",
                    "Next steps"
                ]
            },
            "REJECTED_NOTIFY": {
                "subject": "Loan Application Decision",
                "type": "email",
                "includes": [
                    "Rejection notification",
                    "Reason for rejection",
                    "Suggestions for improvement",
                    "Reapplication guidelines"
                ]
            },
            "REVIEW_NOTIFY": {
                "subject": "Loan Application Under Review",
                "type": "email",
                "includes": [
                    "Review status",
                    "Expected timeline",
                    "Required documents",
                    "Contact information"
                ]
            }
        }
    }


@app.post("/notify")
async def send_notification(notification_data: dict):
    """Send notification for application decision.

    In a real system, this would trigger email, SMS, or push notifications.
    For now, it logs the notification.
    """
    app_id = notification_data.get("application_id", "UNKNOWN")
    action = notification_data.get("notification_action", "UNKNOWN")

    notification_log = {
        "notification_id": f"NOTIF-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "application_id": app_id,
        "action": action,
        "timestamp": datetime.now().isoformat(),
        "status": "sent",
        "channel": "email",
        "message": f"Notification sent for {action}"
    }

    print(f"📧 Notification: {action} for {app_id}")

    return notification_log


@app.post("/log-action")
async def log_action(action_data: dict):
    """Log compliance action and audit trail.

    Maintains compliance and regulatory audit logs.
    """
    audit_entry = {
        "audit_id": f"AUDIT-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "application_id": action_data.get("application_id", "UNKNOWN"),
        "action": action_data.get("action", "UNKNOWN"),
        "timestamp": datetime.now().isoformat(),
        "actor": "system",
        "details": action_data.get("details", {}),
        "compliance_status": "logged"
    }

    print(f"📋 Audit Log: {action_data.get('action')} for {action_data.get('application_id')}")

    return audit_entry


@app.get("/audit-trail/{app_id}")
async def get_audit_trail(app_id: str):
    """Get audit trail for an application."""
    return {
        "application_id": app_id,
        "audit_entries": [
            {
                "action": "APPLICATION_SUBMITTED",
                "timestamp": datetime.now().isoformat(),
                "details": "Loan application submitted"
            },
            {
                "action": "COMPLIANCE_CHECK",
                "timestamp": datetime.now().isoformat(),
                "details": "Compliance verification passed"
            }
        ]
    }


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8004)
