/**
 * Integration tests for Blockchain API.
 *
 * These tests require a live API connection. Configure via environment variables
 * or hard-coded defaults in helpers.ts.
 *
 * Read through the BlockchainService (client.blockchains). The raw BlockchainApi
 * is no longer public; this test used to read its reply's `result`, a field the
 * reply does not have (it is `blockchains`), so it always saw an empty list.
 */

import { skipIfNotIntegration, getTestClient } from "./helpers";

describe("Integration: Blockchain", () => {
  beforeEach(() => {
    try {
      skipIfNotIntegration();
    } catch (e) {
      if (e instanceof Error && e.message === "SKIP_INTEGRATION") {
        return;
      }
      throw e;
    }
  });

  it("should list blockchains", async () => {
    try {
      skipIfNotIntegration();
    } catch (e) {
      if (e instanceof Error && e.message === "SKIP_INTEGRATION") {
        return;
      }
      throw e;
    }

    const client = getTestClient();
    try {
      const blockchains = await client.blockchains.list();

      console.log(`Found ${blockchains.length} blockchains`);

      for (const blockchain of blockchains.slice(0, 10)) {
        console.log(
          `  Blockchain: ${blockchain.name} (${blockchain.symbol}), Network: ${blockchain.network}`
        );
      }

      if (blockchains.length > 10) {
        console.log(`  ... and ${blockchains.length - 10} more`);
      }

      expect(Array.isArray(blockchains)).toBe(true);
    } finally {
      client.close();
    }
  });

  it("should get blockchain by symbol and network", async () => {
    try {
      skipIfNotIntegration();
    } catch (e) {
      if (e instanceof Error && e.message === "SKIP_INTEGRATION") {
        return;
      }
      throw e;
    }

    const client = getTestClient();
    try {
      // First, get the list to find a valid blockchain
      const blockchains = await client.blockchains.list();

      if (blockchains.length === 0) {
        console.log("No blockchains available for testing");
        return;
      }

      const first = blockchains[0];
      if (!first.symbol || !first.network) {
        console.log("Blockchain missing symbol or network");
        return;
      }

      const blockchain = await client.blockchains.get(first.symbol, first.network);

      console.log("Blockchain details:");
      console.log(`  Symbol: ${blockchain?.symbol}`);
      console.log(`  Name: ${blockchain?.name}`);
      console.log(`  Network: ${blockchain?.network}`);

      expect(blockchain).toBeDefined();
    } finally {
      client.close();
    }
  });
});
