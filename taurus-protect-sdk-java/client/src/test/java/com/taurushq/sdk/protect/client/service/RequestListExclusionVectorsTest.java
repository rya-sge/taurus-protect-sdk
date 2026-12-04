package com.taurushq.sdk.protect.client.service;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.taurushq.sdk.protect.client.mapper.ApiExceptionMapper;
import com.taurushq.sdk.protect.client.model.ExcludedRequest;
import com.taurushq.sdk.protect.client.model.IntegrityException;
import com.taurushq.sdk.protect.client.model.Request;
import com.taurushq.sdk.protect.client.model.RequestResult;
import com.taurushq.sdk.protect.client.testutil.SharedVectors;
import com.taurushq.sdk.protect.client.testutil.StubTransport;
import org.junit.jupiter.api.DynamicTest;
import org.junit.jupiter.api.TestFactory;

import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;

/**
 * The request-list verification contract shared by the four SDKs: a row whose metadata fails
 * verification is excluded AND named on the result with a reason (it used to be only logged,
 * which no caller can read); rows returned with none surviving is an {@link IntegrityException},
 * never a confident empty page.
 */
class RequestListExclusionVectorsTest {

    private static final String FILE = "request-list-exclusion-vectors.json";

    private interface ListCall {
        RequestResult call(RequestService service) throws Exception;
    }

    @TestFactory
    List<DynamicTest> theSharedContract() {
        JsonObject doc = SharedVectors.load(FILE, "pages", 7);
        List<DynamicTest> tests = new ArrayList<>();
        for (JsonElement e : doc.getAsJsonArray("pages")) {
            final JsonObject page = e.getAsJsonObject();
            final String reply = "{\"result\":" + page.getAsJsonArray("rows") + "}";
            final JsonObject expect = page.getAsJsonObject("expect");
            final String name = page.get("description").getAsString();
            tests.add(DynamicTest.dynamicTest("getRequests: " + name,
                    () -> check(reply, expect, s -> s.getRequests(null, null, null, null, 20, null))));
            tests.add(DynamicTest.dynamicTest("getRequestsForApproval: " + name,
                    () -> check(reply, expect, s -> s.getRequestsForApproval(20, null))));
        }
        return tests;
    }

    private static void check(final String reply, final JsonObject expect, final ListCall list) throws Exception {
        StubTransport stub = StubTransport.replying(reply);
        RequestService service = new RequestService(stub.client(), new ApiExceptionMapper());
        if (expect.get("error").getAsBoolean()) {
            assertThrows(IntegrityException.class, () -> list.call(service));
            return;
        }
        RequestResult result = list.call(service);
        List<String> kept = new ArrayList<>();
        for (Request r : result.getRequests()) {
            kept.add(String.valueOf(r.getId()));
        }
        List<String> excluded = new ArrayList<>();
        for (ExcludedRequest x : result.getExcludedUnverified()) {
            assertFalse(x.getReason() == null || x.getReason().isEmpty(), "exclusion " + x.getId() + " has no reason");
            excluded.add(x.getId());
        }
        assertEquals(strings(expect.getAsJsonArray("kept")), kept);
        assertEquals(strings(expect.getAsJsonArray("excluded")), excluded);
    }

    private static List<String> strings(final JsonArray array) {
        List<String> out = new ArrayList<>();
        for (JsonElement e : array) {
            out.add(e.getAsString());
        }
        return out;
    }
}
