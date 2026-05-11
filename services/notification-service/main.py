from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import httpx
import json
import os
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="GhostTrace Notification Service", version="1.0.0")

class NotificationRequest(BaseModel):
    incident_id: str
    summary: str
    severity: str
    affected_services: List[str]
    root_cause: str
    recommended_actions: List[str]
    report_urls: Optional[Dict[str, str]] = None
    channels: List[str]  # ["slack", "email"]
    recipients: Optional[List[str]] = None  # email addresses for email notifications

class SlackMessage:
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
        self.client = httpx.AsyncClient()

    async def send_notification(self, incident_id: str, summary: str, severity: str,
                              affected_services: List[str], root_cause: str,
                              recommended_actions: List[str], report_urls: Optional[Dict[str, str]] = None):
        severity_emoji = {
            "critical": "🚨",
            "high": "🔴",
            "medium": "🟡",
            "low": "🟢"
        }.get(severity.lower(), "⚠️")

        message = {
            "blocks": [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": f"{severity_emoji} Incident Alert: {incident_id}"
                    }
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Summary:* {summary}"
                    }
                },
                {
                    "type": "section",
                    "fields": [
                        {
                            "type": "mrkdwn",
                            "text": f"*Severity:* {severity.upper()}"
                        },
                        {
                            "type": "mrkdwn",
                            "text": f"*Affected Services:* {', '.join(affected_services)}"
                        }
                    ]
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Root Cause:* {root_cause}"
                    }
                }
            ]
        }

        # Add recommended actions
        if recommended_actions:
            actions_text = "\n".join(f"• {action}" for action in recommended_actions)
            message["blocks"].append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Recommended Actions:*\n{actions_text}"
                }
            })

        # Add report links
        if report_urls:
            links = []
            if "markdown" in report_urls:
                links.append(f"<{report_urls['markdown']}|📄 Markdown Report>")
            if "json" in report_urls:
                links.append(f"<{report_urls['json']}|📊 JSON Report>")

            if links:
                message["blocks"].append({
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Reports:* {' | '.join(links)}"
                    }
                })

        # Add timestamp
        message["blocks"].append({
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": f"🕐 Alert generated at {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}"
                }
            ]
        })

        try:
            response = await self.client.post(
                self.webhook_url,
                json=message,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            logger.info(f"Slack notification sent for incident {incident_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to send Slack notification: {e}")
            return False
        finally:
            await self.client.aclose()

class EmailService:
    def __init__(self, smtp_server: str, smtp_port: int, username: str, password: str):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password

    async def send_notification(self, incident_id: str, summary: str, severity: str,
                              affected_services: List[str], root_cause: str,
                              recommended_actions: List[str], recipients: List[str],
                              report_urls: Optional[Dict[str, str]] = None):
        # For this demo, we'll just log the email that would be sent
        # In production, you'd integrate with an email service like SendGrid, SES, etc.

        email_body = f"""
Subject: Incident Alert: {incident_id} - {severity.upper()} Severity

INCIDENT ALERT
==============

Incident ID: {incident_id}
Severity: {severity.upper()}
Timestamp: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}

Summary:
{summary}

Affected Services:
{', '.join(affected_services)}

Root Cause:
{root_cause}

Recommended Actions:
{chr(10).join(f"{i+1}. {action}" for i, action in enumerate(recommended_actions))}

"""

        if report_urls:
            email_body += "\nReports:\n"
            if "markdown" in report_urls:
                email_body += f"Markdown: {report_urls['markdown']}\n"
            if "json" in report_urls:
                email_body += f"JSON: {report_urls['json']}\n"

        email_body += "\n\nThis is an automated notification from GhostTrace."

        logger.info(f"Email notification would be sent to {recipients} for incident {incident_id}")
        logger.info(f"Email body: {email_body}")

        # Simulate successful sending
        return True

# Global services (in production, use dependency injection)
slack_service = None
email_service = None

@app.on_event("startup")
async def startup_event():
    global slack_service, email_service

    # Initialize Slack service if webhook URL is provided
    slack_webhook = os.getenv("SLACK_WEBHOOK_URL")
    if slack_webhook:
        slack_service = SlackMessage(slack_webhook)

    # Initialize Email service (mock for demo)
    email_service = EmailService(
        smtp_server="smtp.example.com",
        smtp_port=587,
        username="notifications@ghosttrace.com",
        password="mock_password"
    )

@app.post("/api/notifications/send")
async def send_notification(request: NotificationRequest):
    results = {}

    # Send Slack notification
    if "slack" in request.channels and slack_service:
        slack_success = await slack_service.send_notification(
            request.incident_id,
            request.summary,
            request.severity,
            request.affected_services,
            request.root_cause,
            request.recommended_actions,
            request.report_urls
        )
        results["slack"] = "sent" if slack_success else "failed"
    elif "slack" in request.channels:
        results["slack"] = "not_configured"

    # Send Email notification
    if "email" in request.channels and email_service and request.recipients:
        email_success = await email_service.send_notification(
            request.incident_id,
            request.summary,
            request.severity,
            request.affected_services,
            request.root_cause,
            request.recommended_actions,
            request.recipients,
            request.report_urls
        )
        results["email"] = "sent" if email_success else "failed"
    elif "email" in request.channels:
        results["email"] = "missing_recipients" if not request.recipients else "not_configured"

    return {
        "incident_id": request.incident_id,
        "notification_results": results,
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/notifications/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "notification-service",
        "slack_configured": slack_service is not None,
        "email_configured": email_service is not None
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)