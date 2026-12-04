/**
 * Main client for the Taurus-PROTECT API.
 *
 * This is the primary entry point for using the SDK. The client provides
 * lazy-initialized access to all API classes.
 *
 * @example
 * ```typescript
 * const client = ProtectClient.create({
 *   host: 'https://your-protect-instance.example.com',
 *   credentials: Credentials.apiKey('your-api-key', 'your-hex-encoded-secret'),
 *   superAdminKeysPem: ['-----BEGIN PUBLIC KEY-----...'],
 * });
 *
 * // Use the services; they map, and verify where the data is signed
 * const wallets = await client.wallets.list();
 * const addresses = await client.addresses.list(walletId);
 *
 * // Clean up when done
 * client.close();
 * ```
 */

import { Configuration, type Middleware } from "./internal/openapi/runtime";
import {
  ActionsApi,
  AddressWhitelistingApi,
  AddressesApi,
  AirGapApi,
  AssetV2Api,
  AssetsApi,
  AuditApi,
  AuthenticationApi,
  AuthenticationHMACApi,
  AuthenticationOIDCApi,
  AuthenticationSAMLApi,
  BalancesApi,
  BlockchainApi,
  BusinessRulesApi,
  ChangesApi,
  ConfigApi,
  ContractWhitelistingApi,
  CurrenciesApi,
  EarnApi,
  ExchangeApi,
  FeeApi,
  FeePayersApi,
  FiatApi,
  GovernanceRulesApi,
  GroupsApi,
  HealthApi,
  JobsApi,
  MultiFactorSignatureApi,
  PricesApi,
  RequestsApi,
  RequestsADAApi,
  RequestsALGOApi,
  RequestsContractsApi,
  RequestsCosmosApi,
  RequestsDOTApi,
  RequestsFTMApi,
  RequestsHederaApi,
  RequestsICPApi,
  RequestsMinaApi,
  RequestsNEARApi,
  RequestsSOLApi,
  RequestsXLMApi,
  RequestsXTZApi,
  ReservationsApi,
  RestrictedVisibilityGroupsApi,
  SCIMApi,
  ScoresApi,
  StakingApi,
  StatisticsApi,
  StewardApi,
  TagsApi,
  TaurusNetworkLendingApi,
  TaurusNetworkParticipantApi,
  TaurusNetworkPledgeApi,
  TaurusNetworkSettlementApi,
  TaurusNetworkSharedAddressAssetApi,
  TokenMetadataApi,
  TransactionsApi,
  UserDeviceApi,
  UsersApi,
  WalletsApi,
  WebhookCallsApi,
  WebhooksApi,
} from "./internal/openapi/apis";
import { ConfigurationError } from "./errors";
import { Credentials } from "./credentials";

/** A generated API class: constructed from the client's configuration. */
type ApiClass<T> = new (configuration: Configuration) => T;

// Import service classes
import { AddressService } from "./services/address-service";
import { AirGapService } from "./services/air-gap-service";
import { AssetService } from "./services/asset-service";
import { AuditService } from "./services/audit-service";
import { BalanceService } from "./services/balance-service";
import { ConfigService } from "./services/config-service";
import { CurrencyService } from "./services/currency-service";
import { EarnService } from "./services/earn-service";
import { ExchangeService } from "./services/exchange-service";
import { FeePayerService } from "./services/fee-payer-service";
import { FeeService } from "./services/fee-service";
import { GovernanceRuleService } from "./services/governance-rule-service";
import { GroupService } from "./services/group-service";
import { HealthService } from "./services/health-service";
import { JobService } from "./services/job-service";
import { PriceService } from "./services/price-service";
import { RequestService } from "./services/request-service";
import { StakingService } from "./services/staking-service";
import { StatisticsService } from "./services/statistics-service";
import { TagService } from "./services/tag-service";
import { TokenMetadataService } from "./services/token-metadata-service";
import { TransactionService } from "./services/transaction-service";
import { UserService } from "./services/user-service";
import { VisibilityGroupService } from "./services/visibility-group-service";
import { WalletService } from "./services/wallet-service";
import { WebhookCallService } from "./services/webhook-call-service";
import { WebhookService } from "./services/webhook-service";
import { WhitelistedAddressService } from "./services/whitelisted-address-service";
import { WhitelistedAssetService } from "./services/whitelisted-asset-service";

import { ActionService } from "./services/action-service";
import { BlockchainService } from "./services/blockchain-service";
import { BusinessRuleService } from "./services/business-rule-service";
import { ChangeService } from "./services/change-service";
import { ContractWhitelistingService } from "./services/contract-whitelisting-service";
import { FiatService } from "./services/fiat-service";
import { MultiFactorSignatureService } from "./services/multi-factor-signature-service";
import { ReservationService } from "./services/reservation-service";
import { ScoreService } from "./services/score-service";
import { UserDeviceService } from "./services/user-device-service";

import { ParticipantService } from "./services/taurus-network/participant-service";
import { PledgeService } from "./services/taurus-network/pledge-service";
import { LendingService } from "./services/taurus-network/lending-service";
import { SettlementService } from "./services/taurus-network/settlement-service";
import { SharingService } from "./services/taurus-network/sharing-service";

// Import cache
import { RulesContainerCache } from "./cache";

// Import crypto utilities
import { decodePublicKeysPem } from "./crypto/keys";

// Import decoders for whitelisted address/asset verification
import {
  rulesContainerFromBase64,
  userSignaturesFromBase64,
} from "./mappers/governance-rules";

/**
 * Configuration options for creating a ProtectClient.
 */
export interface ProtectClientConfig {
  /**
   * The base URL of the Taurus-PROTECT API.
   * Example: 'https://your-protect-instance.example.com'
   */
  host: string;

  /**
   * The authentication mechanism. Build one with Credentials.apiKey,
   * Credentials.bearerToken, or Credentials.bearerTokenProvider.
   */
  credentials?: Credentials;

