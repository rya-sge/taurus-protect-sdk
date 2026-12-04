# Changelog

All notable changes to the Taurus-PROTECT SDKs (Go, Java, Python, TypeScript) are recorded in this
file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). A release covers
the whole repository, all four SDKs at once; changes that can break a caller are listed under
**Breaking** in each release.

## [1.1.0] - Unreleased

Changes since 1.0.0 (commit `1bbce52`).

### Breaking

- **Go:** requires Go 1.26.11 (`go.mod`), was 1.24. Go 1.24 and 1.25 are out of support, and with Go
  1.24.13 `govulncheck` finds 25 standard-library vulnerabilities that the SDK's code reaches
  (`net/http`, `crypto/tls`, `crypto/x509`, `net/url`), none with 1.26.11.
- **Python:** requires Python 3.11, was 3.9. Python 3.9 and 3.10 are out of support.
- **TypeScript:** requires Node.js 22, was 18. Node.js 18 and 20 are out of support.
- **TypeScript:** the package now has an `exports` map that exposes only its root entry point and
  `package.json`. Importing a file inside the package, such as
  `@taurushq/protect-sdk/dist/internal/openapi/apis/GovernanceRulesApi`, fails with
  `ERR_PACKAGE_PATH_NOT_EXPORTED`: those files are the generated client, which returns unverified
  data.
- **Python:** `requests.list` and `requests.get_for_approval` return a `RequestListResult`
  (`requests`, `pagination`, `excluded_unverified`), was a `(requests, page)` tuple.
- **All four SDKs:** a request list whose rows ALL fail metadata verification raises the SDK's
  integrity error instead of returning an empty page.
- **Go:** a single read whose reply carries nothing now returns a 404 `*APIError`
  (`errors.Is(err, protect.ErrNotFound)`, not retryable), the same error the server returns for
  a missing entity. `GetWhitelistedAsset`, `GetWhitelistedAssetEnvelope`, `GetCurrency`,
  `GetRules`, `GetRulesByID`, `GetRulesProposal`, `GetAddressProofOfReserve`,
  `GetWhitelistedContractAttribute`, `GetTenantConfig` and `GetPortfolioStatistics` returned
  `(nil, nil)`; 15 other reads (and the two verification seams behind the request and address
  creates and lists) returned an untyped `"… not found"` error. A caller checking for
  a `nil` result must check the error instead.
- **TypeScript:** model fields the server never sends are removed, since they were always
  `undefined`: `Currency.isNative`, `isDisabled`, `price`, `priceCurrency` (use `enabled`);
  `Webhook.secret`, `failureCount`, `lastFailureMessage`; `AuditTrail.entityId`,
  `description`, `ipAddress`. `Currency.isDisabled` read as "not disabled" even for a disabled
  currency.
- **Python:** five models are rebuilt to what the API returns, the Go / Java / TypeScript shape; their
  old fields were never filled. `FeeEstimate` is replaced by `Fee` (`currency_id`, `value`, `denom`,
  `currency_info`, `update_date`) and `fees.estimate()` is removed; `Validator` by `ETHValidatorInfo`;
  `StakingInfo` by `StakeAccount` (`get_staking_info` returns it, or `None`); `Exchange` and
  `Blockchain` take the wire fields (`Blockchain.symbol` is the symbol, `name` the display name).
- **Python:** `Transaction` takes the wire fields, the Go shape. `wallet_id`, `address_id`,
  `block_hash` and `confirmations` are removed (the API has none of them); `created_at` is replaced by
  `reception_date`. `ActionTrail.user_id` is removed (an action trail has no user). The module-level
  `asset_from_dto` / `assets_from_dto` of `services/asset_service.py` are removed; no SDK code called
  them.
- **Python:** more models take the wire fields; the fields removed were never filled. `Audit` has
  the Go `AuditTrail` shape (`user` as an `AuditUser`, `entity`, `action`, `sub_action`, `details`,
  `creation_date`; `type`, `timestamp` and `description` are removed). `UserDevicePairing` keeps
  only `pairing_id`; `UserDevicePairingInfo` is `(pairing_id, status, api_key)`.
  `CryptoPunkMetadata.attributes` is a string, as on the wire. `AssetBalance` (balances endpoint)
  loses `wallet_id` and `address_id`, `ParticipantAttribute` its dates, `FATokenMetadata` its
  `description`, `LendingAgreementTransaction` its `status`. `user_devices.list()` and
  `user_devices.get()` are removed: there are no such operations, so one always returned an
  empty page and the other always raised.
