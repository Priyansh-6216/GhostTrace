package com.ghosttrace.api.service;

import com.ghosttrace.api.dto.IncidentTriggerRequest;
import com.ghosttrace.api.model.Incident;
import com.ghosttrace.api.repository.IncidentRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Service
public class IncidentService {

    @Autowired
    private IncidentRepository incidentRepository;

    public Incident createIncident(IncidentTriggerRequest request) {
        Incident incident = new Incident();
        incident.setIncidentId(generateIncidentId());
        incident.setServiceName(request.getServiceName());
        incident.setEnvironment(request.getEnvironment());
        incident.setTriggerType(request.getTriggerType());
        incident.setStartedAt(request.getStartedAt());
        incident.setSeverity(request.getSeverity());
        incident.setMetrics(request.getMetrics());
        incident.setStatus(Incident.IncidentStatus.ACTIVE);

        return incidentRepository.save(incident);
    }

    public Optional<Incident> getIncidentById(String incidentId) {
        return incidentRepository.findByIncidentId(incidentId);
    }

    public List<Incident> getAllIncidents() {
        return incidentRepository.findAll();
    }

    public Optional<Incident> updateIncidentAnalysis(String incidentId, Object analysis) {
        Optional<Incident> incidentOpt = incidentRepository.findByIncidentId(incidentId);
        if (incidentOpt.isPresent()) {
            Incident incident = incidentOpt.get();
            incident.setAnalysis((java.util.Map<String, Object>) analysis);
            return Optional.of(incidentRepository.save(incident));
        }
        return Optional.empty();
    }

    public Optional<Incident> updateIncidentReportUrl(String incidentId, String reportUrl) {
        Optional<Incident> incidentOpt = incidentRepository.findByIncidentId(incidentId);
        if (incidentOpt.isPresent()) {
            Incident incident = incidentOpt.get();
            incident.setReportUrl(reportUrl);
            return Optional.of(incidentRepository.save(incident));
        }
        return Optional.empty();
    }

    public Optional<Incident> resolveIncident(String incidentId) {
        Optional<Incident> incidentOpt = incidentRepository.findByIncidentId(incidentId);
        if (incidentOpt.isPresent()) {
            Incident incident = incidentOpt.get();
            incident.setStatus(Incident.IncidentStatus.RESOLVED);
            return Optional.of(incidentRepository.save(incident));
        }
        return Optional.empty();
    }

    private String generateIncidentId() {
        return "INC-" + UUID.randomUUID().toString().substring(0, 8).toUpperCase();
    }
}