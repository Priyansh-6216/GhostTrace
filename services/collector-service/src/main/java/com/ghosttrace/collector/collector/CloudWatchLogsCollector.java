package com.ghosttrace.collector.collector;

import com.ghosttrace.collector.dto.IncidentSignals;
import org.springframework.stereotype.Component;
import reactor.core.publisher.Mono;
import software.amazon.awssdk.services.cloudwatchlogs.CloudWatchLogsClient;
import software.amazon.awssdk.services.cloudwatchlogs.model.*;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

@Component
public class CloudWatchLogsCollector implements SignalCollector<List<IncidentSignals.LogEntry>> {

    private final CloudWatchLogsClient cloudWatchLogsClient;

    public CloudWatchLogsCollector(CloudWatchLogsClient cloudWatchLogsClient) {
        this.cloudWatchLogsClient = cloudWatchLogsClient;
    }

    @Override
    public Mono<List<IncidentSignals.LogEntry>> collect(String incidentId, Instant startTime, Instant endTime) {
        return Mono.fromCallable(() -> {
            List<IncidentSignals.LogEntry> logEntries = new ArrayList<>();

            // Get all log groups
            DescribeLogGroupsRequest groupsRequest = DescribeLogGroupsRequest.builder().build();
            DescribeLogGroupsResponse groupsResponse = cloudWatchLogsClient.describeLogGroups(groupsRequest);

            for (LogGroup logGroup : groupsResponse.logGroups()) {
                // For each log group, get log streams
                DescribeLogStreamsRequest streamsRequest = DescribeLogStreamsRequest.builder()
                        .logGroupName(logGroup.logGroupName())
                        .build();

                DescribeLogStreamsResponse streamsResponse = cloudWatchLogsClient.describeLogStreams(streamsRequest);

                for (LogStream logStream : streamsResponse.logStreams()) {
                    // Get log events for this time window
                    GetLogEventsRequest eventsRequest = GetLogEventsRequest.builder()
                            .logGroupName(logGroup.logGroupName())
                            .logStreamName(logStream.logStreamName())
                            .startTime(startTime.getEpochSecond() * 1000)
                            .endTime(endTime.getEpochSecond() * 1000)
                            .startFromHead(true)
                            .build();

                    GetLogEventsResponse eventsResponse = cloudWatchLogsClient.getLogEvents(eventsRequest);

                    for (OutputLogEvent event : eventsResponse.events()) {
                        String service = extractServiceFromLogGroup(logGroup.logGroupName());
                        String message = event.message();

                        if (isErrorLog(message)) {
                            IncidentSignals.LogEntry logEntry = new IncidentSignals.LogEntry(
                                Instant.ofEpochMilli(event.timestamp()),
                                service,
                                message,
                                logGroup.logGroupName(),
                                logStream.logStreamName()
                            );
                            logEntries.add(logEntry);
                        }
                    }
                }
            }

            return logEntries;
        });
    }

    @Override
    public String getSignalType() {
        return "logs";
    }

    private String extractServiceFromLogGroup(String logGroupName) {
        // Extract service name from log group (e.g., /ecs/checkout-service -> checkout-service)
        String[] parts = logGroupName.split("/");
        return parts.length > 1 ? parts[parts.length - 1] : "unknown-service";
    }

    private boolean isErrorLog(String message) {
        // Simple error detection - can be enhanced with more sophisticated logic
        Pattern errorPattern = Pattern.compile("(?i)(error|exception|failed|timeout|throttle)");
        return errorPattern.matcher(message).find();
    }
}