  /**
   * The API key for authentication.
   * @deprecated use `credentials: Credentials.apiKey(apiKey, apiSecret)`
   */
  apiKey?: string;

  /**
   * The API secret in hexadecimal format.
   * @deprecated use `credentials: Credentials.apiKey(apiKey, apiSecret)`
   */
  apiSecret?: string;

  /**
   * SuperAdmin public keys in PEM format for signature verification. Required
   * (regardless of the auth mechanism) for integrity verification of governance
   * rules, whitelisted addresses, and assets.
   */
  superAdminKeysPem: string[];

  /**
   * Minimum number of valid SuperAdmin signatures required.
   * Default: 1
   */
  minValidSignatures?: number;

  /**
   * Time-to-live for the rules container cache in milliseconds.
   * Default: 300000 (5 minutes)
   */
  rulesCacheTtlMs?: number;

  /**
   * Request timeout in milliseconds.
   * Default: 30000 (30 seconds)
   */
  timeout?: number;

  /**
   * Additional middleware to apply to requests.
   */
  middleware?: Middleware[];
}

/**
 * TaurusNetwork namespace providing access to Taurus Network APIs.
 *
 * These APIs are for managing lending, pledges, settlements, participants,
 * and shared address assets in the Taurus Network.
 */
export class TaurusNetworkNamespace {
  private readonly apiConfiguration: Configuration;
  private readonly ensureOpen: () => void;

  /** Generated API instances, created on first use. Not public: see `ProtectClient.raw`. */
  private readonly apis = new Map<ApiClass<unknown>, unknown>();

  // Lazy-initialized API instances

  // High-level service instances
  private _participantService?: ParticipantService;
  private _pledgeService?: PledgeService;
  private _lendingService?: LendingService;
  private _settlementService?: SettlementService;
  private _sharingService?: SharingService;

  constructor(apiConfiguration: Configuration, ensureOpen: () => void) {
    this.apiConfiguration = apiConfiguration;
    this.ensureOpen = ensureOpen;
  }

  /** The generated API, created on first use. Private for the reason given on `ProtectClient.raw`. */
  private raw<T>(api: ApiClass<T>): T {
    this.ensureOpen();
    let instance = this.apis.get(api) as T | undefined;
    if (instance === undefined) {
      instance = new api(this.apiConfiguration);
      this.apis.set(api, instance);
    }
    return instance;
  }

  // ===== High-Level TaurusNetwork Service Accessors =====

  /**
   * High-level Participant service for Taurus Network participant management.
   */
  get participants(): ParticipantService {
    this.ensureOpen();
    if (!this._participantService) {
      this._participantService = new ParticipantService(this.raw(TaurusNetworkParticipantApi));
    }
    return this._participantService;
  }

  /**
   * High-level Pledge service for Taurus Network pledge lifecycle.
   */
  get pledges(): PledgeService {
    this.ensureOpen();
    if (!this._pledgeService) {
      this._pledgeService = new PledgeService(this.raw(TaurusNetworkPledgeApi));
    }
    return this._pledgeService;
  }

  /**
   * High-level Lending service for Taurus Network offers and agreements.
   */
  get lending(): LendingService {
    this.ensureOpen();
    if (!this._lendingService) {
      this._lendingService = new LendingService(this.raw(TaurusNetworkLendingApi));
    }
    return this._lendingService;
  }

  /**
   * High-level Settlement service for Taurus Network settlement operations.
   */
  get settlements(): SettlementService {
    this.ensureOpen();
    if (!this._settlementService) {
      this._settlementService = new SettlementService(this.raw(TaurusNetworkSettlementApi));
    }
    return this._settlementService;
  }

  /**
   * High-level Sharing service for Taurus Network address/asset sharing.
   */
  get sharing(): SharingService {
    this.ensureOpen();
    if (!this._sharingService) {
      this._sharingService = new SharingService(this.raw(TaurusNetworkSharedAddressAssetApi));
    }
    return this._sharingService;
  }

  /**
   * Clears all cached API instances.
   * @internal
   */
  clear(): void {
    this.apis.clear();
    this._participantService = undefined;
    this._pledgeService = undefined;
    this._lendingService = undefined;
    this._settlementService = undefined;
    this._sharingService = undefined;
  }
}

/**
 * Main client for interacting with the Taurus-PROTECT API.
 *
 * Creates a client using the static `create` method. The client uses
 * TPV1-HMAC-SHA256 authentication for all API requests.
 *
 * Services are lazy-initialized on first access for efficiency.
 */
export class ProtectClient {
  private readonly config: ProtectClientConfig;
  private readonly apiConfiguration: Configuration;
  private closed = false;

  /** Generated API instances, created on first use. Not public: see {@link raw}. */
  private readonly apis = new Map<ApiClass<unknown>, unknown>();

  // Lazy-initialized API instances

  // TaurusNetwork namespace
  private _taurusNetwork?: TaurusNetworkNamespace;

  // High-level service instances
  private _addressService?: AddressService;
  private _airGapService?: AirGapService;
  private _assetService?: AssetService;
  private _auditService?: AuditService;
  private _balanceService?: BalanceService;
  private _configService?: ConfigService;
  private _currencyService?: CurrencyService;
  private _earnService?: EarnService;
  private _exchangeService?: ExchangeService;
  private _feeService?: FeeService;
  private _feePayerService?: FeePayerService;
  private _governanceRuleService?: GovernanceRuleService;
  private _groupService?: GroupService;
  private _healthService?: HealthService;
  private _jobService?: JobService;
  private _priceService?: PriceService;
  private _requestService?: RequestService;
  private _stakingService?: StakingService;
  private _statisticsService?: StatisticsService;
  private _tagService?: TagService;
  private _tokenMetadataService?: TokenMetadataService;
  private _transactionService?: TransactionService;
  private _userService?: UserService;
  private _visibilityGroupService?: VisibilityGroupService;
  private _walletService?: WalletService;
  private _webhookService?: WebhookService;
  private _webhookCallService?: WebhookCallService;
  private _whitelistedAddressService?: WhitelistedAddressService;
  private _whitelistedAssetService?: WhitelistedAssetService;

