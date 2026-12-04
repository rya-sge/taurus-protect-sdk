package com.taurushq.sdk.protect.client.model;

import org.apache.commons.lang3.builder.ToStringBuilder;

import java.util.Collections;
import java.util.List;

/**
 * Result of a request query with cursor-based pagination.
 * <p>
 * Contains a page of transaction requests and cursor information for fetching
 * additional pages: pass {@code getPage().getNextCursor()} back while
 * {@code getPage().hasMore()} is true.
 *
 * @see Request
 */
public class RequestResult extends CursorPagedResult {

    private List<Request> requests;
    private List<ExcludedRequest> excludedUnverified = Collections.emptyList();

    @Override
    public String toString() {
        return ToStringBuilder.reflectionToString(this);
    }

    /**
     * Gets the requests of this page.
     *
     * @return the requests
     */
    public List<Request> getRequests() {
        return requests;
    }

    /**
     * Sets the requests of this page.
     *
     * @param requests the requests
     */
    public void setRequests(final List<Request> requests) {
        this.requests = requests;
    }

    /**
     * Gets the requests dropped from {@link #getRequests()} because their metadata failed
     * integrity verification, each with the reason. A shortened page must never pass for a
     * complete one, so the omission is reported here rather than only logged.
     *
     * @return the exclusions, empty when every row verified
     */
    public List<ExcludedRequest> getExcludedUnverified() {
        return excludedUnverified;
    }

    /**
     * Sets the exclusions.
     *
     * @param excludedUnverified the exclusions
     */
    public void setExcludedUnverified(final List<ExcludedRequest> excludedUnverified) {
        this.excludedUnverified = excludedUnverified == null
                ? Collections.<ExcludedRequest>emptyList()
                : Collections.unmodifiableList(excludedUnverified);
    }
}