- **Python:** `fiat.get_base_currency()` raises `NotFoundError` when no base currency is configured;
  it returned a USD it made up.
- **Python:** Taurus-NETWORK `SettlementAssetTransfer` is `(currency_id, amount,
  source_shared_address_id, destination_shared_address_id)`, `SettlementClip` has
  `first_leg_transactions` / `second_leg_transactions`, `SharedAddress` has `internal_address_id` and
  `trails`, and `CurrencyCollateralRequirement.percentage` is `ratio`.
- **Python:** the Taurus-NETWORK pledge writes return what the server sends, as in the other three
  SDKs: `create_pledge` a `CreatePledgeResult` (`pledge`, `pledge_action_id`),
  `add_pledge_collateral` an `AddPledgeCollateralResult`, `withdraw_pledge` and
  `initiate_withdraw_pledge` a `WithdrawPledgeResult` (`pledge_withdrawal_id`,
  `pledge_action_id`), `unpledge` an `UnpledgeResult`. They returned tuples of a pledge (or
  withdrawal) and an action the replies never carry (see **Fixed**).
- **Python:** `FeePayer` and `Job` now have the same shape as in the other three SDKs.
  `FeePayer` drops `address`, `balance`, `status` and `updated_at` (never sent; `status`
  always read `"active"`) and gains `tenant_id`, `name` and `fee_payer_info`. `Job` drops
  `type`, `timestamp` and `description` (never sent) and gains `statistics`.
- **TypeScript:** 42 raw generated-API getters are removed: 37 on `ProtectClient`
  (`walletsApi`, `addressesApi`, `requestsApi`, `pricesApi`, `assetsApi`, …) and the 5 on
  `client.taurusNetwork` (`participantApi`, `pledgeApi`, `lendingApi`, `settlementApi`,
  `sharedAddressAssetApi`). Each has a service beside it that maps the data and, on the security
  paths, verifies it; a raw call skipped both, returning addresses, request metadata and prices
  nothing had checked. Use the services (`client.wallets`, `client.taurusNetwork.participants`,
  …). The 19 getters for endpoints no service wraps stay: authentication, SCIM, Steward and the
  chain-specific request APIs. See `taurus-protect-sdk-typescript/docs/SDK_OVERVIEW.md`,
  "Raw API access".
- **Java:** `ProtectClient.getOpenApiClient()` is removed. It gave access to the generated client,
  which skips every verification the services perform (for example, reading the governance rules
  without checking the SuperAdmin signatures). Use the services instead; see
  `taurus-protect-sdk-java/docs/SDK_OVERVIEW.md`, "Raw API access was removed".

### Added

- **Python:** a unit test fails when a mapper reads a field name its generated type does not have
  (`tests/unit/test_mapper_wire_names.py`); the findings it started with are allowlisted and listed
  in `TODOS.md`.
- **Python:** `Transaction` gains `unique_id`, `transaction_id`, `type`, `network`,
  `amount_main_unit`, `fee_main_unit`, `confirmation_block`, `is_confirmed`, `reception_date` and the
  `sources` / `destinations` lists (`TransactionAddressInfo`: address, label, amounts, internal or
  whitelisted address id). `RequestTrail.request_status` and `ActionTrail.comment` are mapped.
- **Python:** `ParticipantAttribute.owner`; `LendingAgreementTransaction` gains the Go fields
  (agreement id, main-unit amount, currency, request, transaction id, hash and block, update time);
  `SharedAsset` gains name, symbol, decimals, token id, kind, its dates and `trails`
  (`SharedAssetTrail`).
- **All four SDKs:** `docs/COMPATIBILITY.md`, which Taurus-PROTECT versions SDK 1.0.0 and 1.1.0 work
  with: full from 3.56 (both call the same 187 endpoints), partial before, with the methods each
  older version lacks. A summary table is in the README.
- **Go:** a migration guide for code written against 1.0:
  `taurus-protect-sdk-go/docs/MIGRATION_1.1.md`, with a table of every Go change that affects it.
