# GhostTrace API Documentation

## Base URL
```
http://localhost:8080
```

## Endpoints

### Trigger Incident
**POST** `/api/incidents/trigger`

Trigger a new incident investigation.

**Request Body:**
```json
{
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

**Response:**
```json
{
  "incidentId": "INC-12345678",
  "serviceName": "checkout-service",
  "environment": "production",
  "triggerType": "LATENCY_SPIKE",
  "startedAt": "2026-05-10T10:15:00",
  "severity": "HIGH",
  "status": "ACTIVE",
  "metrics": {
    "latencyP95": 2800,
    "errorRate": 12.5,
    "cpuUsage": 83
  },
  "createdAt": "2026-05-10T10:15:00",
  "updatedAt": "2026-05-10T10:15:00"
}
```

### Get Incident
**GET** `/api/incidents/{incidentId}`

Retrieve incident details by ID.

**Response:**
```json
{
  "incidentId": "INC-12345678",
  "serviceName": "checkout-service",
  "environment": "production",
  "triggerType": "LATENCY_SPIKE",
  "startedAt": "2026-05-10T10:15:00",
  "severity": "HIGH",
  "status": "ACTIVE",
  "metrics": {...},
  "analysis": {...},
  "reportUrl": "s3://ghosttrace-reports/incidents/INC-12345678.md",
  "createdAt": "2026-05-10T10:15:00",
  "updatedAt": "2026-05-10T10:15:00"
}
```

### Get All Incidents
**GET** `/api/incidents`

Retrieve all incidents.

**Response:**
```json
[
  {
    "incidentId": "INC-12345678",
    "serviceName": "checkout-service",
    ...
  }
]
```

### Get Incident Status
**GET** `/api/incidents/{incidentId}/status`

Get the current status of an incident.

**Response:**
```json
{
  "incidentId": "INC-12345678",
  "status": "ACTIVE",
  "message": "Incident status retrieved successfully"
}
```

### Reanalyze Incident
**POST** `/api/incidents/{incidentId}/reanalyze`

Trigger reanalysis of an existing incident.

**Response:**
```json
{
  "incidentId": "INC-12345678",
  "status": "ACTIVE",
  "message": "Reanalysis triggered successfully"
}
```

## Swagger Documentation

Access the interactive API documentation at:
```
http://localhost:8080/swagger-ui.html
```

## Error Responses

All endpoints may return the following error responses:

- `400 Bad Request`: Invalid request data
- `404 Not Found`: Incident not found
- `500 Internal Server Error`: Server error