  private _actionService?: ActionService;
  private _blockchainService?: BlockchainService;
  private _businessRuleService?: BusinessRuleService;
  private _changeService?: ChangeService;
  private _contractWhitelistingService?: ContractWhitelistingService;
  private _fiatService?: FiatService;
  private _multiFactorSignatureService?: MultiFactorSignatureService;
  private _reservationService?: ReservationService;
  private _scoreService?: ScoreService;
  private _userDeviceService?: UserDeviceService;

  // Rules container cache for signature verification
  private _rulesCache?: RulesContainerCache;

  // The middleware array shared with apiConfiguration; emptied by close().
  private readonly authMiddleware: Middleware[];

  /**
   * Private constructor - use ProtectClient.create() instead.
   */
  private constructor(config: ProtectClientConfig, credentials: Credentials) {
    this.config = config;

    // The credentials build the auth middleware: TPV1-HMAC signing, or an
    // Authorization: Bearer header (token resolved per request). create()
    // guarantees a credentials value.
    const middleware: Middleware[] = [
      credentials.toMiddleware(),
      ...(config.middleware ?? []),
    ];

    // Kept so close() can empty it: Configuration shares this array instance, and the
    // auth closure inside it is what actually holds the secret.
    this.authMiddleware = middleware;

    // Create OpenAPI configuration
    this.apiConfiguration = new Configuration({
      basePath: config.host.replace(/\/+$/, ""), // Remove trailing slashes
      middleware,
    });
  }

  /**
   * Creates a new ProtectClient with the specified configuration.
   *
   * @param config - Client configuration
   * @returns A new ProtectClient instance
   * @throws ConfigurationError if configuration is invalid
   *
   * @example
   * ```typescript
   * const client = ProtectClient.create({
   *   host: 'https://protect.example.com',
   *   credentials: Credentials.apiKey('your-api-key', 'your-hex-secret'),
   *   superAdminKeysPem: ['-----BEGIN PUBLIC KEY-----...'],
   * });
   * ```
   */
  static create(config: ProtectClientConfig): ProtectClient {
    // Validate configuration
    if (!config.host) {
      throw new ConfigurationError("host is required");
    }

    // Validate host URL
    try {
      new URL(config.host);
    } catch {
      throw new ConfigurationError(`Invalid host URL: ${config.host}`);
    }

    // Resolve the auth mechanism. The deprecated flat apiKey/apiSecret build a
    // Credentials (which validates them).
    const credentials =
      config.credentials ??
      Credentials.apiKey(config.apiKey ?? "", config.apiSecret ?? "");

    // SuperAdmin keys are mandatory regardless of the mechanism.
    if (!config.superAdminKeysPem || config.superAdminKeysPem.length === 0) {
      throw new ConfigurationError(
        "superAdminKeysPem is required: at least one SuperAdmin public key must be provided for integrity verification"
      );
    }

    // Reject minValidSignatures <= 0 whenever explicitly set.
    if (config.minValidSignatures !== undefined && config.minValidSignatures <= 0) {
      throw new ConfigurationError(
        "minValidSignatures must be greater than 0 when specified"
      );
    }

    // A threshold above the number of configured keys can never be satisfied, so
    // the client would verify nothing and fail at every call site instead of here.
    // Go and Python reject it at construction; this SDK and Java did not.
    if (
      config.minValidSignatures !== undefined &&
      config.minValidSignatures > config.superAdminKeysPem.length
    ) {
      throw new ConfigurationError(
        `minValidSignatures (${config.minValidSignatures}) cannot exceed ` +
          `number of SuperAdmin keys (${config.superAdminKeysPem.length})`
      );
    }

    return new ProtectClient(config, credentials);
  }

  /**
   * Closes the client and releases any resources.
   *
   * After calling close(), the client should not be used.
   *
   * **SECURITY NOTE - Memory Wiping Limitations in JavaScript:**
   * Due to JavaScript's garbage collector, copies of sensitive data (like the
   * API secret) may still exist in memory even after this method is called.
   * The V8 engine may create intermediate copies, cache values, or defer garbage
   * collection indefinitely. This cleanup is best-effort and provides defense-in-depth,
   * but cannot guarantee complete removal of sensitive data from memory.
   * See TPV1Auth.close() for more details on memory security limitations.
   */
  close(): void {
    if (this.closed) {
      return;
    }
    this.closed = true;

    // SECURITY: drop every client-held reference to the credential material.
    //
    // The secret is captured inside the auth middleware closure, and JavaScript cannot
    // zero a captured string — so the only thing that helps is making it unreachable.
    // Emptying this array (the same instance apiConfiguration holds) removes the auth
    // closure from the client's object graph, leaving it GC-eligible. Overwriting
    // config.apiSecret alone did NOT do this: under the supported `credentials:` path
    // that field is undefined, so nothing was released at all.
    //
    // A Credentials instance the caller still holds keeps its own copy; that is the
    // caller's reference to release, not the client's.
    this.authMiddleware.length = 0;

    // The deprecated flat api-key path stores the secret on the config object too.
    try {
      if (this.config.apiSecret) {
        // JavaScript strings are immutable, so this only replaces the reference; the
        // original may persist until GC runs.
        const secretLength = this.config.apiSecret.length;
        (this.config as { apiSecret: string }).apiSecret = '0'.repeat(secretLength);
      }
    } catch {
      // Ignore - secret wiping is best-effort in JavaScript
    }

    // Drop every cached generated API instance.
    this.apis.clear();

    // Clear TaurusNetwork namespace
    this._taurusNetwork?.clear();
    this._taurusNetwork = undefined;

    // Clear high-level service instances using array iteration
    const serviceFields = [
      '_actionService',
      '_addressService',
      '_airGapService',
      '_assetService',
      '_auditService',
      '_balanceService',
      '_blockchainService',
      '_businessRuleService',
      '_changeService',
      '_configService',
      '_contractWhitelistingService',
      '_currencyService',
      '_earnService',
      '_feeService',
      '_exchangeService',
      '_feePayerService',
      '_fiatService',
      '_governanceRuleService',
      '_groupService',
      '_healthService',
      '_jobService',
      '_multiFactorSignatureService',
      '_priceService',
      '_requestService',
      '_reservationService',
      '_scoreService',
      '_stakingService',
      '_statisticsService',
      '_tagService',
      '_tokenMetadataService',
      '_transactionService',
      '_userDeviceService',
      '_userService',
      '_visibilityGroupService',
      '_walletService',
      '_webhookService',
      '_webhookCallService',
      '_whitelistedAddressService',
      '_whitelistedAssetService',
    ] as const;
    for (const field of serviceFields) {
      (this as Record<string, unknown>)[field] = undefined;
    }

    // Clear rules cache
    this._rulesCache?.clear();
    this._rulesCache = undefined;
  }