- **Go:** `RequestResult.ExcludedUnverifiedRequests`, the excluded requests with the reason each
  failed verification (see **Deprecated**).
- **Java, Python, TypeScript:** request lists report the rows they drop for failing metadata
  verification on the result, as `{id, reason}` (`getExcludedUnverified()`,
  `excluded_unverified`, `excludedUnverified`), as Go did. They were only logged, so a caller
  could not tell a filtered page from a complete one. Pinned for all four by
  `scripts/resources/request-list-exclusion-vectors.json`.
- **Go:** `ListWalletsOptions.Currencies` searches several currencies in one request (validatord
  accepts up to 10). It takes precedence over `Currency`, as `currencies` does in TypeScript.
- **Java:** `WalletService.getWallets(limit, offset, excludeDisabled, blockchain, network)` filters
  wallets by chain, as the other three SDKs already could.
- **Go, Python, TypeScript:** `SignedRequest.attributes` (`id`, `key`, `value`, `contentType`), which
  can carry the on-chain hash as `transaction_hash` on chains such as Canton and ICP. Go maps it since
  PR #16; Java already did; all four SDKs now expose it.
- **CI:** a GitHub Actions workflow per SDK (`.github/workflows/`). Go runs its unit tests and
  `go vet` on Linux, Windows and macOS; Java, Python and TypeScript run their unit tests on the oldest
  and newest supported release (JDK 8 and 25, Python 3.11 and 3.15, Node.js 22 and 26). Lint, the
  vulnerability check, the 32-bit Go build and the docs check run once, on Linux.
- **Go:** `./build.sh vuln` runs `govulncheck` (pinned v1.10.0) and fails on a reachable known
  vulnerability, standard library included.
- **Shared test vectors:** `list-request-vectors.json` checks the wallet `blockchain` and `network`
  filters on the wire in all four SDKs (280 vectors, was 278).
- **Go:** a test that every `ListWallets` filter reaches the request under its own name.
- `.gitattributes` keeps LF line endings for shell scripts and `go.mod`, so a Windows checkout can
  run `build.sh` from Git Bash.
- **CI:** `./build.sh gates` in each SDK runs exactly the steps of that SDK's CI `gates` job, and the
  four workflows now call it, so a local run and CI cannot drift. `scripts/gates/docker.sh
  <go|java|python|typescript|all>` runs it in a pinned Docker image (official `golang`, `maven` on
  Temurin 21, `python`, `node`, at the CI versions, pinned by digest), so no local Go, JDK, Node or
  Python is needed; downloads are cached in `~/.cache/taurus-sdk-gates`.
