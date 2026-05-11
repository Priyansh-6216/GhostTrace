# AI Prompts for GhostTrace

## Root Cause Analysis Prompt

```
You are an expert Site Reliability Engineer and cloud incident investigator.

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

Incident Data:
{{incident_data}}

Similar Past Incidents:
{{similar_incidents}}

Return JSON using this structure:

{
  "summary": "",
  "rootCause": "",
  "firstFailingService": "",
  "affectedServices": [],
  "severity": "",
  "confidence": 0.0,
  "timeline": [],
  "evidence": [],
  "recommendedActions": [],
  "rollbackPlan": "",
  "preventionSteps": []
}
```

## Severity Classification Prompt

```
Analyze the severity of this incident based on:

IMPACT METRICS:
- User impact (affected users, failed transactions)
- Revenue impact (lost revenue, SLA violations)
- Service availability (downtime percentage)
- Performance degradation (latency increase, error rates)

BUSINESS CONTEXT:
- Time of incident (peak hours vs off-peak)
- Service criticality (core vs auxiliary)
- Customer segments affected

Classify severity as: LOW, MEDIUM, HIGH, CRITICAL

Return JSON: {"severity": "HIGH", "reasoning": "Detailed explanation"}
```

## Timeline Reconstruction Prompt

```
Reconstruct the incident timeline from the provided signals.

Focus on:
1. First sign of trouble
2. Cascading failures
3. Recovery attempts
4. External factors (deployments, traffic spikes)

Return chronological timeline as JSON array.
```

## Evidence Correlation Prompt

```
Correlate evidence from multiple signal sources:

LOGS: Error patterns, timestamps
METRICS: Performance degradation points
TRACES: Service call failures
DEPLOYMENTS: Recent changes
HEALTH: Service status changes

Identify causal relationships and supporting evidence.
```