package com.taurushq.sdk.protect.client.service;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Finds the ids an id-filtered re-read reply returns more than once.
 *
 * <p>Each id is requested once, so a reply naming one twice contradicts itself, and none of its
 * copies is used: keeping the last one would let the order of the server's rows decide which row
 * is believed. The four SDKs report such an id with {@link #reason(String)} (TypeScript's
 * {@code verifyRowsById}); {@code scripts/resources/asset-holder-vectors.json} pins it.
 */
final class RepeatedIds {

    private RepeatedIds() {
    }

    /**
     * Returns the ids that occur more than once.
     *
     * @param ids the ids of one reply's rows, in reply order
     * @return the repeated ids, empty when there are none
     */
    static Set<String> of(final List<String> ids) {
        Set<String> seen = new HashSet<>();
        Set<String> repeated = new HashSet<>();
        for (String id : ids) {
            if (!seen.add(id)) {
                repeated.add(id);
            }
        }
        return repeated;
    }

    /**
     * The failure reported for an id a re-read reply returned more than once.
     *
     * @param id the repeated id
     * @return the reason
     */
    static String reason(final String id) {
        return "row " + id + " was returned more than once";
    }
}