- **CI:** a `Repository checks` workflow runs the gates that span all four SDKs, which no CI job ran:
  the signing-site inventory (`scripts/signing-sites/check.py`) and the cross-SDK API surface
  (`scripts/api-surface/generate.sh all check`, with the differ's self-test). Both are in
  `scripts/gates/repo.sh`, which `scripts/gates/docker.sh repo` also runs.

### Changed

- **Java, Python, TypeScript:** governance base64 (rules containers, signatures) is decoded by
  Go's rule: padding required, only CR and LF may wrap lines, any other character rejected.
  Java accepted unpadded input, and all three ignored spaces, tabs and other whitespace that Go
  rejects, so the four SDKs could read one string differently. Pinned for all four by
  `scripts/resources/strict-base64-vectors.json`.
- **Go:** `./build.sh lint` runs a pinned golangci-lint (v2.15.0) instead of skipping when none is
  installed; `build.sh` reads the minimum Go version from `go.mod` and compares patch versions.
- **Java:** `./build.sh lint` runs the static analysis as CI does: it installs the modules first, then
  runs Checkstyle, PMD and SpotBugs on the client module. It ran them on the whole reactor without
  installing, so its result differed from CI's. It stops on JDK 25 or later, where PMD 7.0.0 and
  SpotBugs 4.8.6 cannot read the class files and PMD reports about 84 false violations.
- **Python:** `build.sh` enforces the minimum Python version; it was declared but never checked.
  `PYTHON_SDK_VENV` puts its virtual environment outside the checkout (default `.venv`); the
  API-surface extractor reads it too.
- **Python:** the license is declared as the SPDX expression `license = "MIT"`, and the build needs
  setuptools 77 or later. The old form is deprecated by setuptools, which stops building it after
  2027-02-18.
- **TypeScript:** ESLint 10 with a flat config (`eslint.config.mjs`), was ESLint 8, which is no longer
  supported; `typescript-eslint` 8 replaces the two `@typescript-eslint/*` v6 packages.
- **TypeScript:** errors rethrown from a `catch` now carry the original error as `cause` (key decoding
  and whitelist payload parsing); the messages are unchanged.
- **TypeScript:** `@types/node` 22, matching the Node.js 22 minimum.

### Deprecated

- **Go:** `RequestResult.ExcludedUnverified` (`[]string`, the excluded request ids). It keeps its
  type and its ids, so 1.0 code still compiles; use `ExcludedUnverifiedRequests`
  (`[]model.ExcludedRequest`: `ID`, `Reason`). It will be removed in the next major version. See
  `taurus-protect-sdk-go/docs/MIGRATION_1.1.md`.
- **Java:** `ProtectClient.getOpenApiClient()` was deprecated, then removed in this same release (see
  **Breaking**).

### Removed

- **TypeScript:** the `module` field of `package.json`, which pointed at `dist/index.mjs`, a file the
  build never produced.

### Fixed

- **Go, Java, Python, TypeScript:** when the verified re-read behind the asset-holders list returned
  the same id twice, Go, Java and Python kept the last copy, so the server's row order decided which
  address was believed. The id is now excluded, with the reason "row <id> was returned more than
  once", as TypeScript already did. The whitelisted-address approval re-read kept the last copy in
  all four; an approval whose re-read repeats an id now refuses to sign it. Pinned by `scripts/resources/asset-holder-vectors.json`.
- **Python:** `fees.list()` always returned `[]` (it matched rows on a field they do not have).
  `create_settlement` sent each asset without its currency and addresses, and `create_lending_offer`
  sent the collateral ratio under a name the API ignores; both now send the wire names. Settlement
  clips, shared-address history and collateral requirements read as empty; they now read the reply.
- **Python:** `Transaction.block_height` and the transaction's reception time were always empty (read
  from names the API does not send); the timestamps of request and action trails, and the time and
  actor of the three pledge trails, were always empty, and an action trail's status too. They now
  read the reply.
- **Python:** these read names the API does not send, and were always empty: every field of an
  audit entry but its id; every field of a balance-history point and of an NFT collection
  balance; a CryptoPunk's index, image and attributes; a participant attribute's `shared` flag; a
  lending offer's `currency_id`; a shared asset's `whitelisted_contract_id`; a whitelisted asset's
  `created_at` (now from its "created" trail). An asset balance's `currency_id` held the currency
  name. Both `get_base_currency()` methods returned an empty currency for every reply; they now
  return the configured one.
- **All four SDKs:** the README license link pointed to a `LICENSE` file in the SDK directory, which
  does not exist; it points to the repository's.
- **Python:** the five Taurus-NETWORK pledge writes raised a 500 after every SUCCESSFUL call: they
  required an `action` (and mostly a `result`) the replies do not carry. The error was retryable, so a
  caller who retried wrote twice. `unpledge` also never reached the server: the generated call
  requires a body it was not given.
- **Python:** `create_lending_agreement`, `create_lending_offer` and `create_settlement` returned `""`
  instead of the new id, and `fiat.list_providers` always returned `[]`: each read a reply field
  that does not exist.
- **Python:** a defect in the SDK (`TypeError`, `AttributeError`, `KeyError`, …) is raised as itself.
  It came back as `ServerError(500)`, which `is_retryable()` reports as retryable. Only HTTP and
  transport failures are mapped now.
- **Python:** `visibility_groups.get` raises when the group's users cannot be loaded. It returned the
  group with no users, which read as a group that has none.
- **Python:** `client.fee_payers.get(id)` raised `NotFoundError` for every fee payer: it read
  the reply's `result`, which does not exist (the field is `feepayer`), and then mapped the reply
  itself, which has no id.
- **TypeScript:** `User.updatedAt` and `Group.updatedAt` were always `undefined`: the mapper
  read names the server never sends (the field is `updateDate`). The currency, webhook, user,
  group, tag and audit mappers now read their rows through the generated types, so a field the
  server does not send no longer compiles.