  /**
   * Checks if the client has been closed.
   */
  get isClosed(): boolean {
    return this.closed;
  }

  /**
   * The generated API, created on first use. Deliberately NOT public.
   *
   * SECURITY: every generated API that a service wraps skips what the service does — the DTO
   * mapping and, on the security paths, the verification. Reached directly,
   * `GovernanceRulesApi.ruleServiceGetRules` returns an unverified rules container and
   * `ruleServiceUpdateRulesProposal` takes an arbitrary base64 blob;
   * `AddressWhitelistingApi.whitelistServiceGetWhitelistedAddress` returns an unverified
   * destination; `AddressesApi`, `RequestsApi`, `PricesApi` and `AssetsApi` return addresses,
   * request metadata and prices nothing checked. Go keeps the generated client under
   * `internal/`, Python under `_internal`, and Java removed `getOpenApiClient()`. Use the
   * services (`client.wallets`, `client.whitelistedAddresses`, `client.governanceRules`, …).
   *
   * The public `*Api` getters that remain (authentication, SCIM, Steward and the
   * chain-specific request APIs) reach endpoints no service wraps, so there is no verified
   * path beside them to bypass. The sealed getters were REMOVED rather than made `private`:
   * `private` is erased at runtime, and `"walletsApi" in client` must stay false for the
   * reachability test to mean anything.
   *
   * @internal
   */
  private raw<T>(api: ApiClass<T>): T {
    this.ensureOpen();
    let instance = this.apis.get(api) as T | undefined;
    if (instance === undefined) {
      instance = new api(this.apiConfiguration);
      this.apis.set(api, instance);
    }
    return instance;
  }

  private ensureOpen(): void {
    if (this.closed) {
      throw new ConfigurationError("Client has been closed");
    }
  }

  // ===== Configuration Accessors =====

  /**
   * Returns the configured host URL.
   */
  get host(): string {
    return this.config.host;
  }

  /**
   * Returns the SuperAdmin public keys in PEM format.
   */
  get superAdminKeysPem(): string[] {
    return this.config.superAdminKeysPem;
  }

  /**
   * Returns the minimum valid signatures threshold.
   */
  get minValidSignatures(): number {
    return this.config.minValidSignatures ?? 1;
  }

  /**
   * Returns the rules cache TTL in milliseconds.
   */
  get rulesCacheTtlMs(): number {
    return this.config.rulesCacheTtlMs ?? 300000;
  }

  // ===== TaurusNetwork Namespace =====

  /**
   * TaurusNetwork namespace for the Taurus-NETWORK services.
   *
   * @example
   * ```typescript
   * const participants = await client.taurusNetwork.participants.list();
   * const pledges = await client.taurusNetwork.pledges.list();
   * ```
   */
  get taurusNetwork(): TaurusNetworkNamespace {
    this.ensureOpen();
    if (!this._taurusNetwork) {
      this._taurusNetwork = new TaurusNetworkNamespace(
        this.apiConfiguration,
        () => this.ensureOpen()
      );
    }
    return this._taurusNetwork;
  }

  // ===== Raw API Accessors =====
  //
  // Only for endpoints no service wraps, so there is no verified path beside them to
  // bypass. Every other generated API is private: see `raw`. These return the generated
  // DTOs as received.

  /**
   * Low-level Authentication API access.
   */
  get authenticationApi(): AuthenticationApi {
    return this.raw(AuthenticationApi);
  }

  /**
   * Low-level Authentication HMAC API access.
   */
  get authenticationHMACApi(): AuthenticationHMACApi {
    return this.raw(AuthenticationHMACApi);
  }

  /**
   * Low-level Authentication OIDC API access.
   */
  get authenticationOIDCApi(): AuthenticationOIDCApi {
    return this.raw(AuthenticationOIDCApi);
  }

  /**
   * Low-level Authentication SAML API access.
   */
  get authenticationSAMLApi(): AuthenticationSAMLApi {
    return this.raw(AuthenticationSAMLApi);
  }

  /**
   * Low-level Requests ADA API access.
   */
  get requestsADAApi(): RequestsADAApi {
    return this.raw(RequestsADAApi);
  }

  /**
   * Low-level Requests ALGO API access.
   */
  get requestsALGOApi(): RequestsALGOApi {
    return this.raw(RequestsALGOApi);
  }

  /**
   * Low-level Requests Contracts API access.
   */
  get requestsContractsApi(): RequestsContractsApi {
    return this.raw(RequestsContractsApi);
  }

  /**
   * Low-level Requests Cosmos API access.
   */
  get requestsCosmosApi(): RequestsCosmosApi {
    return this.raw(RequestsCosmosApi);
  }

