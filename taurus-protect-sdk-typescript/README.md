# Taurus-PROTECT TypeScript SDK

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A TypeScript SDK for interacting with the Taurus-PROTECT API, providing secure cryptocurrency custody and transaction management capabilities.

## Documentation

| Document | Description |
|----------|-------------|
| [Key Concepts](docs/CONCEPTS.md) | TypeScript models, exceptions, and domain concepts |
| [SDK Overview](docs/SDK_OVERVIEW.md) | Architecture, packages, and design patterns |
| [Authentication](docs/AUTHENTICATION.md) | TPV1 authentication and cryptographic operations |
| [Services Reference](docs/SERVICES.md) | Complete API documentation for all 44 services |
| [Usage Examples](docs/USAGE_EXAMPLES.md) | TypeScript code examples and common patterns |
| [Whitelisted Address Verification](docs/WHITELISTED_ADDRESS_VERIFICATION.md) | 6-step verification flow |

## Quick Start

### Prerequisites

- Node.js 22.0.0 or higher
- npm or yarn package manager

### Installation

The SDK is not yet published on npm, so `npm install @taurushq/protect-sdk` does not work.
Build it from source:

```bash
git clone https://github.com/taurushq-io/taurus-protect-sdk.git
cd taurus-protect-sdk/taurus-protect-sdk-typescript
npm install
npm run build
```

Then, from your project, install the built package by its path:

```bash
npm install /path/to/taurus-protect-sdk/taurus-protect-sdk-typescript
```

### Client Initialization

```typescript
import { Credentials, ProtectClient } from '@taurushq/protect-sdk';

// SuperAdmin public keys are required — client-side rules verification is mandatory.
const superAdminKeys = [
  '-----BEGIN PUBLIC KEY-----\nMFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAE...\n-----END PUBLIC KEY-----',
];

const client = ProtectClient.create({
  host: 'https://api.protect.taurushq.com',
  credentials: Credentials.apiKey('your-api-key', 'your-api-secret-hex'),
  superAdminKeysPem: superAdminKeys,
  minValidSignatures: 1,
});

// Use the client
const wallets = await client.wallets.list();
for (const wallet of wallets.items) {
  console.log(`${wallet.name}: ${wallet.currency}`);
}

// Clean up when done
client.close();
```

Build the credentials with `Credentials.apiKey(key, secret)` for TPV1-HMAC, or
`Credentials.bearerTokenProvider(fn)` for a per-request Bearer token. Raise
`minValidSignatures` for multi-signature governance verification.

See [Authentication](docs/AUTHENTICATION.md) for more initialization options.

## Services

The SDK provides 44 services (39 core + 5 TaurusNetwork), all available as high-level wrappers — 39 via `ProtectClient` getters and 5 via the `taurusNetwork` namespace. Low-level OpenAPI APIs remain available alongside them.

### High-Level Services (39 via ProtectClient getters, plus 5 on the TaurusNetwork namespace)

These services provide domain models, validation, and simplified interfaces.

| Service | Access | Purpose |
|---------|--------|---------|
| `WalletService` | `client.wallets` | Wallet creation, retrieval, balance history |
| `AddressService` | `client.addresses` | Address management with signature verification |
| `RequestService` | `client.requests` | Transaction requests and approvals with ECDSA signing |
| `TransactionService` | `client.transactions` | Transaction queries and export |
| `BalanceService` | `client.balances` | Balance queries across assets |
| `CurrencyService` | `client.currencies` | Currency and blockchain information |
| `GovernanceRuleService` | `client.governanceRules` | Governance rules with signature verification |
| `WhitelistedAddressService` | `client.whitelistedAddresses` | Address whitelisting with 6-step verification |
| `WhitelistedAssetService` | `client.whitelistedAssets` | Asset/contract whitelisting |
| `AuditService` | `client.audits` | Audit log queries |
| `FeeService` | `client.fees` | Transaction fee information |
| `PriceService` | `client.prices` | Price data and history |
| `AirGapService` | `client.airGap` | Air-gap signing operations |
| `UserService` | `client.users` | User management |
| `GroupService` | `client.groups` | User group management |
| `VisibilityGroupService` | `client.visibilityGroups` | Visibility group management |
| `ConfigService` | `client.configService` | System configuration |
| `WebhookService` | `client.webhooks` | Webhook management |
| `TagService` | `client.tags` | Tag management |
| `AssetService` | `client.assets` | Asset information |
| `ExchangeService` | `client.exchanges` | Exchange integration |
| `FeePayerService` | `client.feePayers` | Fee payer management |
| `HealthService` | `client.health` | API health checks |
| `JobService` | `client.jobs` | Background job management |
| `StatisticsService` | `client.statistics` | Platform statistics |
| `TokenMetadataService` | `client.tokenMetadata` | Token metadata information |
| `EarnService` | `client.earn` | Rewards earned by addresses |

### Low-Level API Access

Only the generated APIs that no service wraps are reachable directly: `authenticationApi`,
`authenticationHMACApi`, `authenticationOIDCApi`, `authenticationSAMLApi`, `scimApi`,
`stewardApi`, and the chain-specific request APIs (`requestsADAApi`, `requestsALGOApi`,
`requestsContractsApi`, `requestsCosmosApi`, `requestsDOTApi`, `requestsFTMApi`,
`requestsHederaApi`, `requestsICPApi`, `requestsMinaApi`, `requestsNEARApi`,
`requestsSOLApi`, `requestsXLMApi`, `requestsXTZApi`). They return the generated DTOs as
received.