- **Python:** an error the SDK raises about a response or its own configuration
  (`IntegrityError`, `WhitelistError`, `RequestMetadataError`, `ConfigurationError`, or a
  `ValueError` for a bad argument) now reaches the caller unchanged from every service. About
  180 service methods each listed which errors to let through, and some lists missed these, so
  they came back as `ServerError(500)`, which `is_retryable()` reports as retryable. The list is
  now defined once, as in TypeScript. Nine methods also stopped letting transport errors
  escape unmapped: they now come back as `APIError`s.
- **Java, Python:** encoding a governance rules container could silently weaken a whitelisting
  rule before it is signed. Java encoded a source with an empty (non-null) `raw` as an empty
  cell, which reads as "match any source"; Python encoded a source of a type it does not model
  without its payload, dropping the restriction. Java now ignores an empty `raw`, as the other
  three SDKs do, and Java and Python refuse a typed source of an unknown type, as Go and
  TypeScript do. A source decoded from the wire keeps its exact bytes, pinned by two new vectors
  in `scripts/resources/governance-lossless-vectors.json`.
- **Go, TypeScript:** listing addresses right after creating one no longer fails. Address creation
  is asynchronous, so a page can hold an address whose string is not generated yet; Go's
  `ListAddresses` and `AssetService.GetAssetAddresses`, and TypeScript's
  `assets.getAssetAddresses`, failed the whole page on it, where Java and Python returned it with
  its status. They now verify each row through the same single-address check as the other paths:
  a non-empty address still needs a verifying HSM signature.
- **Java:** the build failed from a fresh Maven repository: `maven-source-plugin` had no version, and
  Maven Central's newest release is a Maven 4 beta. It is now pinned to 3.4.0.
- **CI:** the Java workflow caches the Maven repository; Maven Central rate-limited (HTTP 429) runners
  that downloaded every dependency on each job.
- **CI:** the Java static-analysis job (Checkstyle, PMD, SpotBugs) runs on JDK 21. On JDK 25, PMD 7.0.0
  cannot read the JDK's class files and reported 84 false violations.
- **Docs:** the four READMEs no longer give `pip install taurus-protect-sdk`, `npm install` /
  `yarn add @taurushq/protect-sdk` or `go get` as the way to install. None of the SDKs is
  published on PyPI, npm or Maven Central, and no Go version is tagged, so those commands failed
  (or, for Go, fetched an untagged 1.0.0 snapshot). Each README now says so and installs from
  source: `pip install -e .`, `npm run build` then an install by path, `mvn clean install`, and a
  Go `replace` directive to a local clone.

### Security

- Go standard-library vulnerabilities, TypeScript deep imports and Java raw API access: see
  **Breaking**.

## [1.0.0] - 2026-09-25