  /**
   * Low-level Requests DOT API access.
   */
  get requestsDOTApi(): RequestsDOTApi {
    return this.raw(RequestsDOTApi);
  }

  /**
   * Low-level Requests FTM API access.
   */
  get requestsFTMApi(): RequestsFTMApi {
    return this.raw(RequestsFTMApi);
  }

  /**
   * Low-level Requests Hedera API access.
   */
  get requestsHederaApi(): RequestsHederaApi {
    return this.raw(RequestsHederaApi);
  }

  /**
   * Low-level Requests ICP API access.
   */
  get requestsICPApi(): RequestsICPApi {
    return this.raw(RequestsICPApi);
  }

  /**
   * Low-level Requests Mina API access.
   */
  get requestsMinaApi(): RequestsMinaApi {
    return this.raw(RequestsMinaApi);
  }

  /**
   * Low-level Requests NEAR API access.
   */
  get requestsNEARApi(): RequestsNEARApi {
    return this.raw(RequestsNEARApi);
  }

  /**
   * Low-level Requests SOL API access.
   */
  get requestsSOLApi(): RequestsSOLApi {
    return this.raw(RequestsSOLApi);
  }

  /**
   * Low-level Requests XLM API access.
   */
  get requestsXLMApi(): RequestsXLMApi {
    return this.raw(RequestsXLMApi);
  }

  /**
   * Low-level Requests XTZ API access.
   */
  get requestsXTZApi(): RequestsXTZApi {
    return this.raw(RequestsXTZApi);
  }

  /**
   * Low-level SCIM API access.
   */
  get scimApi(): SCIMApi {
    return this.raw(SCIMApi);
  }

  /**
   * Low-level Steward API access.
   */
  get stewardApi(): StewardApi {
    return this.raw(StewardApi);
  }

  // ===== High-Level Service Accessors =====

  /**
   * Gets the rules container cache for address signature verification.
   *
   * The cache is lazily initialized on first access and shared across services.
   *
   * Fetches through {@link governanceRules}, NOT the generated API: that service
   * verifies the SuperAdmin signatures before decoding. Calling
   * `ruleServiceGetRules` here instead decoded the container unverified and
   * discarded `rulesSignatures` entirely, so AddressService trusted an HSM public
   * key nothing had authenticated — anyone able to influence that response could
   * substitute their own key and have attacker-chosen addresses verify clean.
   * Go, Java and Python all fetch through their governance service; this SDK was
   * the outlier.
   *
   * @internal
   */
  private getRulesCache(): RulesContainerCache {
    if (!this._rulesCache) {
      // Captured once, as the previous implementation captured its API instance.
      // The provider runs on every cache miss, and `governanceRules` is a lazy
      // getter that calls ensureOpen() — re-reading it per fetch would make a
      // closed client surface as a cache-refresh failure instead of at the call
      // site the caller actually made.
      const governanceRules = this.governanceRules;
      this._rulesCache = new RulesContainerCache(
        () => governanceRules.getDecodedRulesContainer(),
        this.rulesCacheTtlMs
      );
    }
    return this._rulesCache;
  }

  /**
   * High-level Wallet service for wallet management operations.
   *
   * Provides methods to list, get, create wallets, and manage wallet attributes.
   *
   * @example
   * ```typescript
   * // List wallets
   * const result = await client.wallets.list({ limit: 50 });
   * for (const wallet of result.items) {
   *   console.log(`${wallet.name}: ${wallet.currency}`);
   * }
   *
   * // Get a wallet by ID
   * const wallet = await client.wallets.get(123);
   * ```
   */
  get wallets(): WalletService {
    this.ensureOpen();
    if (!this._walletService) {
      this._walletService = new WalletService(this.raw(WalletsApi));
    }
    return this._walletService;
  }

  /**
   * High-level Address service for address management operations.
   *
   * Provides methods to list, get, create addresses, and manage address attributes.
   * All addresses are automatically verified using the HSM public key from the
   * rules container. Requires SuperAdmin keys to be configured so the rules
   * container can be verified before trusting its contents.
   *
   * @example
   * ```typescript
   * // Get an address with signature verification
   * const address = await client.addresses.get(456);
   * console.log(`Address: ${address.address}`);
   *
   * // List addresses for a wallet
   * const { items, pagination } = await client.addresses.list(123);
   * ```
   */
  get addresses(): AddressService {
    this.ensureOpen();
    if (!this._addressService) {
      // RulesContainerCache is required — address signature verification is mandatory.
      // The cache verifies the container's SuperAdmin signatures before anything reads
      // the HSM public key out of it (see getRulesCache), which is why the keys have to
      // be configured. This check used to be the ONLY thing standing behind that
      // sentence: the cache decoded without verifying, so configured keys went unused.
      if (!this.config.superAdminKeysPem || this.config.superAdminKeysPem.length === 0) {
        throw new ConfigurationError(
          "superAdminKeysPem must be configured to use AddressService — " +
          "the rules container must be verified by SuperAdmin keys before address signature verification"
        );
      }
      this._addressService = new AddressService(this.raw(AddressesApi), this.getRulesCache());
    }
    return this._addressService;
  }

  /**
   * High-level AirGap service for air-gapped HSM signing operations.
   *
   * Provides methods to export requests/addresses for cold HSM signing
   * and import signed responses from the cold HSM.
   *
   * @example
   * ```typescript
   * // Export requests for cold HSM signing
   * const payload = await client.airGap.getOutgoingAirGap({
   *   requestIds: ['request-1', 'request-2'],
   * });
   *
   * // Submit signed responses from cold HSM
   * await client.airGap.submitIncomingAirGap({
   *   payload: signedPayloadBase64,
   * });
   * ```
   */
  get airGap(): AirGapService {
    this.ensureOpen();
    if (!this._airGapService) {
      this._airGapService = new AirGapService(this.raw(AirGapApi));
    }
    return this._airGapService;
  }

