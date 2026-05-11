package com.ghosttrace.report.service;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

@Service
public class S3StorageService {

    private final S3Client s3Client;

    @Value("${s3.bucket.name}")
    private String bucketName;

    @Value("${s3.reports.prefix}")
    private String reportsPrefix;

    public S3StorageService(S3Client s3Client) {
        this.s3Client = s3Client;
    }

    public String storeMarkdownReport(String incidentId, String markdownContent) {
        String key = reportsPrefix + incidentId + ".md";
        String contentType = "text/markdown";

        PutObjectRequest putRequest = PutObjectRequest.builder()
                .bucket(bucketName)
                .key(key)
                .contentType(contentType)
                .build();

        s3Client.putObject(putRequest, RequestBody.fromString(markdownContent));

        return String.format("s3://%s/%s", bucketName, key);
    }

    public String storeJsonReport(String incidentId, String jsonContent) {
        String key = reportsPrefix + incidentId + ".json";
        String contentType = "application/json";

        PutObjectRequest putRequest = PutObjectRequest.builder()
                .bucket(bucketName)
                .key(key)
                .contentType(contentType)
                .build();

        s3Client.putObject(putRequest, RequestBody.fromString(jsonContent));

        return String.format("s3://%s/%s", bucketName, key);
    }

    public String generateReportFilename(String incidentId, String extension) {
        String timestamp = LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMdd_HHmmss"));
        return String.format("%s_%s.%s", incidentId, timestamp, extension);
    }
}