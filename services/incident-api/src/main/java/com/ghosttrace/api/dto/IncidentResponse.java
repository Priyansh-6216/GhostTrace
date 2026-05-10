package com.ghosttrace.api.dto;

import com.ghosttrace.api.model.Incident;

import java.time.LocalDateTime;
import java.util.Map;

public class IncidentResponse {

    private String incidentId;
    private String serviceName;
    private String environment;
    private String triggerType;
    private LocalDateTime startedAt;
    private String severity;
    private Incident.IncidentStatus status;
    private Map<String, Object> metrics;
    private Map<String, Object> analysis;
    private String reportUrl;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;

    // Constructor from Incident entity
    public IncidentResponse(Incident incident) {
        this.incidentId = incident.getIncidentId();
        this.serviceName = incident.getServiceName();
        this.environment = incident.getEnvironment();
        this.triggerType = incident.getTriggerType();
        this.startedAt = incident.getStartedAt();
        this.severity = incident.getSeverity();
        this.status = incident.getStatus();
        this.metrics = incident.getMetrics();
        this.analysis = incident.getAnalysis();
        this.reportUrl = incident.getReportUrl();
        this.createdAt = incident.getCreatedAt();
        this.updatedAt = incident.getUpdatedAt();
    }

    // Getters and Setters
    public String getIncidentId() { return incidentId; }
    public void setIncidentId(String incidentId) { this.incidentId = incidentId; }

    public String getServiceName() { return serviceName; }
    public void setServiceName(String serviceName) { this.serviceName = serviceName; }

    public String getEnvironment() { return environment; }
    public void setEnvironment(String environment) { this.environment = environment; }

    public String getTriggerType() { return triggerType; }
    public void setTriggerType(String triggerType) { this.triggerType = triggerType; }

    public LocalDateTime getStartedAt() { return startedAt; }
    public void setStartedAt(LocalDateTime startedAt) { this.startedAt = startedAt; }

    public String getSeverity() { return severity; }
    public void setSeverity(String severity) { this.severity = severity; }

    public Incident.IncidentStatus getStatus() { return status; }
    public void setStatus(Incident.IncidentStatus status) { this.status = status; }

    public Map<String, Object> getMetrics() { return metrics; }
    public void setMetrics(Map<String, Object> metrics) { this.metrics = metrics; }

    public Map<String, Object> getAnalysis() { return analysis; }
    public void setAnalysis(Map<String, Object> analysis) { this.analysis = analysis; }

    public String getReportUrl() { return reportUrl; }
    public void setReportUrl(String reportUrl) { this.reportUrl = reportUrl; }

    public LocalDateTime getCreatedAt() { return createdAt; }
    public void setCreatedAt(LocalDateTime createdAt) { this.createdAt = createdAt; }

    public LocalDateTime getUpdatedAt() { return updatedAt; }
    public void setUpdatedAt(LocalDateTime updatedAt) { this.updatedAt = updatedAt; }
}