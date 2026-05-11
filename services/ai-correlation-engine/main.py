import json
import logging
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

import httpx
import openai
import structlog
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Configure structured logging
logging.basicConfig(level=logging.INFO)
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Configure OpenAI
openai.api_key = os.getenv("OPENAI_API_KEY")

# Models
class IncidentSignals(BaseModel):
    incidentId: str
    signals: Dict[str, Any]

class AnalysisRequest(BaseModel):
    incidentId: str
    signals: Dict[str, Any]
    similarIncidents: Optional[List[Dict[str, Any]]] = None

class AnalysisResponse(BaseModel):
    incidentId: str
    summary: str
    rootCause: str
    firstFailingService: str
    affectedServices: List[str]
    severity: str
    confidence: float
    timeline: List[Dict[str, Any]]
    evidence: List[str]
    recommendedActions: List[str]
    rollbackPlan: str
    preventionSteps: List[str]

class HealthResponse(BaseModel):
    status: str
    service: str
    ai_available: bool

# Global app
app = FastAPI(
    title="AI Correlation Engine",
    description="AI-powered incident analysis for GhostTrace",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = datetime.now()
    response = await call_next(request)
    process_time = (datetime.now() - start_time).total_seconds()

    logger.info(
        "request_completed",
        method=request.method,
        url=str(request.url),
        status_code=response.status_code,
        duration=process_time,
        service="ai-correlation-engine"
    )
    return response

@app.get("/health", response_model=HealthResponse)
async def health_check():
    ai_available = bool(openai.api_key)
    return HealthResponse(
        status="healthy",
        service="ai-correlation-engine",
        ai_available=ai_available
    )

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_incident(request: AnalysisRequest):
    """Analyze incident signals using AI"""
    logger.info(
        "analysis_started",
        incident_id=request.incidentId,
        service="ai-correlation-engine"
    )

    try:
        # Extract signals
        signals = request.signals
        logs = signals.get("logs", [])
        metrics = signals.get("metrics", {})
        traces = signals.get("traces", [])
        deployments = signals.get("deployments", [])
        ecs_health = signals.get("ecsHealth", {})

        # Build analysis prompt
        prompt = build_analysis_prompt(logs, metrics, traces, deployments, ecs_health, request.similarIncidents)

        # Call OpenAI
        analysis_result = await call_openai_analysis(prompt)

        # Parse and structure the response
        structured_analysis = parse_ai_response(analysis_result, request.incidentId)

        logger.info(
            "analysis_completed",
            incident_id=request.incidentId,
            confidence=structured_analysis.confidence,
            root_cause=structured_analysis.rootCause[:50] + "...",
            service="ai-correlation-engine"
        )

        return structured_analysis

    except Exception as e:
        logger.error(
            "analysis_failed",
            incident_id=request.incidentId,
            error=str(e),
            service="ai-correlation-engine"
        )
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

def build_analysis_prompt(logs: List[Dict], metrics: Dict, traces: List[Dict],
                         deployments: List[Dict], ecs_health: Dict,
                         similar_incidents: Optional[List[Dict]] = None) -> str:
    """Build the analysis prompt for the AI"""

    prompt = f"""You are an expert Site Reliability Engineer and cloud incident investigator.

Your task is to analyze production incident data from AWS logs, metrics, traces, deployment history, and service health signals.

Return a structured JSON response only.

You must identify:
1. probable root cause
2. affected services
3. first failing component
4. timeline of failure
5. supporting evidence
6. severity (LOW, MEDIUM, HIGH, CRITICAL)
7. confidence score (0.0 to 1.0)
8. recommended fixes
9. rollback plan
10. prevention steps

INCIDENT DATA:

LOGS:
{json.dumps(logs, indent=2)}

METRICS:
{json.dumps(metrics, indent=2)}

TRACES:
{json.dumps(traces, indent=2)}

DEPLOYMENTS:
{json.dumps(deployments, indent=2)}

ECS HEALTH:
{json.dumps(ecs_health, indent=2)}

"""

    if similar_incidents:
        prompt += f"""
SIMILAR PAST INCIDENTS:
{json.dumps(similar_incidents, indent=2)}

"""

    prompt += """
Return JSON using this structure:

{
  "summary": "Brief summary of the incident",
  "rootCause": "Detailed root cause analysis",
  "firstFailingService": "Name of the first service that failed",
  "affectedServices": ["service1", "service2"],
  "severity": "HIGH",
  "confidence": 0.87,
  "timeline": [
    {"timestamp": "2026-05-10T10:15:00Z", "event": "Payment service timeout started"},
    {"timestamp": "2026-05-10T10:16:00Z", "event": "Checkout service latency increased"}
  ],
  "evidence": [
    "Payment service errors started 2 minutes before checkout latency spike",
    "DynamoDB timeout logs repeated 184 times",
    "Deployment v1.4.2 occurred 6 minutes before incident"
  ],
  "recommendedActions": [
    "Rollback payment-service to v1.4.1",
    "Reduce retry attempts from 5 to 2",
    "Add circuit breaker around DynamoDB calls"
  ],
  "rollbackPlan": "Rollback payment-service deployment v1.4.2 to v1.4.1",
  "preventionSteps": [
    "Add circuit breaker pattern",
    "Implement exponential backoff",
    "Add monitoring for retry storms"
  ]
}

Return JSON only, no additional text."""

    return prompt

async def call_openai_analysis(prompt: str) -> str:
    """Call OpenAI API for analysis"""
    try:
        response = await openai.ChatCompletion.acreate(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an expert SRE analyzing production incidents. Return only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000,
            temperature=0.1  # Low temperature for consistent analysis
        )

        content = response.choices[0].message.content.strip()

        # Remove any markdown formatting if present
        if content.startswith("```json"):
            content = content[7:]
        if content.endswith("```"):
            content = content[:-3]

        return content.strip()

    except Exception as e:
        logger.error("openai_call_failed", error=str(e), service="ai-correlation-engine")
        # Return a fallback analysis if AI fails
        return generate_fallback_analysis()

def generate_fallback_analysis() -> str:
    """Generate a basic fallback analysis when AI is unavailable"""
    return json.dumps({
        "summary": "Incident detected with service degradation",
        "rootCause": "Unable to determine root cause - AI analysis unavailable",
        "firstFailingService": "unknown",
        "affectedServices": ["unknown"],
        "severity": "HIGH",
        "confidence": 0.0,
        "timeline": [{"timestamp": datetime.now().isoformat(), "event": "Incident detected"}],
        "evidence": ["AI analysis service unavailable"],
        "recommendedActions": ["Investigate manually", "Check service health"],
        "rollbackPlan": "Manual investigation required",
        "preventionSteps": ["Ensure AI service availability", "Implement fallback analysis"]
    })

def parse_ai_response(ai_response: str, incident_id: str) -> AnalysisResponse:
    """Parse the AI response and structure it"""
    try:
        # Parse JSON response
        data = json.loads(ai_response)

        # Validate required fields and provide defaults
        analysis = AnalysisResponse(
            incidentId=incident_id,
            summary=data.get("summary", "Incident analysis completed"),
            rootCause=data.get("rootCause", "Root cause analysis unavailable"),
            firstFailingService=data.get("firstFailingService", "unknown"),
            affectedServices=data.get("affectedServices", []),
            severity=data.get("severity", "MEDIUM"),
            confidence=float(data.get("confidence", 0.5)),
            timeline=data.get("timeline", []),
            evidence=data.get("evidence", []),
            recommendedActions=data.get("recommendedActions", []),
            rollbackPlan=data.get("rollbackPlan", "Manual rollback required"),
            preventionSteps=data.get("preventionSteps", [])
        )

        return analysis

    except json.JSONDecodeError as e:
        logger.error(
            "ai_response_parse_failed",
            incident_id=incident_id,
            error=str(e),
            ai_response=ai_response[:500],
            service="ai-correlation-engine"
        )
        # Return fallback analysis
        fallback_data = json.loads(generate_fallback_analysis())
        return AnalysisResponse(
            incidentId=incident_id,
            summary="Analysis parsing failed - using fallback",
            rootCause=fallback_data["rootCause"],
            firstFailingService=fallback_data["firstFailingService"],
            affectedServices=fallback_data["affectedServices"],
            severity=fallback_data["severity"],
            confidence=fallback_data["confidence"],
            timeline=fallback_data["timeline"],
            evidence=fallback_data["evidence"],
            recommendedActions=fallback_data["recommendedActions"],
            rollbackPlan=fallback_data["rollbackPlan"],
            preventionSteps=fallback_data["preventionSteps"]
        )

@app.post("/analyze/mock")
async def analyze_incident_mock(request: AnalysisRequest):
    """Mock analysis endpoint for testing without AI"""
    logger.info(
        "mock_analysis_started",
        incident_id=request.incidentId,
        service="ai-correlation-engine"
    )

    # Simulate processing time
    import asyncio
    await asyncio.sleep(1)

    # Return mock analysis based on signals
    signals = request.signals
    has_payment_errors = any(
        "payment" in str(log.get("message", "")).lower() and "timeout" in str(log.get("message", "")).lower()
        for log in signals.get("logs", [])
    )

    if has_payment_errors:
        analysis = AnalysisResponse(
            incidentId=request.incidentId,
            summary="Payment service timeout causing checkout failures",
            rootCause="Payment service deployment introduced excessive DynamoDB retries causing timeout",
            firstFailingService="payment-service",
            affectedServices=["checkout-service", "payment-service"],
            severity="HIGH",
            confidence=0.87,
            timeline=[
                {"timestamp": "2026-05-10T10:15:00Z", "event": "Payment service timeout started"},
                {"timestamp": "2026-05-10T10:16:00Z", "event": "Checkout service latency increased"},
                {"timestamp": "2026-05-10T10:18:00Z", "event": "DynamoDB throttling detected"}
            ],
            evidence=[
                "Payment service errors started 2 minutes before checkout latency spike",
                "DynamoDB timeout logs repeated 184 times",
                "Deployment v1.4.2 occurred 6 minutes before incident"
            ],
            recommendedActions=[
                "Rollback payment-service to v1.4.1",
                "Reduce retry attempts from 5 to 2",
                "Add circuit breaker around DynamoDB calls"
            ],
            rollbackPlan="Rollback payment-service deployment v1.4.2 to v1.4.1 immediately",
            preventionSteps=[
                "Add circuit breaker pattern for external dependencies",
                "Implement exponential backoff for retries",
                "Add monitoring for retry storm patterns"
            ]
        )
    else:
        analysis = AnalysisResponse(
            incidentId=request.incidentId,
            summary="Service degradation detected",
            rootCause="Unknown - insufficient data for analysis",
            firstFailingService="unknown",
            affectedServices=["unknown"],
            severity="MEDIUM",
            confidence=0.3,
            timeline=[{"timestamp": datetime.now().isoformat(), "event": "Incident detected"}],
            evidence=["Limited signal data available"],
            recommendedActions=["Investigate service health manually"],
            rollbackPlan="No rollback recommended",
            preventionSteps=["Improve monitoring and alerting"]
        )

    logger.info(
        "mock_analysis_completed",
        incident_id=request.incidentId,
        confidence=analysis.confidence,
        service="ai-correlation-engine"
    )

    return analysis

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)