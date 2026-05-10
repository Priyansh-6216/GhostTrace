package com.ghosttrace.api.dto;

import com.ghosttrace.api.model.Incident;

public class IncidentStatusResponse {

    private String incidentId;
    private Incident.IncidentStatus status;
    private String message;

    public IncidentStatusResponse(String incidentId, Incident.IncidentStatus status, String message) {
        this.incidentId = incidentId;
        this.status = status;
        this.message = message;
    }

    // Getters and Setters
    public String getIncidentId() { return incidentId; }
    public void setIncidentId(String incidentId) { this.incidentId = incidentId; }

    public Incident.IncidentStatus getStatus() { return status; }
    public void setStatus(Incident.IncidentStatus status) { this.status = status; }

    public String getMessage() { return message; }
    public void setMessage(String message) { this.message = message; }
}