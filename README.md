# GhostTrace - AI-Powered Incident Investigation Platform

GhostTrace is a comprehensive incident investigation platform that leverages AI to automatically analyze system failures, correlate events, and generate detailed incident reports. Built with microservices architecture, it provides real-time monitoring, intelligent root cause analysis, and automated reporting capabilities.

## 🚀 Features

### Core Capabilities
- **AI-Powered Root Cause Analysis**: Uses OpenAI GPT-4 to analyze incident signals and determine root causes
- **Real-time Signal Collection**: Collects metrics, logs, and traces from AWS CloudWatch and X-Ray
- **Automated Report Generation**: Creates detailed Markdown and JSON reports stored in S3
- **Multi-channel Notifications**: Sends alerts via Slack and email
- **Distributed Tracing**: Full observability with OpenTelemetry integration
- **Comprehensive Monitoring**: Prometheus metrics and Grafana dashboards

### Services Architecture
- **Incident API** (Java Spring Boot): REST API for incident management
- **Collector Service** (Java Spring Boot): AWS CloudWatch/X-Ray data collection
- **AI Correlation Engine** (Python FastAPI): GPT-4 powered incident analysis
- **Report Generator** (Java Spring Boot): Automated report creation and S3 storage
- **Notification Service** (Python FastAPI): Multi-channel alerting
- **Demo Microservices**: Sample e-commerce system with distributed tracing

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Incident API  │    │ Collector       │    │ AI Correlation │
│   (Port 8080)   │◄──►│ Service (8081)  │◄──►│ Engine (8000)  │
│                 │    │                 │    │                 │
│ • REST API      │    │ • CloudWatch    │    │ • GPT-4 Analysis│
│ • PostgreSQL    │    │ • X-Ray         │    │ • Root Cause    │
│ • CRUD Ops      │    │ • Signal Proc.  │    │ • Confidence    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                        │                        │
         ▼                        ▼                        ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Report Generator│    │ Notification    │    │   Monitoring    │
│   (Port 8082)   │    │ Service (8004)  │    │   Stack         │
│                 │    │                 │    │ • Prometheus    │
│ • Markdown/JSON │    │ • Slack         │    │ • Grafana       │
│ • S3 Storage    │    │ • Email         │    │ • AlertManager  │
│ • Templates     │    │ • Webhooks      │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🛠️ Technology Stack

### Backend Services
- **Java**: Spring Boot 3.2.0 with JPA, WebFlux
- **Python**: FastAPI with async support
- **Database**: PostgreSQL 15 with JSONB support
- **Cache**: Redis 7 for session and caching
- **Message Queue**: Redis pub/sub for inter-service communication

### Cloud & Infrastructure
- **AWS**: CloudWatch, X-Ray, S3, ECS, RDS
- **Containerization**: Docker with multi-stage builds
- **Orchestration**: Docker Compose for local dev, ECS for production
- **Infrastructure as Code**: Terraform for AWS resources

### Observability
- **Distributed Tracing**: OpenTelemetry with OTLP export
- **Metrics**: Prometheus with custom application metrics
- **Visualization**: Grafana dashboards
- **Alerting**: AlertManager with Slack/email notifications

### Development & CI/CD
- **Build Tool**: Maven for Java, pip for Python
- **Testing**: JUnit, Mockito, pytest
- **CI/CD**: GitHub Actions with multi-stage pipeline
- **Container Registry**: GitHub Container Registry

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Java 17
- Python 3.11
- OpenAI API Key
- AWS Account (for cloud features)

