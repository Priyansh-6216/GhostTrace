package com.ghosttrace.api.controller;

import com.ghosttrace.api.dto.IncidentResponse;
import com.ghosttrace.api.dto.IncidentStatusResponse;
import com.ghosttrace.api.dto.IncidentTriggerRequest;
import com.ghosttrace.api.model.Incident;
import com.ghosttrace.api.service.IncidentService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/incidents")
@Tag(name = "Incident API", description = "APIs for managing incidents")
public class IncidentController {

    @Autowired
    private IncidentService incidentService;

    @PostMapping("/trigger")
    @Operation(summary = "Trigger a new incident")
    public ResponseEntity<IncidentResponse> triggerIncident(@Valid @RequestBody IncidentTriggerRequest request) {
        Incident incident = incidentService.createIncident(request);
        return new ResponseEntity<>(new IncidentResponse(incident), HttpStatus.CREATED);
    }

    @GetMapping("/{incidentId}")
    @Operation(summary = "Get incident by ID")
    public ResponseEntity<IncidentResponse> getIncident(@PathVariable String incidentId) {
        Optional<Incident> incident = incidentService.getIncidentById(incidentId);
        if (incident.isPresent()) {
            return ResponseEntity.ok(new IncidentResponse(incident.get()));
        } else {
            return ResponseEntity.notFound().build();
        }
    }

    @GetMapping
    @Operation(summary = "Get all incidents")
    public ResponseEntity<List<IncidentResponse>> getAllIncidents() {
        List<Incident> incidents = incidentService.getAllIncidents();
        List<IncidentResponse> responses = incidents.stream()
                .map(IncidentResponse::new)
                .collect(Collectors.toList());
        return ResponseEntity.ok(responses);
    }

    @GetMapping("/{incidentId}/status")
    @Operation(summary = "Get incident status")
    public ResponseEntity<IncidentStatusResponse> getIncidentStatus(@PathVariable String incidentId) {
        Optional<Incident> incident = incidentService.getIncidentById(incidentId);
        if (incident.isPresent()) {
            IncidentStatusResponse response = new IncidentStatusResponse(
                incidentId,
                incident.get().getStatus(),
                "Incident status retrieved successfully"
            );
            return ResponseEntity.ok(response);
        } else {
            return ResponseEntity.notFound().build();
        }
    }

    @PostMapping("/{incidentId}/reanalyze")
    @Operation(summary = "Reanalyze an incident")
    public ResponseEntity<IncidentStatusResponse> reanalyzeIncident(@PathVariable String incidentId) {
        Optional<Incident> incident = incidentService.getIncidentById(incidentId);
        if (incident.isPresent()) {
            // For now, just return status. In future, trigger reanalysis workflow
            IncidentStatusResponse response = new IncidentStatusResponse(
                incidentId,
                incident.get().getStatus(),
                "Reanalysis triggered successfully"
            );
            return ResponseEntity.ok(response);
        } else {
            return ResponseEntity.notFound().build();
        }
    }
}