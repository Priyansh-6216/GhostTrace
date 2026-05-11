# Demo Services

This directory contains simulated microservices for demonstrating GhostTrace incident investigation capabilities.

## Services

### Checkout Service (Port 8001)
- **Purpose**: Simulates e-commerce checkout process
- **Calls**: payment-service, inventory-service
- **Failure Modes**:
  - `payment_timeout`: Simulates payment service timeout
  - `inventory_unavailable`: Simulates inventory service down
  - `high_latency`: Adds artificial latency to simulate slow responses

### Payment Service (Port 8002)
- **Purpose**: Simulates payment processing with DynamoDB interactions
- **Failure Modes**:
  - `timeout`: Gateway timeout
  - `throttling`: DynamoDB throttling (fails 2/3 attempts)
  - `insufficient_funds`: Random insufficient funds errors
  - `card_declined`: Random card declined errors

### Inventory Service (Port 8003)
- **Purpose**: Simulates inventory checking
- **Failure Modes**:
  - `service_unavailable`: Service completely down
  - `high_latency`: Artificial latency
  - `insufficient_stock`: Items out of stock

## Features

- **OpenTelemetry Tracing**: All services export traces via OTLP
- **Structured Logging**: JSON logs with service context
- **Failure Simulation**: REST endpoints to enable/disable failure modes
- **Health Checks**: `/health` endpoints for service monitoring
- **Metrics**: `/metrics` endpoints with mock performance data

## Usage

### Start Services
```bash
docker-compose up checkout-service payment-service inventory-service otel-collector
```

### Test Normal Operation
```bash
curl -X POST http://localhost:8001/checkout \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_123",
    "items": [
      {"id": "item_1", "price": 29.99, "quantity": 2}
    ],
    "payment_method": "credit_card"
  }'
```

### Simulate Failures
```bash
# Enable payment timeout
curl -X POST http://localhost:8002/simulate/failure/timeout

# Enable inventory unavailability
curl -X POST http://localhost:8003/simulate/failure/service_unavailable

# Enable checkout high latency
curl -X POST http://localhost:8001/simulate/failure/high_latency
```

### Run Incident Simulation
```bash
./scripts/trigger-incident.sh
```

This script will:
1. Test normal operation
2. Enable payment timeouts
3. Enable high latency retries
4. Simulate DynamoDB throttling
5. Recover services
6. Show expected GhostTrace analysis

## API Endpoints

### All Services
- `GET /health` - Health check
- `GET /metrics` - Mock metrics
- `POST /simulate/failure/{type}` - Enable failure mode
- `POST /simulate/recovery` - Disable all failures

### Checkout Service
- `POST /checkout` - Process checkout

### Payment Service
- `POST /payment/process` - Process payment

### Inventory Service
- `POST /inventory/check` - Check inventory availability
- `GET /inventory/stock/{item_id}` - Get stock for item

## Logging

All services use structured JSON logging. Logs include:
- Timestamp (ISO format)
- Service name
- Log level
- Request details
- Error information
- Trace IDs (when available)

Example log:
```json
{
  "timestamp": "2026-05-10T10:15:30.123Z",
  "level": "INFO",
  "service": "checkout-service",
  "message": "checkout_started",
  "order_id": "abc-123",
  "user_id": "user_123"
}
```

## Tracing

Services are instrumented with OpenTelemetry:
- Automatic span creation for HTTP requests
- Custom spans for business logic
- OTLP export to collector
- Trace correlation across services

View traces in the OpenTelemetry collector logs or integrate with Jaeger/Zipkin.