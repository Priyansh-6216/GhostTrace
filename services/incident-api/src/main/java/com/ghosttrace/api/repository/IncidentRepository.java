package com.ghosttrace.api.repository;

import com.ghosttrace.api.model.Incident;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface IncidentRepository extends JpaRepository<Incident, Long> {

    Optional<Incident> findByIncidentId(String incidentId);

    List<Incident> findByServiceName(String serviceName);

    List<Incident> findByStatus(Incident.IncidentStatus status);
}