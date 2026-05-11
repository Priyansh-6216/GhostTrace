package com.ghosttrace.collector.collector;

import com.ghosttrace.collector.dto.IncidentSignals;
import org.springframework.stereotype.Component;
import reactor.core.publisher.Mono;
import software.amazon.awssdk.services.xray.XRayClient;
import software.amazon.awssdk.services.xray.model.*;

import java.time.Instant;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Component
public class XRayCollector implements SignalCollector<List<IncidentSignals.TraceEntry>> {

    private final XRayClient xRayClient;

    public XRayCollector(XRayClient xRayClient) {
        this.xRayClient = xRayClient;
    }

    @Override
    public Mono<List<IncidentSignals.TraceEntry>> collect(String incidentId, Instant startTime, Instant endTime) {
        return Mono.fromCallable(() -> {
            List<IncidentSignals.TraceEntry> traces = new ArrayList<>();

            // Get trace summaries for the time window
            GetTraceSummariesRequest summariesRequest = GetTraceSummariesRequest.builder()
                    .startTime(startTime)
                    .endTime(endTime)
                    .build();

            GetTraceSummariesResponse summariesResponse = xRayClient.getTraceSummaries(summariesRequest);

            for (TraceSummary summary : summariesResponse.traceSummaries()) {
                if (summary.hasError() && summary.errorRootCauses().size() > 0) {
                    // Get detailed trace information
                    GetTraceRequest traceRequest = GetTraceRequest.builder()
                            .traceIds(summary.id())
                            .build();

                    GetTraceResponse traceResponse = xRayClient.getTrace(traceRequest);

                    for (Trace trace : traceResponse.traces()) {
                        for (Segment segment : trace.segments()) {
                            if (segment.hasError()) {
                                String rootService = extractServiceName(segment.name());
                                String failedService = extractFailedService(segment);

                                IncidentSignals.TraceEntry traceEntry = new IncidentSignals.TraceEntry(
                                    summary.id(),
                                    rootService,
                                    failedService,
                                    summary.duration().longValue(),
                                    summary.startTime(),
                                    extractAnnotations(segment)
                                );
                                traces.add(traceEntry);
                            }
                        }
                    }
                }
            }

            return traces;
        });
    }

    @Override
    public String getSignalType() {
        return "traces";
    }

    private String extractServiceName(String segmentName) {
        // Extract service name from segment name
        return segmentName.split("\\.")[0];
    }

    private String extractFailedService(Segment segment) {
        // Find the service that failed
        if (segment.hasError()) {
            return extractServiceName(segment.name());
        }
        return "unknown";
    }

    private Map<String, Object> extractAnnotations(Segment segment) {
        Map<String, Object> annotations = new HashMap<>();
        // Extract relevant annotations from the segment
        // This would depend on your X-Ray instrumentation
        return annotations;
    }
}