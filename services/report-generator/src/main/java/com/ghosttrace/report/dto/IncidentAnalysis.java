package com.ghosttrace.report.dto;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

public class IncidentAnalysis {

    private String incidentId;
    private String summary;
    private String rootCause;
    private String firstFailingService;
    private List<String> affectedServices;
    private String severity;
    private double confidence;
    private List<TimelineEvent> timeline;
    private List<String> evidence;
    private List<String> recommendedActions;
    private String rollbackPlan;
    private List<String> preventionSteps;

    // Incident metadata
    private String serviceName;
    private String environment;
    private String triggerType;
    private LocalDateTime startedAt;
    private Map<String, Object> metrics;

    public IncidentAnalysis() {}

    // Getters and setters
    public String getIncidentId() { return incidentId; }
    public void setIncidentId(String incidentId) { this.incidentId = incidentId; }

    public String getSummary() { return summary; }
    public void setSummary(String summary) { this.summary = summary; }

    public String getRootCause() { return rootCause; }
    public void setRootCause(String rootCause) { this.rootCause = rootCause; }

    public String getFirstFailingService() { return firstFailingService; }
    public void setFirstFailingService(String firstFailingService) { this.firstFailingService = firstFailingService; }

    public List<String> getAffectedServices() { return affectedServices; }
    public void setAffectedServices(List<String> affectedServices) { this.affectedServices = affectedServices; }

    public String getSeverity() { return severity; }
    public void setSeverity(String severity) { this.severity = severity; }

    public double getConfidence() { return confidence; }
    public void setConfidence(double confidence) { this.confidence = confidence; }

    public List<TimelineEvent> getTimeline() { return timeline; }
    public void setTimeline(List<TimelineEvent> timeline) { this.timeline = timeline; }

    public List<String> getEvidence() { return evidence; }
    public void setEvidence(List<String> evidence) { this.evidence = evidence; }

    public List<String> getRecommendedActions() { return recommendedActions; }
    public void setRecommendedActions(List<String> recommendedActions) { this.recommendedActions = recommendedActions; }

    public String getRollbackPlan() { return rollbackPlan; }
    public void setRollbackPlan(String rollbackPlan) { this.rollbackPlan = rollbackPlan; }

    public List<String> getPreventionSteps() { return preventionSteps; }
    public void setPreventionSteps(List<String> preventionSteps) { this.preventionSteps = preventionSteps; }

    public String getServiceName() { return serviceName; }
    public void setServiceName(String serviceName) { this.serviceName = serviceName; }

    public String getEnvironment() { return environment; }
    public void setEnvironment(String environment) { this.environment = environment; }

    public String getTriggerType() { return triggerType; }
    public void setTriggerType(String triggerType) { this.triggerType = triggerType; }

    public LocalDateTime getStartedAt() { return startedAt; }
    public void setStartedAt(LocalDateTime startedAt) { this.startedAt = startedAt; }

    public Map<String, Object> getMetrics() { return metrics; }
    public void setMetrics(Map<String, Object> metrics) { this.metrics = metrics; }

    public static class TimelineEvent {
        private String timestamp;
        private String event;

        public TimelineEvent() {}

        public TimelineEvent(String timestamp, String event) {
            this.timestamp = timestamp;
            this.event = event;
        }

        public String getTimestamp() { return timestamp; }
        public void setTimestamp(String timestamp) { this.timestamp = timestamp; }

        public String getEvent() { return event; }
        public void setEvent(String event) { this.event = event; }
    }
}