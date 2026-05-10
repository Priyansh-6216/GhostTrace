# GhostTrace — AI-Powered AWS Incident Investigator for Microservices

## Project Goal

Build an AI-powered backend system that investigates production incidents automatically using AWS logs, traces, metrics, and deployment history.

The system should not use a dashboard.

Instead, it should work through:

* REST APIs
* Slack notifications
* CLI commands
* AI-generated incident reports
* JSON responses
* Markdown postmortems

## Core Idea

When a production issue happens, GhostTrace should automatically collect system signals from AWS, analyze the issue using AI, identify the probable root cause, and generate a human-readable incident report.

Example:

```
Incident detected: checkout-service latency spike

Probable root cause:
payment-service deployment v1.4.2 introduced DynamoDB retry storm.

Impact:
checkout-service latency increased by 420 percent.
12 percent of payment requests failed.
Kafka consumer lag increased after retries started.

Recommended action:
rollback payment-service to v1.4.1 and reduce retry count from 5 to 2.
```

## Tech Stack

### Backend
- Java 17
- Spring Boot
- Python FastAPI
- Kafka
- Redis
- PostgreSQL
- Docker

### AWS
- AWS Lambda
- Amazon ECS Fargate
- Amazon CloudWatch
- AWS X-Ray
- Amazon EventBridge
- Amazon SQS
- Amazon SNS
- Amazon S3
- Amazon DynamoDB
- Amazon Bedrock
- AWS IAM
- AWS API Gateway

### AI
- Amazon Bedrock or OpenAI API
- RAG
- Vector embeddings
- Prompt engineering
- Log summarization
- Root cause analysis
- Incident report generation

### DevOps
- Docker
- Terraform
- GitHub Actions
- AWS CLI
- CloudWatch Logs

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

## Main Services

### 1. Incident API
Expose REST APIs to trigger, fetch, and review incidents.

### 2. Collector Service
Collect AWS system data: CloudWatch logs, metrics, X-Ray traces, ECS service health, etc.

### 3. AI Correlation Engine
Analyze collected signals using AI to identify root causes.

### 4. Report Generator
Generate incident reports in Markdown and JSON.

### 5. Slack Notifier
Send concise AI-generated summaries to Slack.

## Day-by-Day Timeline

This project is built day by day following a detailed roadmap. See `docs/ARCHITECTURE.md` for current progress.

## Getting Started

1. Clone the repository
2. Run `docker-compose up` for local development
3. See `docs/AWS_SETUP.md` for AWS deployment

## License

MIT