Everything up to and including commit `1bbce52` (pull request #15).

1.0.0 is the version the packages declared at that commit: `version = "1.0.0"` in
`taurus-protect-sdk-python/pyproject.toml` and `"version": "1.0.0"` in
`taurus-protect-sdk-typescript/package.json`. The Java `pom.xml` said `1.0-SNAPSHOT`, and the Go module
has no version field (a Go module takes its version from a git tag, and none exists yet).

### Added

- **Four SDKs** for the Taurus-PROTECT API in Go, Java, Python and TypeScript (PR #5): 44 services in
  each (39 core and 5 Taurus Network), generated OpenAPI and protobuf clients, and client-side
  verification of the data the platform signs.
- **Postman collections** for HMAC and bearer authentication (PR #7).
- **Missing protobuf definitions** and the sources generated from them (PR #9).
- **Typed governance rules** (PR #13): a lossless `DecodedRulesContainer`, a typed `RuleCell` union
  (36 cell types) with its codec, the proposal lifecycle (update, approve, reject), a single
  `Credentials` type for API-key and bearer authentication, price signature verification and the
  per-group whitelist threshold. Shared test vectors keep the four SDKs byte-for-byte aligned (rule
  cells, lossless decoding, verification behaviour, signed fixtures, authorization errors).
- **Pagination contract** (PR #15): the same page sizes (default 20, maximum 100), offset and cursor
  rules in all four SDKs, pinned by shared vectors (`pagination-vectors.json`,
  `list-request-vectors.json`); data the client does not know (fields, enum values) no longer fails a
  decode (`decode-tolerance-vectors.json`); a new Earn service.

### Changed

- **Resilience and security pass** (PR #14): both transports refuse redirects and pin the API host,
  so a redirect cannot obtain a signed request for another host; whitelist verification parses the
  payload the matched signature covered, not the one delivered; every signing call site is listed in
  an inventory and checked (`scripts/signing-sites/`); pledge approvals verify before signing; the Go
  generated client rejects a successful reply with an empty body instead of returning nil.
- Repository cleanup (PR #6) and documentation updates.

### Known issues

Defects present in 1.0.0, found after its release, each fixed in [1.1.0](#110---unreleased) (see
its **Fixed** and **Breaking** sections). Several date from the first commit of the SDKs
(`db3a510`, 2026-02-11). The wrong field names went unnoticed because the tests fed the same made-up
names (through `SimpleNamespace` objects or bare mocks) instead of replies shaped like the API's, so
the suites passed while the code read nothing from real replies.

**Python**

- `fees.list()` always returned `[]`, and `fees.estimate()` an empty estimate: `FeeEstimate` has
  low/medium/high tiers and gas fields the API does not return, and rows were matched on a
  `currency` field they do not have.
- `Validator`, `StakingInfo`, `Exchange` and `Blockchain` read fields the API does not return, so
  most of their fields were always empty (`Blockchain.name` held the symbol).
- `FeePayer.address`, `balance` and `updated_at` were always empty and `status` always read
  `"active"`; `Job.type`, `timestamp` and `description` were always empty, and the job statistics
  were dropped.
- `fee_payers.get(id)` raised `NotFoundError` for every fee payer.
- `Transaction.block_height` and `created_at` were always empty, and `wallet_id`, `address_id`,
  `block_hash` and `confirmations` have no field in the reply; the timestamps of request, action and
  pledge trails, the actor of pledge trails and the status of action trails were always empty.
- Always empty as well: audit entries (all but the id), balance-history points, NFT collection
  balances, CryptoPunk metadata, a participant attribute's `shared`, a lending offer's
  `currency_id`, a shared asset's `whitelisted_contract_id`, a whitelisted asset's `created_at`;
  both `get_base_currency()` returned an empty currency, and `fiat.get_base_currency()` a USD it
  made up when none was configured. `user_devices.list()` always returned an empty page and
  `user_devices.get()` always raised.
- The Taurus-NETWORK pledge writes (`create_pledge`, `add_pledge_collateral`, `withdraw_pledge`,
  `initiate_withdraw_pledge`, `unpledge`) raised a retryable 500 after every successful call, so a
  retry wrote twice; `unpledge` never reached the server.
- `create_lending_agreement`, `create_lending_offer` and `create_settlement` returned `""` instead
  of the new id; `fiat.list_providers` always returned `[]`.
- `create_settlement` sent each asset without its currency and shared addresses, and
  `create_lending_offer` sent the collateral ratio under a name the API ignores.
- Settlement clips, shared-address history and collateral requirements always read as empty.
- An unexpected error inside the SDK (a `TypeError`, for example) was reported as a retryable
  `ServerError(500)`.
- `visibility_groups.get` returned a group with no users when its users could not be loaded.

**TypeScript**

- `Currency.isNative`, `isDisabled`, `price` and `priceCurrency`, `Webhook.secret`,
  `failureCount` and `lastFailureMessage`, and `AuditTrail.entityId`, `description` and
  `ipAddress` were always `undefined`; `Currency.isDisabled` read as "not disabled" for a disabled
  currency. `User.updatedAt` and `Group.updatedAt` were always `undefined`.

**Go**

- Ten single reads (`GetCurrency`, `GetRules`, `GetWhitelistedAsset`, …) returned `(nil, nil)` when
  the reply carried nothing, and fifteen others an untyped `"… not found"` error, instead of a
  typed not-found.

**Java, Python, TypeScript**

- Request lists dropped the requests that failed verification without reporting them on the
  result (only in the log), and no SDK raised an error when every request on a page failed.

**Go, Java, Python, TypeScript**

- When the verified re-read behind the asset-holders list, or behind a whitelisted-address
  approval, returned the same id twice, the last copy was used, so the server's row order decided
  which row was believed. TypeScript excluded the id from the holders list, but its approval kept
  the last copy too.

### Initial repository (2025-06)

- First version, MIT license, usage and organisation documentation, and code owners (PR #1, PR #4).
