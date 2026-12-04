package com.taurushq.sdk.protect.client.helper;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.taurushq.sdk.protect.client.testutil.SharedVectors;
import org.junit.jupiter.api.DynamicTest;
import org.junit.jupiter.api.TestFactory;

import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

/**
 * The strict base64 contract shared by the four SDKs: padding required, only CR and LF may
 * wrap lines, every other character outside the standard alphabet rejected (Go's
 * {@code base64.StdEncoding}). This decoder decides what bytes a governance signature covers,
 * so what a string MEANS must agree byte-for-byte across the SDKs. Until 2026-12-02 this one
 * also accepted unpadded input and stripped spaces and tabs.
 */
class StrictBase64VectorsTest {

    private static final String FILE = "strict-base64-vectors.json";

    @TestFactory
    List<DynamicTest> theSharedContract() {
        JsonObject doc = SharedVectors.load(FILE, "accept", 10, "reject", 20);
        List<DynamicTest> tests = new ArrayList<>();
        for (JsonElement e : doc.getAsJsonArray("accept")) {
            JsonObject v = e.getAsJsonObject();
            final String input = v.get("input").getAsString();
            final byte[] expected = hex(v.get("decoded_hex").getAsString());
            tests.add(DynamicTest.dynamicTest("accepts " + v.get("name").getAsString(),
                    () -> assertArrayEquals(expected, StrictBase64.decode(input))));
        }
        for (JsonElement e : doc.getAsJsonArray("reject")) {
            JsonObject v = e.getAsJsonObject();
            final String input = v.get("input").getAsString();
            tests.add(DynamicTest.dynamicTest("rejects " + v.get("name").getAsString(),
                    () -> assertThrows(IllegalArgumentException.class, () -> StrictBase64.decode(input))));
        }
        return tests;
    }

    private static byte[] hex(final String s) {
        byte[] out = new byte[s.length() / 2];
        for (int i = 0; i < out.length; i++) {
            out[i] = (byte) Integer.parseInt(s.substring(2 * i, 2 * i + 2), 16);
        }
        return out;
    }
}
