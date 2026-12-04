/**
 * The request-list verification contract shared by the four SDKs: a row whose metadata fails
 * verification is excluded AND named on the result with a reason (it used to be only logged,
 * which no caller can read); rows returned with none surviving is an IntegrityError, never a
 * confident empty page.
 */

import { existsSync, readFileSync } from "fs";
import * as path from "path";

import { IntegrityError } from "../../../src/errors";
import { RequestsApi } from "../../../src/internal/openapi/apis";
import { RequestService } from "../../../src/services/request-service";
import { RecordingTransport } from "../pagination/harness";

interface Page {
  description: string;
  rows: unknown[];
  expect: { kept: string[]; excluded: string[]; error: boolean };
}

const VECTORS_PATH = path.resolve(__dirname, "../../../../scripts/resources/request-list-exclusion-vectors.json");

// Read inside it(): a throw while collecting becomes "Test suite failed to run" and drops the count.
function loadPages(): Page[] {
  if (!existsSync(VECTORS_PATH)) {
    throw new Error(`shared request-list exclusion vectors missing: ${VECTORS_PATH}`);
  }
  const doc = JSON.parse(readFileSync(VECTORS_PATH, "utf-8")) as { counts: { pages: number }; pages: Page[] };
  expect(doc.counts).toEqual({ pages: 7 });
  expect(doc.pages).toHaveLength(7);
  return doc.pages;
}

describe("request-list exclusion vectors", () => {
  for (const method of ["list", "listForApproval"] as const) {
    it(`${method} follows the shared contract on every page`, async () => {
      for (const page of loadPages()) {
        const transport = new RecordingTransport({ result: page.rows });
        const service = new RequestService(new RequestsApi(transport.configuration));
        jest.spyOn(console, "warn").mockImplementation(() => undefined);

        if (page.expect.error) {
          let thrown: unknown;
          try {
            await service[method]();
          } catch (e) {
            thrown = e;
          }
          // A tuple, so a failure names the vector (Jest has no per-assertion message).
          expect([page.description, thrown instanceof IntegrityError]).toEqual([page.description, true]);
          continue;
        }

        const result = await service[method]();
        expect([page.description, result.requests.map((r) => String(r.id))]).toEqual([
          page.description,
          page.expect.kept,
        ]);
        expect([page.description, result.excludedUnverified.map((x) => x.id)]).toEqual([
          page.description,
          page.expect.excluded,
        ]);
        expect([page.description, result.excludedUnverified.every((x) => x.reason.length > 0)]).toEqual([
          page.description,
          true,
        ]);
      }
    });
  }
});
