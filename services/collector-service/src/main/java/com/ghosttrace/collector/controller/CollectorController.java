package com.ghosttrace.collector.controller;

import com.ghosttrace.collector.dto.IncidentSignals;
import com.ghosttrace.collector.service.AwsDataCollectorService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Mono;

import java.time.Instant;

@RestController
@RequestMapping("/api/collector")
@Tag(name = "AWS Data Collector", description = "APIs for collecting AWS observability data")
public class CollectorController {

    private final AwsDataCollectorService collectorService;

    public CollectorController(AwsDataCollectorService collectorService) {
        this.collectorService = collectorService;
    }

    @PostMapping("/collect/{incidentId}")
    @Operation(summary = "Collect AWS signals for an incident")
    public Mono<ResponseEntity<IncidentSignals>> collectSignals(
            @PathVariable String incidentId,
            @RequestParam Instant startTime,
            @RequestParam Instant endTime) {

        return collectorService.collectIncidentSignals(incidentId, startTime, endTime)
                .map(signals -> ResponseEntity.ok(signals))
                .onErrorResume(error -> {
                    // Log error and return appropriate response
                    System.err.println("Error collecting signals: " + error.getMessage());
                    return Mono.just(ResponseEntity.internalServerError().build());
                });
    }
}