### Environment Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/ghosttrace.git
   cd ghosttrace
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` with your credentials:
   ```env
   OPENAI_API_KEY=your_openai_api_key
   AWS_ACCESS_KEY_ID=your_aws_access_key
   AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key
   SLACK_WEBHOOK_URL=your_slack_webhook_url
   ```

3. **Start all services**
   ```bash
   docker-compose up -d
   ```

4. **Verify services are running**
   ```bash
   docker-compose ps
   ```

### Service Endpoints

| Service | URL | Health Check |
|---------|-----|--------------|
| Incident API | http://localhost:8080 | `/actuator/health` |
| Collector Service | http://localhost:8081 | `/actuator/health` |
| AI Correlation Engine | http://localhost:8000 | `/health` |
| Report Generator | http://localhost:8082 | `/api/reports/health` |
| Notification Service | http://localhost:8004 | `/api/notifications/health` |
| Grafana | http://localhost:3000 | admin/admin |
| Prometheus | http://localhost:9090 | `/targets` |

## 📊 API Usage Examples

### Create an Incident
```bash
curl -X POST http://localhost:8080/api/incidents \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Payment Service Timeout",
    "description": "Users experiencing payment timeouts",
    "severity": "high",
    "serviceName": "payment-service",
    "environment": "production"
  }'
```

### Analyze Incident with AI
```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "incident_id": "INC-001",
    "signals": [
      {
        "timestamp": "2024-01-01T10:00:00Z",
        "service": "payment-service",
        "type": "metric",
        "data": {"response_time": 5000, "error_rate": 0.15}
      }
    ]
  }'
```

### Generate Report
```bash
curl -X POST http://localhost:8082/api/reports/generate \
  -H "Content-Type: application/json" \
  -d '{
    "incidentId": "INC-001",
    "summary": "Payment service degradation",
    "rootCause": "Database connection pool exhaustion",
    "severity": "high",
    "affectedServices": ["payment-service", "checkout-service"],
    "recommendedActions": ["Scale database instances", "Implement connection pooling"]
  }'
```

### Send Notification
```bash
curl -X POST http://localhost:8004/api/notifications/send \
  -H "Content-Type: application/json" \
  -d '{
    "incident_id": "INC-001",
    "summary": "Payment service down",
    "severity": "critical",
    "affected_services": ["payment-service"],
    "root_cause": "Database outage",
    "recommended_actions": ["Failover to backup DB"],
    "channels": ["slack"],
    "report_urls": {
      "markdown": "s3://reports/INC-001.md",
      "json": "s3://reports/INC-001.json"
    }
  }'
```

## 🔧 Development

### Running Individual Services

**Java Services (Incident API, Collector, Report Generator):**
```bash
cd services/incident-api
mvn spring-boot:run
```

**Python Services (AI Engine, Notification):**
```bash
cd services/ai-correlation-engine
pip install -r requirements.txt
python main.py
```

### Testing
```bash
# Java services
mvn test

# Python services
pytest

# Integration tests
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

### Code Quality
```bash
# Java
mvn spotless:check
mvn spotless:apply

# Python
black .
flake8 .
```

## 🚀 Deployment

### Local Development
```bash
docker-compose up -d
```

### AWS ECS Deployment
```bash
# Infrastructure setup
cd infrastructure/terraform
terraform init
terraform plan
terraform apply

# Deploy services
aws ecs update-service --cluster ghosttrace-cluster --service ghosttrace-incident-api --force-new-deployment
```

### CI/CD Pipeline
The GitHub Actions pipeline automatically:
- Runs tests on all services
- Builds and pushes Docker images
- Deploys to development environment on `develop` branch pushes
- Deploys to production on `main` branch pushes

## 📈 Monitoring & Alerting

### Accessing Monitoring Stack
- **Grafana**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090
- **AlertManager**: http://localhost:9093

### Key Metrics
- Service health and response times
- Incident creation and resolution rates
- AI analysis performance and accuracy
- Notification delivery success rates
- Database connection pools and query performance

### Alert Rules
- Service downtime detection
- High error rates (>5%)
- AI analysis failures
- Database performance issues
- Resource utilization thresholds

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow existing code style and patterns
- Add tests for new features
- Update documentation
- Ensure all CI checks pass
- Use conventional commit messages

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI for GPT-4 API
- AWS for cloud services
- Spring Boot and FastAPI communities
- OpenTelemetry project
- Prometheus and Grafana projects

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the troubleshooting guide

---

**GhostTrace** - Making incident investigation intelligent and automated.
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