  /**
   * High-level Asset service for querying asset balances.
   *
   * Provides methods to retrieve addresses and wallets that hold a specific asset.
   * This is useful for portfolio management, compliance reporting, and understanding
   * asset distribution across the organization.
   *
   * @example
   * ```typescript
   * // Get all addresses holding ETH
   * const ethAddresses = await client.assets.getAssetAddresses({ currency: 'ETH' });
   *
   * // Get all wallets holding a specific token
   * const usdcWallets = await client.assets.getAssetWallets({ currency: 'USDC' });
   *
   * // Get addresses for a specific asset filtered by wallet
   * const addresses = await client.assets.getAssetAddresses({
   *   currency: 'BTC',
   *   walletId: 'wallet-123',
   * });
   * ```
   */
  get assets(): AssetService {
    this.ensureOpen();
    if (!this._assetService) {
      // The holder readers resolve lazily: `addresses` refuses to build without
      // SuperAdmin keys, and only a page with internal or whitelisted holders needs it.
      this._assetService = new AssetService(
        this.raw(AssetsApi),
        this.getRulesCache(),
        this.raw(AssetV2Api),
        {
          addresses: () => this.addresses,
          whitelistedAddresses: () => this.whitelistedAddresses,
        }
      );
    }
    return this._assetService;
  }

  /**
   * High-level Request service for transaction request operations.
   *
   * Provides methods to list, get, create, approve, and reject requests.
   * Request hash verification is performed automatically on get() operations.
   *
   * @example
   * ```typescript
   * // Get a request with hash verification
   * const request = await client.requests.get(789);
   *
   * // List requests pending approval
   * const { requests } = await client.requests.listForApproval({ limit: 50 });
   *
   * // Approve requests with ECDSA signature
   * const count = await client.requests.approveRequests(requests, privateKey);
   * ```
   */
  get requests(): RequestService {
    this.ensureOpen();
    if (!this._requestService) {
      this._requestService = new RequestService(this.raw(RequestsApi));
    }
    return this._requestService;
  }

  /**
   * High-level Transaction service for transaction operations.
   *
   * Provides methods to list and get transactions.
   */
  get transactions(): TransactionService {
    this.ensureOpen();
    if (!this._transactionService) {
      this._transactionService = new TransactionService(this.raw(TransactionsApi));
    }
    return this._transactionService;
  }

  /**
   * High-level Balance service for balance operations.
   *
   * Provides methods to list balances across wallets.
   */
  get balances(): BalanceService {
    this.ensureOpen();
    if (!this._balanceService) {
      this._balanceService = new BalanceService(this.raw(BalancesApi));
    }
    return this._balanceService;
  }

  /**
   * High-level Config service for tenant configuration operations.
   *
   * Provides methods to retrieve tenant configuration settings,
   * including security requirements, feature flags, and system parameters.
   *
   * @example
   * ```typescript
   * // Get tenant configuration
   * const tenantConfig = await client.configService.getTenantConfig();
   * console.log(`Base currency: ${tenantConfig.baseCurrency}`);
   * console.log(`MFA required: ${tenantConfig.mfaMandatory}`);
   * ```
   */
  get configService(): ConfigService {
    this.ensureOpen();
    if (!this._configService) {
      this._configService = new ConfigService(this.raw(ConfigApi));
    }
    return this._configService;
  }

  /**
   * High-level Currency service for currency operations.
   *
   * Provides methods to list and get currencies.
   */
  get currencies(): CurrencyService {
    this.ensureOpen();
    if (!this._currencyService) {
      this._currencyService = new CurrencyService(this.raw(CurrenciesApi));
    }
    return this._currencyService;
  }

  /**
   * High-level Exchange service for exchange account operations.
   *
   * Provides methods to list and get exchange accounts, retrieve counterparty
   * summaries, and calculate withdrawal fees.
   *
   * @example
   * ```typescript
   * // List exchange accounts
   * const result = await client.exchanges.list();
   * for (const exchange of result.items) {
   *   console.log(`${exchange.exchange}: ${exchange.totalBalance}`);
   * }
   *
   * // Get a specific exchange account
   * const exchange = await client.exchanges.get('exchange-123');
   *
   * // Get counterparty summaries
   * const counterparties = await client.exchanges.getCounterparties();
   * ```
   */
  get exchanges(): ExchangeService {
    this.ensureOpen();
    if (!this._exchangeService) {
      this._exchangeService = new ExchangeService(this.raw(ExchangeApi));
    }
    return this._exchangeService;
  }

  /**
   * High-level Fee service for retrieving network fee information.
   *
   * Provides methods to get current network fees for various blockchains.
   *
   * @example
   * ```typescript
   * // Get current network fees (v2 - recommended)
   * const fees = await client.fees.getFeesV2();
   * for (const fee of fees) {
   *   console.log(`${fee.currencyInfo?.symbol}: ${fee.value} ${fee.denom}`);
   * }
   * ```
   */
  get fees(): FeeService {
    this.ensureOpen();
    if (!this._feeService) {
      this._feeService = new FeeService(this.raw(FeeApi));
    }
    return this._feeService;
  }

  /**
   * High-level Fee Payer service for managing fee payers.
   *
   * Fee payers are accounts used to pay transaction fees on behalf of other
   * addresses, commonly used for sponsored transactions on EVM-compatible
   * blockchains like Ethereum.
   *
   * @example
   * ```typescript
   * // List all fee payers
   * const feePayers = await client.feePayers.list();
   *
   * // List fee payers for a specific blockchain
   * const ethFeePayers = await client.feePayers.list({
   *   blockchain: 'ETH',
   *   network: 'mainnet',
   * });
   *
   * // Get a specific fee payer
   * const feePayer = await client.feePayers.get('fp-123');
   * ```
   */
  get feePayers(): FeePayerService {
    this.ensureOpen();
    if (!this._feePayerService) {
      this._feePayerService = new FeePayerService(this.raw(FeePayersApi));
    }
    return this._feePayerService;
  }

