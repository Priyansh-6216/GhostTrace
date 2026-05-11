package com.ghosttrace.collector.dto;

import java.time.Instant;
import java.util.List;
import java.util.Map;

public class IncidentSignals {

    private String incidentId;
    private Signals signals;

    public IncidentSignals() {}

    public IncidentSignals(String incidentId, Signals signals) {
        this.incidentId = incidentId;
        this.signals = signals;
    }

    public String getIncidentId() { return incidentId; }
    public void setIncidentId(String incidentId) { this.incidentId = incidentId; }

    public Signals getSignals() { return signals; }
    public void setSignals(Signals signals) { this.signals = signals; }

    public static class Signals {
        private List<LogEntry> logs;
        private Map<String, Double> metrics;
        private List<TraceEntry> traces;
        private List<DeploymentEntry> deployments;
        private Map<String, Object> ecsHealth;

        public Signals() {}

        public Signals(List<LogEntry> logs, Map<String, Double> metrics,
                      List<TraceEntry> traces, List<DeploymentEntry> deployments,
                      Map<String, Object> ecsHealth) {
            this.logs = logs;
            this.metrics = metrics;
            this.traces = traces;
            this.deployments = deployments;
            this.ecsHealth = ecsHealth;
        }

        // Getters and setters
        public List<LogEntry> getLogs() { return logs; }
        public void setLogs(List<LogEntry> logs) { this.logs = logs; }

        public Map<String, Double> getMetrics() { return metrics; }
        public void setMetrics(Map<String, Double> metrics) { this.metrics = metrics; }

        public List<TraceEntry> getTraces() { return traces; }
        public void setTraces(List<TraceEntry> traces) { this.traces = traces; }

        public List<DeploymentEntry> getDeployments() { return deployments; }
        public void setDeployments(List<DeploymentEntry> deployments) { this.deployments = deployments; }

        public Map<String, Object> getEcsHealth() { return ecsHealth; }
        public void setEcsHealth(Map<String, Object> ecsHealth) { this.ecsHealth = ecsHealth; }
    }

    public static class LogEntry {
        private Instant timestamp;
        private String service;
        private String message;
        private String logGroup;
        private String logStream;

        public LogEntry() {}

        public LogEntry(Instant timestamp, String service, String message,
                       String logGroup, String logStream) {
            this.timestamp = timestamp;
            this.service = service;
            this.message = message;
            this.logGroup = logGroup;
            this.logStream = logStream;
        }

        // Getters and setters
        public Instant getTimestamp() { return timestamp; }
        public void setTimestamp(Instant timestamp) { this.timestamp = timestamp; }

        public String getService() { return service; }
        public void setService(String service) { this.service = service; }

        public String getMessage() { return message; }
        public void setMessage(String message) { this.message = message; }

        public String getLogGroup() { return logGroup; }
        public void setLogGroup(String logGroup) { this.logGroup = logGroup; }

        public String getLogStream() { return logStream; }
        public void setLogStream(String logStream) { this.logStream = logStream; }
    }

    public static class TraceEntry {
        private String traceId;
        private String rootService;
        private String failedService;
        private long durationMs;
        private Instant startTime;
        private Map<String, Object> annotations;

        public TraceEntry() {}

        public TraceEntry(String traceId, String rootService, String failedService,
                         long durationMs, Instant startTime, Map<String, Object> annotations) {
            this.traceId = traceId;
            this.rootService = rootService;
            this.failedService = failedService;
            this.durationMs = durationMs;
            this.startTime = startTime;
            this.annotations = annotations;
        }

        // Getters and setters
        public String getTraceId() { return traceId; }
        public void setTraceId(String traceId) { this.traceId = traceId; }

        public String getRootService() { return rootService; }
        public void setRootService(String rootService) { this.rootService = rootService; }

        public String getFailedService() { return failedService; }
        public void setFailedService(String failedService) { this.failedService = failedService; }

        public long getDurationMs() { return durationMs; }
        public void setDurationMs(long durationMs) { this.durationMs = durationMs; }

        public Instant getStartTime() { return startTime; }
        public void setStartTime(Instant startTime) { this.startTime = startTime; }

        public Map<String, Object> getAnnotations() { return annotations; }
        public void setAnnotations(Map<String, Object> annotations) { this.annotations = annotations; }
    }

    public static class DeploymentEntry {
        private String serviceName;
        private String version;
        private Instant deployedAt;
        private String deploymentId;

        public DeploymentEntry() {}

        public DeploymentEntry(String serviceName, String version, Instant deployedAt, String deploymentId) {
            this.serviceName = serviceName;
            this.version = version;
            this.deployedAt = deployedAt;
            this.deploymentId = deploymentId;
        }

        // Getters and setters
        public String getServiceName() { return serviceName; }
        public void setServiceName(String serviceName) { this.serviceName = serviceName; }

        public String getVersion() { return version; }
        public void setVersion(String version) { this.version = version; }

        public Instant getDeployedAt() { return deployedAt; }
        public void setDeployedAt(Instant deployedAt) { this.deployedAt = deployedAt; }

        public String getDeploymentId() { return deploymentId; }
        public void setDeploymentId(String deploymentId) { this.deploymentId = deploymentId; }
    }
}