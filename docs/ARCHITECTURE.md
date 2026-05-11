# GhostTrace Architecture

## High-Level Architecture

```
Production System
        |
        v
CloudWatch Alarms / EventBridge Rules
        |
        v
Incident Trigger Lambda
        |
        v
SQS Queue
        |
        v
Incident Analyzer Worker
        |
        |---- CloudWatch Logs Collector
        |---- X-Ray Trace Collector
        |---- Metrics Collector
        |---- Deployment Correlator
        |---- Kafka Lag Analyzer
        |
        v
AI Correlation Engine
        |
        v
Incident Report Generator
        |
        |---- Slack Notification
        |---- Email Notification
        |---- REST API Response
        |---- Markdown Report in S3
```

## Services and Responsibilities

### 1. Incident API
- **Technology**: Java Spring Boot
- **Purpose**: Expose REST APIs to trigger, fetch, and review incidents
- **APIs**:
  - `POST /api/incidents/trigger`
  - `GET /api/incidents/{id}`
  - `GET /api/incidents`
  - `GET /api/incidents/{id}/status`
  - `POST /api/incidents/{id}/reanalyze`

### 4. Demo Services
- **checkout-service**: FastAPI service (Port 8001) - Simulates e-commerce checkout
- **payment-service**: FastAPI service (Port 8002) - Simulates payment processing with DynamoDB
- **inventory-service**: FastAPI service (Port 8003) - Simulates inventory checking
- **Features**: OpenTelemetry tracing, structured JSON logging, intentional failure endpoints
- **Tracing**: OTLP export to OpenTelemetry Collector

### 3. AI Correlation Engine
- **Technology**: Python FastAPI
- **Purpose**: Analyze all collected signals using AI
- **Answers**:
  - What failed first?
  - Which service caused the issue?
  - What was the blast radius?
  - Was there a deployment before the incident?
  - Were errors repeated?
  - Was the issue caused by infrastructure, code, database, or traffic?
  - What should be done next?

### 4. Report Generator
- **Technology**: Java Spring Boot
- **Purpose**: Generate incident reports in Markdown and JSON
- **Includes**:
  - Incident summary
  - Timeline
  - Affected services
  - Probable root cause
  - Evidence
  - Severity
  - Recommended fix
  - Rollback suggestion
  - Prevention steps

### 5. Slack Notifier
- **Technology**: Python
- **Purpose**: Send concise AI-generated summaries to Slack
- **Example Message**:
  ```
  GhostTrace Incident Report

  Service: checkout-service
  Severity: HIGH
  Root Cause: payment-service deployment caused retry storm
  Impact: latency increased by 420 percent
  Recommendation: rollback payment-service v1.4.2
  Report: s3://ghosttrace-reports/incidents/INC-1023.md
  ```

## Data Flow

1. **Trigger**: CloudWatch alarm or manual trigger via API
2. **Collection**: Collector service gathers AWS signals
3. **Analysis**: AI engine correlates signals and identifies root cause
4. **Report**: Report generator creates detailed postmortem
5. **Notification**: Slack/email notifications sent with summary
6. **Access**: Engineers access full reports via API/CLI/S3

## Current Status

**Day 4**: Simulated Production System implemented.

- Incident API Service completed (Day 2)
- AWS Collector Service completed (Day 3)
- Demo microservices: checkout-service, payment-service, inventory-service
- OpenTelemetry tracing setup with collector
- Structured JSON logging across all services
- Failure simulation endpoints
- Automated incident trigger script
- Docker containerization for all demo services

Next: Day 5 — AI Correlation Engine