  /**
   * High-level Health service for health check operations.
   */
  get health(): HealthService {
    this.ensureOpen();
    if (!this._healthService) {
      this._healthService = new HealthService(this.raw(HealthApi));
    }
    return this._healthService;
  }

  /**
   * High-level Job service for monitoring jobs.
   *
   * Jobs are background tasks that process various operations such as
   * transaction monitoring, balance updates, and other async operations.
   *
   * @example
   * ```typescript
   * // List all jobs
   * const jobs = await client.jobs.list();
   * for (const job of jobs) {
   *   console.log(`${job.name}: ${job.statistics?.successes} successes`);
   * }
   *
   * // Get a specific job
   * const job = await client.jobs.get('balance-sync');
   *
   * // Get job execution status
   * const status = await client.jobs.getStatus('balance-sync', 'exec-123');
   * ```
   */
  get jobs(): JobService {
    this.ensureOpen();
    if (!this._jobService) {
      this._jobService = new JobService(this.raw(JobsApi));
    }
    return this._jobService;
  }

  /**
   * High-level Price service for retrieving cryptocurrency prices and conversions.
   *
   * Provides methods to list current prices, get price history, and convert
   * amounts between currencies.
   *
   * @example
   * ```typescript
   * // Get all current prices
   * const prices = await client.prices.list();
   * for (const price of prices) {
   *   console.log(`${price.currencyFrom}/${price.currencyTo}: ${price.rate}`);
   * }
   *
   * // Get price history for a currency pair
   * const history = await client.prices.getHistory({
   *   base: 'ETH',
   *   quote: 'USD',
   *   limit: 100,
   * });
   *
   * // Convert an amount to target currencies
   * const converted = await client.prices.convert({
   *   currency: 'ETH',
   *   amount: '1000000000000000000',
   *   targetCurrencyIds: ['USD', 'BTC'],
   * });
   * ```
   */
  get prices(): PriceService {
    this.ensureOpen();
    if (!this._priceService) {
      this._priceService = new PriceService(this.raw(PricesApi), this.getRulesCache());
    }
    return this._priceService;
  }

  /**
   * High-level User service for user management operations.
   */
  get users(): UserService {
    this.ensureOpen();
    if (!this._userService) {
      this._userService = new UserService(this.raw(UsersApi));
    }
    return this._userService;
  }

  /**
   * High-level Group service for group management operations.
   */
  get groups(): GroupService {
    this.ensureOpen();
    if (!this._groupService) {
      this._groupService = new GroupService(this.raw(GroupsApi));
    }
    return this._groupService;
  }

  /**
   * High-level Visibility Group service for visibility group management operations.
   *
   * Visibility groups are used to control data access. Users can only see
   * wallets, addresses, and other entities that belong to their assigned
   * visibility groups.
   *
   * @example
   * ```typescript
   * // Get all visibility groups
   * const groups = await client.visibilityGroups.list();
   *
   * // Get users in a specific visibility group
   * const users = await client.visibilityGroups.getUsersByVisibilityGroup('vg-123');
   * ```
   */
  get visibilityGroups(): VisibilityGroupService {
    this.ensureOpen();
    if (!this._visibilityGroupService) {
      this._visibilityGroupService = new VisibilityGroupService(
        this.raw(RestrictedVisibilityGroupsApi)
      );
    }
    return this._visibilityGroupService;
  }

  /**
   * High-level Tag service for tag management operations.
   */
  get tags(): TagService {
    this.ensureOpen();
    if (!this._tagService) {
      this._tagService = new TagService(this.raw(TagsApi));
    }
    return this._tagService;
  }

  /**
   * High-level Statistics service for portfolio statistics.
   *
   * Provides methods to retrieve aggregated portfolio statistics including
   * total balance, address counts, and wallet counts.
   *
   * @example
   * ```typescript
   * const stats = await client.statistics.getPortfolioStatistics();
   * console.log(`Total wallets: ${stats.walletsCount}`);
   * console.log(`Total addresses: ${stats.addressesCount}`);
   * console.log(`Total balance (base currency): ${stats.totalBalanceBaseCurrency}`);
   * ```
   */
  get statistics(): StatisticsService {
    this.ensureOpen();
    if (!this._statisticsService) {
      this._statisticsService = new StatisticsService(this.raw(StatisticsApi));
    }
    return this._statisticsService;
  }

  /**
   * High-level Token Metadata service for retrieving token information.
   */
  get tokenMetadata(): TokenMetadataService {
    this.ensureOpen();
    if (!this._tokenMetadataService) {
      this._tokenMetadataService = new TokenMetadataService(
        this.raw(TokenMetadataApi)
      );
    }
    return this._tokenMetadataService;
  }

  /**
   * High-level Webhook service for webhook management operations.
   */
  get webhooks(): WebhookService {
    this.ensureOpen();
    if (!this._webhookService) {
      this._webhookService = new WebhookService(this.raw(WebhooksApi));
    }
    return this._webhookService;
  }

  /**
   * High-level Audit service for audit log operations.
   */
  get audits(): AuditService {
    this.ensureOpen();
    if (!this._auditService) {
      this._auditService = new AuditService(this.raw(AuditApi));
    }
    return this._auditService;
  }

  /**
   * High-level GovernanceRule service for governance rules operations.
   *
   * Provides methods to get and verify governance rules.
   * When superAdminKeysPem is configured, signature verification is performed.
   */
  get governanceRules(): GovernanceRuleService {
    this.ensureOpen();
    if (!this._governanceRuleService) {
      // Parse SuperAdmin PEM keys if configured
      const superAdminKeys =
        this.config.superAdminKeysPem && this.config.superAdminKeysPem.length > 0
          ? decodePublicKeysPem(this.config.superAdminKeysPem)
          : [];

      this._governanceRuleService = new GovernanceRuleService(
        this.raw(GovernanceRulesApi),
        {
          superAdminKeys,
          minValidSignatures: this.config.minValidSignatures ?? 1,
        }
      );
    }
    return this._governanceRuleService;
  }

