package com.taurushq.sdk.protect.client.model;

/**
 * A request dropped from a list because its metadata failed integrity verification, and why.
 * Same {@code {id, reason}} shape as the whitelist exclusions, in all four SDKs.
 *
 * @see RequestResult#getExcludedUnverified()
 */
public final class ExcludedRequest {

    private final String id;
    private final String reason;

    /**
     * Constructs an exclusion record.
     *
     * @param id     the request ID, or null when the row carried none
     * @param reason why verification failed; a hash mismatch names both hashes
     */
    public ExcludedRequest(final String id, final String reason) {
        this.id = id;
        this.reason = reason;
    }

    /**
     * Returns the request ID, or null when the row carried none.
     *
     * @return the ID
     */
    public String getId() {
        return id;
    }

    /**
     * Returns why verification failed.
     *
     * @return the failure reason
     */
    public String getReason() {
        return reason;
    }

    @Override
    public String toString() {
        return "ExcludedRequest{id=" + id + ", reason=" + reason + "}";
    }
}
