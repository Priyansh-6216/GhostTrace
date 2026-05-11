package com.ghosttrace.collector.service;

import com.ghosttrace.collector.collector.*;
import com.ghosttrace.collector.dto.IncidentSignals;
import org.springframework.stereotype.Service;
import reactor.core.publisher.Mono;

import java.time.Instant;
import java.util.List;
import java.util.Map;

@Service
public class AwsDataCollectorService {

    private final CloudWatchLogsCollector logsCollector;
    private final CloudWatchMetricsCollector metricsCollector;
    private final XRayCollector xrayCollector;
    private final EcsCollector ecsCollector;
    private final DeploymentCollector deploymentCollector;

    public AwsDataCollectorService(
            CloudWatchLogsCollector logsCollector,
            CloudWatchMetricsCollector metricsCollector,
            XRayCollector xrayCollector,
            EcsCollector ecsCollector,
            DeploymentCollector deploymentCollector) {
        this.logsCollector = logsCollector;
        this.metricsCollector = metricsCollector;
        this.xrayCollector = xrayCollector;
        this.ecsCollector = ecsCollector;
        this.deploymentCollector = deploymentCollector;
    }

    public Mono<IncidentSignals> collectIncidentSignals(String incidentId, Instant startTime, Instant endTime) {
        return Mono.zip(
                logsCollector.collect(incidentId, startTime, endTime),
                metricsCollector.collect(incidentId, startTime, endTime),
                xrayCollector.collect(incidentId, startTime, endTime),
                deploymentCollector.collect(incidentId, startTime, endTime),
                ecsCollector.collect(incidentId, startTime, endTime)
        ).map(tuple -> {
            IncidentSignals.Signals signals = new IncidentSignals.Signals(
                    tuple.getT1(), // logs
                    tuple.getT2(), // metrics
                    tuple.getT3(), // traces
                    tuple.getT4(), // deployments
                    tuple.getT5()  // ecs health
            );

            return new IncidentSignals(incidentId, signals);
        });
    }
}