  /**
   * High-level WhitelistedAddress service for whitelisted address operations.
   *
   * Provides methods to list and get whitelisted addresses with full
   * integrity verification using SuperAdmin keys.
   */
  get whitelistedAddresses(): WhitelistedAddressService {
    this.ensureOpen();
    if (!this._whitelistedAddressService) {
      this._whitelistedAddressService = WhitelistedAddressService.withVerification(
        this.raw(AddressWhitelistingApi),
        {
          superAdminKeysPem: this.config.superAdminKeysPem,
          minValidSignatures: this.config.minValidSignatures ?? 1,
          rulesContainerDecoder: rulesContainerFromBase64,
          userSignaturesDecoder: userSignaturesFromBase64,
        }
      );
    }
    return this._whitelistedAddressService;
  }

  /**
   * High-level WhitelistedAsset service for whitelisted asset/contract operations.
   *
   * Provides methods to list and get whitelisted assets with full
   * integrity verification using SuperAdmin keys.
   */
  get whitelistedAssets(): WhitelistedAssetService {
    this.ensureOpen();
    if (!this._whitelistedAssetService) {
      this._whitelistedAssetService = WhitelistedAssetService.withVerification(
        this.raw(ContractWhitelistingApi),
        {
          superAdminKeysPem: this.config.superAdminKeysPem,
          minValidSignatures: this.config.minValidSignatures ?? 1,
          rulesContainerDecoder: rulesContainerFromBase64,
          userSignaturesDecoder: userSignaturesFromBase64,
        }
      );
    }
    return this._whitelistedAssetService;
  }

  /**
   * High-level Action service for action operations.
   */
  get actions(): ActionService {
    this.ensureOpen();
    if (!this._actionService) {
      this._actionService = new ActionService(this.raw(ActionsApi));
    }
    return this._actionService;
  }

  /**
   * High-level Blockchain service for blockchain information.
   */
  get blockchains(): BlockchainService {
    this.ensureOpen();
    if (!this._blockchainService) {
      this._blockchainService = new BlockchainService(this.raw(BlockchainApi));
    }
    return this._blockchainService;
  }

  /**
   * High-level Business Rule service for business rule operations.
   */
  get businessRules(): BusinessRuleService {
    this.ensureOpen();
    if (!this._businessRuleService) {
      this._businessRuleService = new BusinessRuleService(this.raw(BusinessRulesApi));
    }
    return this._businessRuleService;
  }

  /**
   * High-level Change service for change log operations.
   */
  get changes(): ChangeService {
    this.ensureOpen();
    if (!this._changeService) {
      this._changeService = new ChangeService(this.raw(ChangesApi));
    }
    return this._changeService;
  }

  /**
   * High-level Contract Whitelisting service for whitelisted contract operations.
   */
  get contractWhitelisting(): ContractWhitelistingService {
    this.ensureOpen();
    if (!this._contractWhitelistingService) {
      this._contractWhitelistingService = new ContractWhitelistingService(
        this.raw(ContractWhitelistingApi)
      );
    }
    return this._contractWhitelistingService;
  }

  /**
   * High-level Earn service for the rewards earned by addresses.
   *
   * @example
   * ```typescript
   * const page = await client.earn.listRewards({ recipientAddressId: '42' });
   * ```
   */
  get earn(): EarnService {
    this.ensureOpen();
    if (!this._earnService) {
      this._earnService = new EarnService(this.raw(EarnApi));
    }
    return this._earnService;
  }

  /**
   * High-level Fiat service for fiat account operations.
   */
  get fiatAccounts(): FiatService {
    this.ensureOpen();
    if (!this._fiatService) {
      this._fiatService = new FiatService(this.raw(FiatApi));
    }
    return this._fiatService;
  }

  /**
   * High-level Multi-Factor Signature service for MFA operations.
   */
  get multiFactorSignature(): MultiFactorSignatureService {
    this.ensureOpen();
    if (!this._multiFactorSignatureService) {
      this._multiFactorSignatureService = new MultiFactorSignatureService(
        this.raw(MultiFactorSignatureApi)
      );
    }
    return this._multiFactorSignatureService;
  }

  /**
   * High-level Reservation service for UTXO reservation operations.
   */
  get reservations(): ReservationService {
    this.ensureOpen();
    if (!this._reservationService) {
      this._reservationService = new ReservationService(this.raw(ReservationsApi));
    }
    return this._reservationService;
  }

  /**
   * High-level Score service for address scoring operations.
   */
  get scores(): ScoreService {
    this.ensureOpen();
    if (!this._scoreService) {
      this._scoreService = new ScoreService(this.raw(ScoresApi));
    }
    return this._scoreService;
  }

  /**
   * High-level Staking service for staking operations.
   */
  get staking(): StakingService {
    this.ensureOpen();
    if (!this._stakingService) {
      this._stakingService = new StakingService(this.raw(StakingApi));
    }
    return this._stakingService;
  }

  /**
   * High-level User Device service for user device management.
   */
  get userDevices(): UserDeviceService {
    this.ensureOpen();
    if (!this._userDeviceService) {
      this._userDeviceService = new UserDeviceService(this.raw(UserDeviceApi));
    }
    return this._userDeviceService;
  }

  /**
   * High-level Webhook Call service for webhook call operations.
   */
  get webhookCalls(): WebhookCallService {
    this.ensureOpen();
    if (!this._webhookCallService) {
      this._webhookCallService = new WebhookCallService(this.raw(WebhookCallsApi));
    }
    return this._webhookCallService;
  }
}
