package com.ghosttrace.collector.collector;

import org.springframework.stereotype.Component;
import reactor.core.publisher.Mono;
import software.amazon.awssdk.services.ecs.EcsClient;
import software.amazon.awssdk.services.ecs.model.*;

import java.time.Instant;
import java.util.HashMap;
import java.util.Map;

@Component
public class EcsCollector implements SignalCollector<Map<String, Object>> {

    private final EcsClient ecsClient;

    public EcsCollector(EcsClient ecsClient) {
        this.ecsClient = ecsClient;
    }

    @Override
    public Mono<Map<String, Object>> collect(String incidentId, Instant startTime, Instant endTime) {
        return Mono.fromCallable(() -> {
            Map<String, Object> ecsHealth = new HashMap<>();

            // List clusters
            ListClustersRequest clustersRequest = ListClustersRequest.builder().build();
            ListClustersResponse clustersResponse = ecsClient.listClusters(clustersRequest);

            for (String clusterArn : clustersResponse.clusterArns()) {
                // Get cluster details
                DescribeClustersRequest describeClustersRequest = DescribeClustersRequest.builder()
                        .clusters(clusterArn)
                        .build();

                DescribeClustersResponse describeClustersResponse = ecsClient.describeClusters(describeClustersRequest);

                for (Cluster cluster : describeClustersResponse.clusters()) {
                    Map<String, Object> clusterInfo = new HashMap<>();
                    clusterInfo.put("status", cluster.status());
                    clusterInfo.put("runningTasksCount", cluster.runningTasksCount());
                    clusterInfo.put("pendingTasksCount", cluster.pendingTasksCount());

                    // List services in cluster
                    ListServicesRequest servicesRequest = ListServicesRequest.builder()
                            .cluster(cluster.clusterName())
                            .build();

                    ListServicesResponse servicesResponse = ecsClient.listServices(servicesRequest);

                    if (!servicesResponse.serviceArns().isEmpty()) {
                        DescribeServicesRequest describeServicesRequest = DescribeServicesRequest.builder()
                                .cluster(cluster.clusterName())
                                .services(servicesResponse.serviceArns())
                                .build();

                        DescribeServicesResponse describeServicesResponse = ecsClient.describeServices(describeServicesRequest);

                        Map<String, Object> servicesInfo = new HashMap<>();
                        for (Service service : describeServicesResponse.services()) {
                            Map<String, Object> serviceInfo = new HashMap<>();
                            serviceInfo.put("status", service.status());
                            serviceInfo.put("runningCount", service.runningCount());
                            serviceInfo.put("pendingCount", service.pendingCount());
                            serviceInfo.put("desiredCount", service.desiredCount());

                            // Check for deployments
                            if (!service.deployments().isEmpty()) {
                                Deployment latestDeployment = service.deployments().get(0);
                                serviceInfo.put("latestDeploymentId", latestDeployment.id());
                                serviceInfo.put("latestDeploymentStatus", latestDeployment.status());
                                serviceInfo.put("createdAt", latestDeployment.createdAt());
                            }

                            servicesInfo.put(service.serviceName(), serviceInfo);
                        }

                        clusterInfo.put("services", servicesInfo);
                    }

                    ecsHealth.put(cluster.clusterName(), clusterInfo);
                }
            }

            return ecsHealth;
        });
    }

    @Override
    public String getSignalType() {
        return "ecs-health";
    }
}