Every other generated API is private (removed from the public surface in 1.1.0). Each one
has a service beside it that maps the DTOs and, on the security paths, verifies signatures;
a raw call would skip both. For example, the raw governance API returns an unverified rules
container and the raw address-whitelisting API an unverified destination. Use the services
above; the Taurus-NETWORK ones are `client.taurusNetwork.participants`, `.pledges`,
`.lending`, `.settlements` and `.sharing`.

See [Services Reference](docs/SERVICES.md) for complete API documentation.

### Pagination

Every list returns a `pagination` value, the empty page included. Offset lists (wallets,
addresses, transactions, users, groups, fee payers, actions, whitelists) take `limit` +
`offset` and return `{limit, offset, totalItems, nextOffset, hasMore}`; every other list takes
`pageSize` + `cursor` and returns `{pageSize, nextCursor, hasMore, totalItems?}`. Page sizes
default to 20 and are capped at 100 (`ValidationError` above that). Continue with
`nextOffset` / `nextCursor` while `hasMore` is true — see [Concepts](docs/CONCEPTS.md#pagination).

## Basic Usage

### List Wallets

```typescript
import { Credentials, ProtectClient } from '@taurushq/protect-sdk';

const client = ProtectClient.create({
  host: 'https://api.protect.taurushq.com',
  credentials: Credentials.apiKey('your-api-key', 'your-api-secret-hex'),
  superAdminKeysPem: ['-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----'],
});

// List wallets, page by page (limit 1-100, default 20)
let offset = 0;
for (;;) {
  const { items: wallets, pagination } = await client.wallets.list({ limit: 50, offset });
  for (const wallet of wallets) {
    console.log(`${wallet.name}: ${wallet.currency} (${wallet.blockchain}/${wallet.network})`);
  }
  if (!pagination.hasMore) break;
  offset = pagination.nextOffset;
}

client.close();
```

### Create a Wallet

```typescript
const wallet = await client.wallets.create({
  blockchain: 'ETH',
  network: 'mainnet',
  name: 'Trading Wallet',
});
console.log(`Created wallet ID: ${wallet.id}`);
```

### Approve Transaction Requests

```typescript
import { ProtectClient, signData } from '@taurushq/protect-sdk';
import { createPrivateKey } from 'crypto';

// Load your private key
const privateKey = createPrivateKey({
  key: pemPrivateKey,
  format: 'pem',
});

// Get requests pending approval
const { requests } = await client.requests.listForApproval({ pageSize: 10 });

if (requests.length > 0) {
  // Approve with ECDSA signature
  const signedCount = await client.requests.approveRequests(requests, privateKey);
  console.log(`Approved ${signedCount} request(s)`);
}
```

### TaurusNetwork Operations

```typescript
// Get all participants
const participants = await client.taurusNetwork.participants.list();
for (const p of participants) {
  console.log(`Participant: ${p.name}`);
}

// Get my participant info
const me = await client.taurusNetwork.participants.getMyParticipant();
console.log(`My participant: ${me.participant?.name}`);

// List pledges
const { pledges } = await client.taurusNetwork.pledges.list();
for (const pledge of pledges) {
  console.log(`Pledge ${pledge.id}: ${pledge.status}`);
}

// List shared addresses
const { sharedAddresses } = await client.taurusNetwork.sharing.listSharedAddresses();
```

### Error Handling

```typescript
import {
  ProtectClient,
  APIError,
  IntegrityError,
  NotFoundError,
  RateLimitError,
} from '@taurushq/protect-sdk';

try {
  const wallet = await client.wallets.get(999999);
} catch (error) {
  if (error instanceof NotFoundError) {
    console.log('Wallet not found');
  } else if (error instanceof RateLimitError) {
    const delay = error.suggestedRetryDelayMs();
    console.log(`Rate limited, retry after ${delay}ms`);
    await new Promise(resolve => setTimeout(resolve, delay));
  } else if (error instanceof IntegrityError) {
    // Security error - DO NOT retry
    console.error(`Integrity verification failed: ${error.message}`);
  } else if (error instanceof APIError) {
    if (error.isRetryable()) {
      console.log(`Retryable error: ${error.message}`);
    } else {
      console.log(`Non-retryable error: ${error.message}`);
    }
  }
}
```

See [Usage Examples](docs/USAGE_EXAMPLES.md) for comprehensive examples.

## Build Commands

```bash
# Build and test (default) - USE THIS TO VERIFY CHANGES
./build.sh

# Build only
./build.sh build

# Run tests only
./build.sh test

# Run linter
./build.sh lint

# Code generation (OpenAPI + protobuf)
./build.sh generate

# Clean build artifacts
./build.sh clean
```

## Development

### Running Tests

```bash
# Run all unit tests (includes coverage)
./build.sh unit

# Run a specific test by name pattern
./build.sh unit-one "test-tpv1"

# Run a specific test case
./build.sh unit-one "should sign request"
```

### Integration Tests

Integration tests require environment configuration:

```bash
export PROTECT_INTEGRATION_TEST=true
export PROTECT_API_HOST="https://your-api-host.com"
export PROTECT_API_KEY="your-api-key"
export PROTECT_API_SECRET="your-hex-encoded-secret"

./build.sh integration
```

## Low-Level API Access

Only the 19 generated APIs that no service wraps stay reachable (see "Low-Level API Access"
above for the list). Each returns the generated DTOs as received:

```typescript
// Endpoints no service wraps: authentication, SCIM, Steward, chain-specific requests
const config = await client.scimApi.scimServiceGetScimServiceProviderConfig();
```

## License

This code is copyright (c) 2025 Taurus SA. It is released under the [MIT license](../LICENSE).
