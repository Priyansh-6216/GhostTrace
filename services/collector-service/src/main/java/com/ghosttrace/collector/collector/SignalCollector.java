package com.ghosttrace.collector.collector;

import reactor.core.publisher.Mono;

import java.time.Instant;

public interface SignalCollector<T> {

    /**
     * Collect signals for a specific incident within a time window
     * @param incidentId The incident identifier
     * @param startTime Start of the collection window
     * @param endTime End of the collection window
     * @return Mono containing the collected signals
     */
    Mono<T> collect(String incidentId, Instant startTime, Instant endTime);

    /**
     * Get the type of signals this collector handles
     * @return Signal type name
     */
    String getSignalType();
}