package com.ghosttrace.collector.collector;

import org.springframework.stereotype.Component;
import reactor.core.publisher.Mono;
import software.amazon.awssdk.services.cloudwatch.CloudWatchClient;
import software.amazon.awssdk.services.cloudwatch.model.*;

import java.time.Instant;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Component
public class CloudWatchMetricsCollector implements SignalCollector<Map<String, Double>> {

    private final CloudWatchClient cloudWatchClient;

    public CloudWatchMetricsCollector(CloudWatchClient cloudWatchClient) {
        this.cloudWatchClient = cloudWatchClient;
    }

    @Override
    public Mono<Map<String, Double>> collect(String incidentId, Instant startTime, Instant endTime) {
        return Mono.fromCallable(() -> {
            Map<String, Double> metrics = new HashMap<>();

            // Define key metrics to collect
            List<String> metricNames = List.of(
                "CPUUtilization", "MemoryUtilization", "Latency", "ErrorRate",
                "RequestCount", "ThrottleCount", "Duration"
            );

            for (String metricName : metricNames) {
                try {
                    GetMetricStatisticsRequest request = GetMetricStatisticsRequest.builder()
                            .namespace("AWS/ECS")  // Focus on ECS metrics
                            .metricName(metricName)
                            .startTime(startTime)
                            .endTime(endTime)
                            .period(300)  // 5-minute periods
                            .statistics(Statistic.AVERAGE, Statistic.MAXIMUM)
                            .build();

                    GetMetricStatisticsResponse response = cloudWatchClient.getMetricStatistics(request);

                    for (Datapoint datapoint : response.datapoints()) {
                        String key = String.format("%s.%s.avg", getServiceNameFromDimensions(request), metricName.toLowerCase());
                        if (datapoint.average().isPresent()) {
                            metrics.put(key, datapoint.average().get());
                        }

                        String maxKey = String.format("%s.%s.max", getServiceNameFromDimensions(request), metricName.toLowerCase());
                        if (datapoint.maximum().isPresent()) {
                            metrics.put(maxKey, datapoint.maximum().get());
                        }
                    }
                } catch (Exception e) {
                    // Log error but continue with other metrics
                    System.err.println("Error collecting metric " + metricName + ": " + e.getMessage());
                }
            }

            return metrics;
        });
    }

    @Override
    public String getSignalType() {
        return "metrics";
    }

    private String getServiceNameFromDimensions(GetMetricStatisticsRequest request) {
        // In a real implementation, you'd extract service name from dimensions
        // For now, return a placeholder
        return "unknown-service";
    }
}