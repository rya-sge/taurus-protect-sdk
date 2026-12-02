/**
 * Unit tests for ProtectClient.
 *
 * These tests verify:
 * - Client creation and configuration validation
 * - Lazy initialization of APIs and services
 * - Client lifecycle (open/close)
 * - TaurusNetwork namespace functionality
 * - Configuration accessors
 */

import * as fs from "fs";
import * as path from "path";

import { ProtectClient, ProtectClientConfig } from "../../../src/client";
import { ConfigurationError } from "../../../src/errors";

// A valid P-256 public key for testing (test key with no production value)
const TEST_SUPER_ADMIN_KEY_PEM = `-----BEGIN PUBLIC KEY-----
MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEM2NtzaFhm7xIR3OvWq5chW3/GEvW
L+3uqoE6lEJ13eWbulxsP/5h36VCqYDIGN/0wDeWwLYdpu5HhSXWhxCsCA==
-----END PUBLIC KEY-----`;

// Helper to create valid config
function createValidConfig(
  overrides?: Partial<ProtectClientConfig>
): ProtectClientConfig {
  return {
    host: "https://protect.example.com",
    apiKey: "test-api-key-12345",
    apiSecret: "aabbccdd11223344556677889900aabbccddeeff",
    superAdminKeysPem: [TEST_SUPER_ADMIN_KEY_PEM],
    ...overrides,
  };
}

