package com.ghosttrace.report.controller;

import com.ghosttrace.report.dto.IncidentAnalysis;
import com.ghosttrace.report.service.ReportGeneratorService;
import com.ghosttrace.report.service.S3StorageService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/reports")
public class ReportController {

    private final ReportGeneratorService reportGeneratorService;
    private final S3StorageService s3StorageService;

    public ReportController(ReportGeneratorService reportGeneratorService,
                           S3StorageService s3StorageService) {
        this.reportGeneratorService = reportGeneratorService;
        this.s3StorageService = s3StorageService;
    }

    @PostMapping("/generate")
    public ResponseEntity<Map<String, Object>> generateReport(@RequestBody IncidentAnalysis analysis) {
        try {
            // Generate reports
            String markdownReport = reportGeneratorService.generateMarkdownReport(analysis);
            String jsonReport = reportGeneratorService.generateJsonReport(analysis);

            // Store in S3
            String markdownUrl = s3StorageService.storeMarkdownReport(analysis.getIncidentId(), markdownReport);
            String jsonUrl = s3StorageService.storeJsonReport(analysis.getIncidentId(), jsonReport);

            // Return response
            Map<String, Object> response = new HashMap<>();
            response.put("incidentId", analysis.getIncidentId());
            response.put("markdownUrl", markdownUrl);
            response.put("jsonUrl", jsonUrl);
            response.put("generatedAt", java.time.Instant.now().toString());
            response.put("status", "success");

            return ResponseEntity.ok(response);

        } catch (Exception e) {
            Map<String, Object> errorResponse = new HashMap<>();
            errorResponse.put("error", "Failed to generate report: " + e.getMessage());
            errorResponse.put("status", "error");
            return ResponseEntity.internalServerError().body(errorResponse);
        }
    }

    @PostMapping("/generate/markdown")
    public ResponseEntity<String> generateMarkdownReport(@RequestBody IncidentAnalysis analysis) {
        try {
            String markdownReport = reportGeneratorService.generateMarkdownReport(analysis);
            return ResponseEntity.ok(markdownReport);
        } catch (Exception e) {
            return ResponseEntity.internalServerError().body("Error generating markdown report: " + e.getMessage());
        }
    }

    @PostMapping("/generate/json")
    public ResponseEntity<String> generateJsonReport(@RequestBody IncidentAnalysis analysis) {
        try {
            String jsonReport = reportGeneratorService.generateJsonReport(analysis);
            return ResponseEntity.ok(jsonReport);
        } catch (Exception e) {
            return ResponseEntity.internalServerError().body("Error generating JSON report: " + e.getMessage());
        }
    }

    @GetMapping("/health")
    public ResponseEntity<Map<String, String>> health() {
        Map<String, String> health = new HashMap<>();
        health.put("status", "healthy");
        health.put("service", "report-generator");
        return ResponseEntity.ok(health);
    }
}