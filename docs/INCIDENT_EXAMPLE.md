# Sample Incident Payload

## Incident JSON Format

```json
{
  "incidentId": "INC-1001",
  "serviceName": "checkout-service",
  "environment": "production",
  "triggerType": "LATENCY_SPIKE",
  "startedAt": "2026-05-10T10:15:00Z",
  "severity": "HIGH",
  "metrics": {
    "latencyP95": 2800,
    "errorRate": 12.5,
    "cpuUsage": 83
  }
}
```

## Collector Output Format

```json
{
  "incidentId": "INC-1001",
  "signals": {
    "logs": [
      {
        "timestamp": "2026-05-10T10:16:00Z",
        "service": "payment-service",
        "message": "DynamoDB timeout after retry attempt 5"
      }
    ],
    "metrics": {
      "checkout-service.latency.p95": 2800,
      "payment-service.errorRate": 18.4
    },
    "traces": [
      {
        "traceId": "1-abc",
        "rootService": "checkout-service",
        "failedService": "payment-service",
        "durationMs": 3100
      }
    ]
  }
}
```

## AI Analysis Output

```json
{
  "incidentId": "INC-1001",
  "rootCause": "payment-service deployment introduced excessive DynamoDB retries",
  "confidence": 0.87,
  "failureCategory": "APPLICATION_CODE",
  "affectedServices": [
    "checkout-service",
    "payment-service"
  ],
  "evidence": [
    "payment-service errors started 2 minutes before checkout latency spike",
    "DynamoDB timeout logs repeated 184 times",
    "deployment v1.4.2 occurred 6 minutes before incident"
  ],
  "recommendedActions": [
    "rollback payment-service to v1.4.1",
    "reduce retry attempts from 5 to 2",
    "add circuit breaker around DynamoDB calls"
  ]
}
```