describe("ProtectClient", () => {
  let client: ProtectClient;

  afterEach(() => {
    if (client && !client.isClosed) {
      client.close();
    }
  });

  // ===== Client Creation Tests =====

  describe("create", () => {
    describe("valid configuration", () => {
      it("should create client with valid configuration", () => {
        client = ProtectClient.create(createValidConfig());
        expect(client).toBeDefined();
        expect(client.isClosed).toBe(false);
      });

      it("should accept host with trailing slash", () => {
        client = ProtectClient.create(
          createValidConfig({ host: "https://example.com/" })
        );
        expect(client.host).toBe("https://example.com/");
      });

      it("should accept host with multiple trailing slashes", () => {
        client = ProtectClient.create(
          createValidConfig({ host: "https://example.com///" })
        );
        expect(client).toBeDefined();
      });

      it("should accept http URLs", () => {
        client = ProtectClient.create(
          createValidConfig({ host: "http://localhost:8080" })
        );
        expect(client.host).toBe("http://localhost:8080");
      });

      it("should accept URLs with ports", () => {
        client = ProtectClient.create(
          createValidConfig({ host: "https://protect.example.com:443" })
        );
        expect(client).toBeDefined();
      });

      it("should accept URLs with paths", () => {
        client = ProtectClient.create(
          createValidConfig({ host: "https://protect.example.com/api/v1" })
        );
        expect(client).toBeDefined();
      });

      it("should reject empty superAdminKeysPem array", () => {
        expect(() =>
          ProtectClient.create(
            createValidConfig({
              superAdminKeysPem: [],
            })
          )
        ).toThrow(ConfigurationError);
        expect(() =>
          ProtectClient.create(
            createValidConfig({
              superAdminKeysPem: [],
            })
          )
        ).toThrow("superAdminKeysPem is required");
      });

      it("should accept superAdminKeysPem with valid keys", () => {
        client = ProtectClient.create(
          createValidConfig({
            superAdminKeysPem: [TEST_SUPER_ADMIN_KEY_PEM],
          })
        );
        expect(client).toBeDefined();
      });

      it("should accept minValidSignatures configuration", () => {
        client = ProtectClient.create(
          createValidConfig({
            superAdminKeysPem: [TEST_SUPER_ADMIN_KEY_PEM, TEST_SUPER_ADMIN_KEY_PEM, TEST_SUPER_ADMIN_KEY_PEM],
            minValidSignatures: 3,
          })
        );
        expect(client.minValidSignatures).toBe(3);
      });

      it("should accept rulesCacheTtlMs configuration", () => {
        client = ProtectClient.create(
          createValidConfig({ rulesCacheTtlMs: 600000 })
        );
        expect(client.rulesCacheTtlMs).toBe(600000);
      });

      it("should accept timeout configuration", () => {
        client = ProtectClient.create(createValidConfig({ timeout: 60000 }));
        expect(client).toBeDefined();
      });

      it("should accept lowercase hex in apiSecret", () => {
        client = ProtectClient.create(
          createValidConfig({ apiSecret: "aabbccdd11223344" })
        );
        expect(client).toBeDefined();
      });

      it("should accept uppercase hex in apiSecret", () => {
        client = ProtectClient.create(
          createValidConfig({ apiSecret: "AABBCCDD11223344" })
        );
        expect(client).toBeDefined();
      });

      it("should accept mixed case hex in apiSecret", () => {
        client = ProtectClient.create(
          createValidConfig({ apiSecret: "AaBbCcDd11223344" })
        );
        expect(client).toBeDefined();
      });
    });

    describe("host validation", () => {
      it("should throw ConfigurationError when host is empty", () => {
        expect(() => ProtectClient.create(createValidConfig({ host: "" }))).toThrow(
          ConfigurationError
        );
      });

      it("should throw ConfigurationError when host is missing", () => {
        const config = {
          apiKey: "key",
          apiSecret: "aabbccdd",
        } as ProtectClientConfig;
        expect(() => ProtectClient.create(config)).toThrow(ConfigurationError);
      });

      it("should throw ConfigurationError when host URL is invalid", () => {
        expect(() =>
          ProtectClient.create(createValidConfig({ host: "not-a-valid-url" }))
        ).toThrow(ConfigurationError);
      });

      it("should throw ConfigurationError with message for invalid URL", () => {
        expect(() =>
          ProtectClient.create(createValidConfig({ host: "invalid" }))
        ).toThrow("Invalid host URL");
      });

      it("should throw ConfigurationError for whitespace-only host", () => {
        expect(() =>
          ProtectClient.create(createValidConfig({ host: "   " }))
        ).toThrow(ConfigurationError);
      });

      it("should throw ConfigurationError for host with only protocol", () => {
        expect(() =>
          ProtectClient.create(createValidConfig({ host: "https://" }))
        ).toThrow(ConfigurationError);
      });
    });

    describe("apiKey validation", () => {
      it("should throw ConfigurationError when apiKey is empty", () => {
        expect(() =>
          ProtectClient.create(createValidConfig({ apiKey: "" }))
        ).toThrow(ConfigurationError);
      });

      it("should throw ConfigurationError when apiKey is missing", () => {
        const config = {
          host: "https://example.com",
          apiSecret: "aabbccdd",
        } as ProtectClientConfig;
        expect(() => ProtectClient.create(config)).toThrow(ConfigurationError);
      });

      it("should throw ConfigurationError with message for empty apiKey", () => {
        expect(() =>
          ProtectClient.create(createValidConfig({ apiKey: "" }))
        ).toThrow("apiKey is required");
      });
    });

    describe("apiSecret validation", () => {
      it("should throw ConfigurationError when apiSecret is empty", () => {
        expect(() =>
          ProtectClient.create(createValidConfig({ apiSecret: "" }))
        ).toThrow(ConfigurationError);
      });

      it("should throw ConfigurationError when apiSecret is missing", () => {
        const config = {
          host: "https://example.com",
          apiKey: "key",
        } as ProtectClientConfig;
        expect(() => ProtectClient.create(config)).toThrow(ConfigurationError);
      });

      it("should throw ConfigurationError when apiSecret is not valid hex", () => {
        expect(() =>
          ProtectClient.create(createValidConfig({ apiSecret: "not-hex-string!" }))
        ).toThrow(ConfigurationError);
      });

      it("should throw ConfigurationError for apiSecret with spaces", () => {
        expect(() =>
          ProtectClient.create(createValidConfig({ apiSecret: "aa bb cc dd" }))
        ).toThrow(ConfigurationError);
      });

      it("should throw ConfigurationError for apiSecret with special characters", () => {
        expect(() =>
          ProtectClient.create(createValidConfig({ apiSecret: "aabbccdd!" }))
        ).toThrow(ConfigurationError);
      });

      it("should throw ConfigurationError with message for non-hex apiSecret", () => {
        expect(() =>
          ProtectClient.create(createValidConfig({ apiSecret: "xyz123" }))
        ).toThrow("apiSecret must be a valid hexadecimal string");
      });

      it("should throw ConfigurationError for apiSecret with only letters g-z", () => {
        expect(() =>
          ProtectClient.create(createValidConfig({ apiSecret: "ghijklmnop" }))
        ).toThrow(ConfigurationError);
      });
    });
  });

  // ===== Configuration Accessors Tests =====

  describe("configuration accessors", () => {
    describe("host", () => {
      it("should return configured host", () => {
        client = ProtectClient.create(createValidConfig());
        expect(client.host).toBe("https://protect.example.com");
      });

      it("should return host with path if provided", () => {
        client = ProtectClient.create(
          createValidConfig({ host: "https://protect.example.com/api" })
        );
        expect(client.host).toBe("https://protect.example.com/api");
      });
    });

    describe("superAdminKeysPem", () => {
      it("should return configured keys", () => {
        client = ProtectClient.create(createValidConfig());
        expect(client.superAdminKeysPem).toEqual([TEST_SUPER_ADMIN_KEY_PEM]);
      });

      it("should return all configured keys", () => {
        const keys = [TEST_SUPER_ADMIN_KEY_PEM, TEST_SUPER_ADMIN_KEY_PEM];
        client = ProtectClient.create(
          createValidConfig({ superAdminKeysPem: keys })
        );
        expect(client.superAdminKeysPem).toEqual(keys);
      });
    });

    describe("minValidSignatures", () => {
      it("should return configured minValidSignatures", () => {
        client = ProtectClient.create(
          createValidConfig({
            superAdminKeysPem: [TEST_SUPER_ADMIN_KEY_PEM, TEST_SUPER_ADMIN_KEY_PEM, TEST_SUPER_ADMIN_KEY_PEM],
            minValidSignatures: 3,
          })
        );
        expect(client.minValidSignatures).toBe(3);
      });

      it("should return default minValidSignatures when not set", () => {
        client = ProtectClient.create(createValidConfig());
        expect(client.minValidSignatures).toBe(1);
      });

      it("should throw when explicitly set to 0", () => {
        expect(() =>
          ProtectClient.create(
            createValidConfig({ minValidSignatures: 0 })
          )
        ).toThrow("minValidSignatures must be greater than 0 when specified");
      });
    });

    describe("rulesCacheTtlMs", () => {
      it("should return configured rulesCacheTtlMs", () => {
        client = ProtectClient.create(
          createValidConfig({ rulesCacheTtlMs: 600000 })
        );
        expect(client.rulesCacheTtlMs).toBe(600000);
      });

      it("should return default rulesCacheTtlMs when not set", () => {
        client = ProtectClient.create(createValidConfig());
        expect(client.rulesCacheTtlMs).toBe(300000);
      });

      it("should return 0 when explicitly set to 0", () => {
        client = ProtectClient.create(createValidConfig({ rulesCacheTtlMs: 0 }));
        expect(client.rulesCacheTtlMs).toBe(0);
      });
    });
  });

  // ===== Governance Bypass Tests =====

  // Governance rules are the tenant's security policy. The raw API returns an unverified
  // DTO on read and accepts an arbitrary base64 blob on write, so exposing it publicly
  // made the verification-mandatory invariant opt-out in this SDK alone (Go keeps its
  // generated client under `internal/`, unreachable by construction). Only the verified,
  // typed service path may be public.
  describe("governance low-level API is not publicly reachable", () => {
    let client: ProtectClient;

    beforeEach(() => {
      client = ProtectClient.create(createValidConfig());
    });

    afterEach(() => {
      client.close();
    });

    it("exposes no governanceRulesApi accessor anywhere on the client", () => {
      expect("governanceRulesApi" in client).toBe(false);
      expect(
        (client as unknown as Record<string, unknown>).governanceRulesApi
      ).toBeUndefined();
    });

    it("still exposes the verified governanceRules service", () => {
      expect(client.governanceRules).toBeDefined();
    });
  });

  // ===== Whitelisted Address Bypass Tests =====

  // A whitelisted address is the destination a transfer is allowed to reach, so every
  // read must run the 6-step verification against the SuperAdmin-signed rules container.
  // The raw AddressWhitelistingApi returns the unverified envelope straight off the wire —
  // attacker-controllable `address`/`label`/`memo` with no signature check — so it must
  // not be publicly reachable. Same shape as the governance hole above; Go hides its
  // generated client under `internal/`, Python under `_internal`, Java never exposes it.
  describe("whitelisted-address low-level API is not publicly reachable", () => {
    let client: ProtectClient;

    beforeEach(() => {
      client = ProtectClient.create(createValidConfig());
    });

    afterEach(() => {
      client.close();
    });

    it("exposes no addressWhitelistingApi accessor anywhere on the client", () => {
      expect("addressWhitelistingApi" in client).toBe(false);
      expect(
        (client as unknown as Record<string, unknown>).addressWhitelistingApi
      ).toBeUndefined();
    });

    it("still exposes the verified whitelistedAddresses service", () => {
      expect(client.whitelistedAddresses).toBeDefined();
    });
  });

  // The two blocks above hide the raw APIs on the client, but the package ships the whole
  // generated client under dist/internal/. Without an `exports` map, Node resolves
  // '@taurushq/protect-sdk/dist/internal/openapi/apis/GovernanceRulesApi' for any consumer,
  // and every verified service can be skipped. The map limits the package to its root.
  describe("package exports only its root entry point", () => {
    const readPackageJson = () =>
      JSON.parse(fs.readFileSync(path.join(__dirname, "../../../package.json"), "utf8"));

    it("declares no entry point besides '.' and './package.json'", () => {
      const pkg = readPackageJson();
      expect(Object.keys(pkg.exports ?? {}).sort()).toEqual([".", "./package.json"]);
    });

    it("points the root entry point at the built index, like main and types", () => {
      const pkg = readPackageJson();
      expect(pkg.exports["."]).toEqual({
        types: `./${pkg.types}`,
        default: `./${pkg.main}`,
      });
    });
  });

  // ===== Low-Level API Accessors Tests =====

  describe("low-level API accessors", () => {
    // Only endpoints no service wraps keep a raw accessor: there is no verified path beside
    // them to bypass. Every other generated API is private (ProtectClient.raw).
    const rawApiGetters = [
      "authenticationApi",
      "authenticationHMACApi",
      "authenticationOIDCApi",
      "authenticationSAMLApi",
      "requestsADAApi",
      "requestsALGOApi",
      "requestsContractsApi",
      "requestsCosmosApi",
      "requestsDOTApi",
      "requestsFTMApi",
      "requestsHederaApi",
      "requestsICPApi",
      "requestsMinaApi",
      "requestsNEARApi",
      "requestsSOLApi",
      "requestsXLMApi",
      "requestsXTZApi",
      "scimApi",
      "stewardApi",
    ];

    // Removed 2026-12-02: each has a service beside it that maps and, on the security
    // paths, verifies, and a raw call skips both. Removed rather than made `private`,
    // because `private` is erased at runtime.
    const sealedApiGetters = [
      "actionsApi",
      "addressesApi",
      "airGapApi",
      "assetV2Api",
      "assetsApi",
      "auditApi",
      "balancesApi",
      "blockchainApi",
      "businessRulesApi",
      "changesApi",
      "configApi",
      "contractWhitelistingApi",
      "currenciesApi",
      "earnApi",
      "exchangeApi",
      "feeApi",
      "feePayersApi",
      "fiatApi",
      "groupsApi",
      "healthApi",
      "jobsApi",
      "multiFactorSignatureApi",
      "pricesApi",
      "requestsApi",
      "reservationsApi",
      "restrictedVisibilityGroupsApi",
      "scoresApi",
      "stakingApi",
      "statisticsApi",
      "tagsApi",
      "tokenMetadataApi",
      "transactionsApi",
      "userDeviceApi",
      "usersApi",
      "walletsApi",
      "webhookCallsApi",
      "webhooksApi",
    ];

    const sealedTaurusNetworkApiGetters = [
      "lendingApi",
      "participantApi",
      "pledgeApi",
      "settlementApi",
      "sharedAddressAssetApi",
    ];

    let client: ProtectClient;

    beforeEach(() => {
      client = ProtectClient.create(createValidConfig());
    });

    test.each(rawApiGetters)(
      "%s should be lazily initialized and return same instance",
      (apiName) => {
        const api1 = (client as unknown as Record<string, unknown>)[apiName];
        expect(api1).toBeDefined();
        const api2 = (client as unknown as Record<string, unknown>)[apiName];
        expect(api2).toBe(api1); // Same instance
      }
    );

    test.each(rawApiGetters)("%s should throw after client closed", (apiName) => {
      client.close();
      expect(() => (client as unknown as Record<string, unknown>)[apiName]).toThrow(
        ConfigurationError
      );
    });

    test.each(sealedApiGetters)("%s is not reachable on the client", (apiName) => {
      expect(apiName in client).toBe(false);
      expect((client as unknown as Record<string, unknown>)[apiName]).toBeUndefined();
    });

    test.each(sealedTaurusNetworkApiGetters)(
      "taurusNetwork.%s is not reachable",
      (apiName) => {
        expect(apiName in client.taurusNetwork).toBe(false);
        expect(
          (client.taurusNetwork as unknown as Record<string, unknown>)[apiName]
        ).toBeUndefined();
      }
    );

    // The guard against a getter coming back under any name: the only *Api members left
    // on either class are the raw accessors above.
    it("exposes no other *Api member on ProtectClient or the Taurus-NETWORK namespace", () => {
      const apiMembers = (o: object): string[] =>
        Object.getOwnPropertyNames(Object.getPrototypeOf(o))
          .filter((n) => n.endsWith("Api"))
          .sort();
      expect(apiMembers(client)).toEqual([...rawApiGetters].sort());
      expect(apiMembers(client.taurusNetwork)).toEqual([]);
    });
  });

  // ===== High-Level Service Accessors Tests =====

  describe("high-level service accessors", () => {
    // List of service getters actually implemented on ProtectClient
    const serviceGetters = [
      "wallets",
      "addresses",
      "requests",
      "transactions",
      "balances",
      "currencies",
      "health",
      "jobs",
      "users",
      "groups",
      "visibilityGroups",
      "tags",
      "webhooks",
      "audits",
      "governanceRules",
      "whitelistedAddresses",
      "whitelistedAssets",
      "statistics",
      "configService",
      "assets",
      "prices",
      "fees",
      "feePayers",
      "exchanges",
      "airGap",
      "tokenMetadata",
      "earn",
    ];

    beforeEach(() => {
      client = ProtectClient.create(createValidConfig());
    });

    test.each(serviceGetters)(
      "%s should be lazily initialized and return same instance",
      (serviceName) => {
        const svc1 = (client as unknown as Record<string, unknown>)[serviceName];
        expect(svc1).toBeDefined();
        const svc2 = (client as unknown as Record<string, unknown>)[serviceName];
        expect(svc2).toBe(svc1); // Same instance
      }
    );

    test.each(serviceGetters)(
      "%s should throw after client closed",
      (serviceName) => {
        client.close();
        expect(
          () => (client as unknown as Record<string, unknown>)[serviceName]
        ).toThrow(ConfigurationError);
      }
    );

    it("should have the expected number of service getters", () => {
      // Note: staking is only exposed as stakingApi, not as high-level service
      expect(serviceGetters.length).toBe(27);
    });
  });

  // ===== TaurusNetwork Namespace Tests =====

  describe("taurusNetwork namespace", () => {
    beforeEach(() => {
      client = ProtectClient.create(createValidConfig());
    });

    describe("namespace access", () => {
      it("should return TaurusNetworkNamespace", () => {
        expect(client.taurusNetwork).toBeDefined();
      });

      it("should return same TaurusNetworkNamespace instance", () => {
        const tn1 = client.taurusNetwork;
        const tn2 = client.taurusNetwork;
        expect(tn2).toBe(tn1);
      });

      it("should throw after client closed", () => {
        client.close();
        expect(() => client.taurusNetwork).toThrow(ConfigurationError);
      });

      it("should throw with descriptive message after client closed", () => {
        client.close();
        expect(() => client.taurusNetwork).toThrow("Client has been closed");
      });
    });

  });

  // ===== Client Lifecycle Tests =====

  describe("client lifecycle", () => {
    describe("isClosed property", () => {
      it("should have isClosed = false initially", () => {
        client = ProtectClient.create(createValidConfig());
        expect(client.isClosed).toBe(false);
      });

      it("should set isClosed = true after close()", () => {
        client = ProtectClient.create(createValidConfig());
        client.close();
        expect(client.isClosed).toBe(true);
      });
    });

    describe("close method", () => {
      it("should be idempotent (multiple close calls safe)", () => {
        client = ProtectClient.create(createValidConfig());
        expect(() => {
          client.close();
          client.close();
          client.close();
        }).not.toThrow();
        expect(client.isClosed).toBe(true);
      });

      it("should clear cached API instances on close", () => {
        client = ProtectClient.create(createValidConfig());
        const api = client.stewardApi; // Initialize
        expect(api).toBeDefined();
        client.close();
        expect(() => client.stewardApi).toThrow(ConfigurationError);
      });

      it("should clear cached service instances on close", () => {
        client = ProtectClient.create(createValidConfig());
        const svc = client.wallets; // Initialize
        expect(svc).toBeDefined();
        client.close();
        expect(() => client.wallets).toThrow(ConfigurationError);
      });

      it("should clear TaurusNetwork namespace on close", () => {
        client = ProtectClient.create(createValidConfig());
        const tn = client.taurusNetwork; // Initialize
        expect(tn).toBeDefined();
        client.close();
        expect(() => client.taurusNetwork).toThrow(ConfigurationError);
      });

      it("should clear TaurusNetwork services after close", () => {
        client = ProtectClient.create(createValidConfig());
        const tn = client.taurusNetwork;
        const svc = tn.lending; // Initialize
        expect(svc).toBeDefined();
        client.close();
        expect(() => tn.lending).toThrow(ConfigurationError);
      });
    });

    describe("access after close", () => {
      it("should throw ConfigurationError when accessing APIs after close", () => {
        client = ProtectClient.create(createValidConfig());
        client.close();
        expect(() => client.stewardApi).toThrow(ConfigurationError);
      });

      it("should throw ConfigurationError when accessing services after close", () => {
        client = ProtectClient.create(createValidConfig());
        client.close();
        expect(() => client.wallets).toThrow(ConfigurationError);
      });

      it("should throw ConfigurationError when accessing taurusNetwork after close", () => {
        client = ProtectClient.create(createValidConfig());
        client.close();
        expect(() => client.taurusNetwork).toThrow(ConfigurationError);
      });

      it("should throw with descriptive error message when accessing after close", () => {
        client = ProtectClient.create(createValidConfig());
        client.close();
        expect(() => client.stewardApi).toThrow("Client has been closed");
      });
    });
  });

  // ===== ensureOpen Behavior Tests =====

  describe("ensureOpen behavior", () => {
    beforeEach(() => {
      client = ProtectClient.create(createValidConfig());
    });

    it("should allow API access on open client", () => {
      expect(() => client.stewardApi).not.toThrow();
    });

    it("should allow service access on open client", () => {
      expect(() => client.wallets).not.toThrow();
    });

    it("should allow taurusNetwork access on open client", () => {
      expect(() => client.taurusNetwork).not.toThrow();
    });

    it("should allow multiple API accesses on open client", () => {
      expect(() => {
        client.stewardApi;
        client.scimApi;
        client.authenticationApi;
      }).not.toThrow();
    });

    it("should allow multiple service accesses on open client", () => {
      expect(() => {
        client.wallets;
        client.addresses;
        client.requests;
      }).not.toThrow();
    });
  });

  // ===== Middleware Configuration Tests =====

  describe("middleware configuration", () => {
    it("should accept empty middleware array", () => {
      client = ProtectClient.create(createValidConfig({ middleware: [] }));
      expect(client).toBeDefined();
    });

    it("should accept custom middleware", () => {
      const customMiddleware = {
        pre: async (context: { init: RequestInit; url: string }) => context,
        post: async (context: { init: RequestInit; url: string; response: Response }) => context.response,
      };
      client = ProtectClient.create(
        createValidConfig({ middleware: [customMiddleware] })
      );
      expect(client).toBeDefined();
    });
  });

  // ===== API Instance Type Tests =====

  describe("API instance types", () => {
    beforeEach(() => {
      client = ProtectClient.create(createValidConfig());
    });

    // Only the raw accessors for endpoints no service wraps remain public.
    it("should return StewardApi instance with expected methods", () => {
      expect(typeof client.stewardApi.stewardServiceCreateApiKey).toBe("function");
    });

    it("should return SCIMApi instance with expected methods", () => {
      expect(typeof client.scimApi.scimServiceGetScimServiceProviderConfig).toBe("function");
    });

    it("should return AuthenticationApi instance with expected methods", () => {
      expect(typeof client.authenticationApi.authenticationServiceStartLogin).toBe("function");
    });

    it("should return RequestsSOLApi instance with expected methods", () => {
      expect(typeof client.requestsSOLApi.requestServiceCreateOutgoingSOLDeactivateRequest).toBe(
        "function"
      );
    });
  });

  // ===== Service Instance Type Tests =====

  describe("service instance types", () => {
    beforeEach(() => {
      client = ProtectClient.create(createValidConfig());
    });

    it("should return WalletService instance with expected methods", () => {
      const svc = client.wallets;
      expect(typeof svc.list).toBe("function");
      expect(typeof svc.get).toBe("function");
    });

    it("should return AddressService instance with expected methods", () => {
      const svc = client.addresses;
      expect(typeof svc.list).toBe("function");
      expect(typeof svc.get).toBe("function");
    });

    it("should return RequestService instance with expected methods", () => {
      const svc = client.requests;
      expect(typeof svc.list).toBe("function");
      expect(typeof svc.get).toBe("function");
      expect(typeof svc.approveRequest).toBe("function");
      expect(typeof svc.rejectRequest).toBe("function");
    });

    it("should return TransactionService instance with expected methods", () => {
      const svc = client.transactions;
      expect(typeof svc.list).toBe("function");
      expect(typeof svc.get).toBe("function");
    });

    it("should return HealthService instance with expected methods", () => {
      const svc = client.health;
      expect(typeof svc.check).toBe("function");
    });

    it("should return GovernanceRuleService instance with expected methods", () => {
      const svc = client.governanceRules;
      // Named getRules/getRulesById/getRulesProposal/getRulesHistory to match Java, Go
      // and Python; this SDK used the bare get/getById/getProposal/getHistory.
      expect(typeof svc.getRules).toBe("function");
      expect(typeof svc.getRulesById).toBe("function");
      expect(typeof svc.getRulesProposal).toBe("function");
      expect(typeof svc.getRulesHistory).toBe("function");
      expect(typeof svc.getPublicKeys).toBe("function");
    });
  });

  // ===== Multiple Client Instances Tests =====

  describe("multiple client instances", () => {
    let client2: ProtectClient;

    afterEach(() => {
      if (client2 && !client2.isClosed) {
        client2.close();
      }
    });

    it("should create independent client instances", () => {
      client = ProtectClient.create(createValidConfig());
      client2 = ProtectClient.create(
        createValidConfig({ host: "https://other.example.com" })
      );

      expect(client.host).toBe("https://protect.example.com");
      expect(client2.host).toBe("https://other.example.com");
    });

    it("should have independent lifecycle", () => {
      client = ProtectClient.create(createValidConfig());
      client2 = ProtectClient.create(createValidConfig());

      client.close();

      expect(client.isClosed).toBe(true);
      expect(client2.isClosed).toBe(false);
    });

    it("should have independent API instances", () => {
      client = ProtectClient.create(createValidConfig());
      client2 = ProtectClient.create(createValidConfig());

      const api1 = client.stewardApi;
      const api2 = client2.stewardApi;

      expect(api1).not.toBe(api2);
    });

    it("should have independent service instances", () => {
      client = ProtectClient.create(createValidConfig());
      client2 = ProtectClient.create(createValidConfig());

      const svc1 = client.wallets;
      const svc2 = client2.wallets;

      expect(svc1).not.toBe(svc2);
    });
  });

  // ===== Edge Cases Tests =====

  describe("edge cases", () => {
    it("should handle very long apiKey", () => {
      const longKey = "a".repeat(1000);
      client = ProtectClient.create(createValidConfig({ apiKey: longKey }));
      expect(client).toBeDefined();
    });

    it("should handle very long apiSecret (valid hex)", () => {
      const longSecret = "a".repeat(1000);
      client = ProtectClient.create(createValidConfig({ apiSecret: longSecret }));
      expect(client).toBeDefined();
    });

    it("should handle apiSecret with only digits", () => {
      client = ProtectClient.create(
        createValidConfig({ apiSecret: "1234567890" })
      );
      expect(client).toBeDefined();
    });

    // A threshold no key set can satisfy is a configuration error, not a large
     // value to accept: such a client verifies nothing and fails at every call.
    it("rejects a minValidSignatures larger than the configured key count", () => {
      expect(() =>
        ProtectClient.create(createValidConfig({ minValidSignatures: 1000000 }))
      ).toThrow(/cannot exceed number of SuperAdmin keys/);
    });

    it("should handle rulesCacheTtlMs of large value", () => {
      client = ProtectClient.create(
        createValidConfig({ rulesCacheTtlMs: 999999999 })
      );
      expect(client.rulesCacheTtlMs).toBe(999999999);
    });
  });

  // ===== Address Service Rules Cache Tests =====

  describe("addresses service with mandatory rules cache", () => {
    it("should create AddressService with rules cache when superAdminKeysPem provided", () => {
      client = ProtectClient.create(
        createValidConfig({
          superAdminKeysPem: [TEST_SUPER_ADMIN_KEY_PEM],
        })
      );
      const svc = client.addresses;
      expect(svc).toBeDefined();
    });

    it("should throw ConfigurationError when creating client without superAdminKeysPem", () => {
      expect(
        () => ProtectClient.create(createValidConfig({ superAdminKeysPem: undefined }))
      ).toThrow(ConfigurationError);
      expect(
        () => ProtectClient.create(createValidConfig({ superAdminKeysPem: [] }))
      ).toThrow(ConfigurationError);
    });
  });
});
