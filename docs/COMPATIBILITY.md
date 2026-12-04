# Taurus-PROTECT compatibility

Which Taurus-PROTECT platform versions the SDK works with, for SDK 1.0.0 and SDK 1.1.0, all four
languages.

## Summary

SDK 1.0.0 and SDK 1.1.0 call **exactly the same 187 API endpoints** (Go 177, Java 144, Python 163,
TypeScript 180), so they have the same platform compatibility. 1.1.0 changes what the SDK does
with replies (verification, error types, result shapes), not which endpoints it calls.

| Taurus-PROTECT | SDK 1.0.0 | SDK 1.1.0 | Endpoints the SDK calls that this version does not document |
|---|---|---|---|
| **3.58** | Full ¹ | Full ¹ | 1 (the undocumented fiat-provider entities list ¹) |
| **3.56** | Full ¹ | Full ¹ | 1 (same) |
| 3.54 | Partial | Partial | 4: the v2 asset and price queries, plus ¹ |
| 3.52 | Partial | Partial | 5: as 3.54, plus the v2 asset operations list |
| 3.50 | Partial | Partial | 6: as 3.52, plus the Earn rewards list |
| 3.48 | Partial | Partial | 7: as 3.50, plus the Taurus-NETWORK settlement replace |
| 3.46, 3.44 | Partial | Partial | 30: as 3.48, plus 23 Taurus-NETWORK lending and settlement, air-gap and Solana stake-account endpoints |
| 3.42 | Partial | Partial | 38 |
| 3.40 | Partial | Partial | 41 |
| 3.38 | Partial | Partial | 45 |

¹ `GET /api/rest/v1/fiat_providers/entities` (the SDK's `ListFiatProviderEntities` /
`listFiatProviderEntities` / `list_fiat_provider_entities`) is in the SDK's API schema, taken from
validatord, but in **no** published documentation version, 3.58 included. It cannot be confirmed
from the documentation; check it on your instance before relying on it.

**Full** means every endpoint the SDK calls is documented in that version. **Partial** means the
SDK builds and connects, and every method works except those whose endpoint the version does not
have: calling one of those fails with an error from the server. Use **3.56 or newer**
for the whole SDK.

No endpoint the SDK calls is marked deprecated in the 3.58 documentation.

## What needs which version

Every endpoint the SDK calls that a version older than 3.56 does not document, by the first
documentation version that has it, with the SDK methods that depend on it.

| First documented in | Endpoints | SDK methods affected (Go / Java / Python / TypeScript) |
|---|---|---|
| never (see ¹) | `GET /v1/fiat_providers/entities` | `ListFiatProviderEntities` / `listFiatProviderEntities` / `list_fiat_provider_entities` / `listFiatProviderEntities` |
| **3.56** | `POST /v2/prices/query` | `ListPrices` / `getPrices` / `get_current` / `prices.list` |
| **3.56** | `POST /v2/assets/query` | `QueryAssets` / `queryAssets` / `query_assets` / `queryAssets` |
| **3.56** | `POST /v2/assets/{id}/addresses/query` | `QueryAssetAddresses` / `queryAssetAddresses` / `query_asset_addresses` / `queryAssetAddresses` |
| 3.54 | `GET /v2/assets/{id}/operations` | `ListAssetOperations` / `listAssetOperations` / `list_asset_operations` / `listAssetOperations` |
| 3.52 | `GET /v1/earn/rewards` | `ListRewards` / `listRewards` / `list_rewards` / `listRewards` |
| 3.50 | `POST /v1/tn/settlements/{id}/replace` | `ReplaceSettlement` / (not wrapped) / `replace_settlement` / `replace` |
| 3.48 | 19 Taurus-NETWORK lending (offers, agreements, attachments, approval queue, repay, update, cancel) and settlement (create, get, list, approval queue, cancel) endpoints, plus pledge reject | The Taurus-NETWORK lending and settlement services, `RejectPledge` |
| 3.48 | `POST /v1/airgap/outgoing`, `POST /v1/airgap/incoming` | The air-gap service |
| 3.48 | `GET /v1/staking/stake_accounts` | The Solana stake-accounts list of the staking service |
| 3.44 | 7 fiat-provider read endpoints (providers, accounts, counterparty accounts, operations) and `GET /v1/staking/eth/{network}/validators` | The fiat-provider service; `GetETHValidatorsInfo` (staking) |
| 3.42 | Pledge update and initiate-withdraw, `GET /v1/users/{id}` | `UpdatePledge`, `InitiateWithdrawPledge`, `GetUser` |
| 3.40 | Shared whitelisted assets (list, share, unshare), CryptoPunks token metadata | The Taurus-NETWORK sharing service's asset methods, `GetCryptoPunkMetadata` |

Java wraps fewer Taurus-NETWORK write endpoints than the other three SDKs, so it depends on fewer
of the 3.48 endpoints (6 missing in 3.48, against 7 for Go, Python and TypeScript).

| Taurus-PROTECT | Go | Java | Python | TypeScript |
|---|---|---|---|---|
| 3.58, 3.56 | 1 | 1 | 1 | 1 |
| 3.54 | 4 | 4 | 4 | 4 |
| 3.52 | 5 | 5 | 5 | 5 |
| 3.50 | 6 | 6 | 6 | 6 |
| 3.48 | 7 | 6 | 7 | 7 |
| 3.46, 3.44 | 30 | 15 | 30 | 30 |
| 3.42 | 34 | 23 | 34 | 38 |
| 3.40 | 37 | 24 | 37 | 41 |
| 3.38 | 41 | 24 | 41 | 45 |

(Endpoints each SDK calls that the version does not document.)

## Limits of this check

- **Documented is not the same as present.** The check compares the SDK against the published
  API reference of each version. An endpoint can exist on a server before it is documented; the
  jump at 3.48 (23 Taurus-NETWORK, air-gap and staking endpoints) may partly be documentation
  catching up. When a method matters on an older instance, try it there.
- **Versions covered:** documentation 3.38 to 3.58, scraped on 2026-11-20 (3.58 was the default
  version then). The 3.52 scrape lacks the Taurus-CAPITAL pages; the SDK calls none of them, so
  its 3.52 row is not affected.
- **Endpoints, not fields.** It checks that each endpoint exists, not that an older version
  returns every field the SDK reads. Replies are decoded leniently (an unknown or missing field
  does not fail the decode), but a field an older version does not send reads as empty.
- Authentication is not version-dependent here: the SDK uses HMAC `TPV1` or a bearer token you
  supply (including the v2 short-lived tokens, available from 3.54), never the token endpoints
  itself.

## How it was computed

On 2026-12-03, for SDK 1.0.0 (commit `1bbce52`) and SDK 1.1.0 (branch `dev`):

1. List the operations of the SDK's API schema (`scripts/resources/swagger/apis.swagger.json`)
   with their method and path.
2. Keep those the hand-written code of each SDK calls, under the generated method name of each
   language (Go `WalletServiceGetWalletsV2`, Java and TypeScript `walletServiceGetWalletsV2`,
   Python `wallet_service_get_wallets_v2`). Generated code and tests are excluded.
3. Compare each (method, path) with the endpoint list of every documentation version
   (https://docs.taurushq.com/protect-capital, API reference), path parameters normalised.

Re-run it when the SDK starts calling a new endpoint or a new Taurus-PROTECT version is
published, and update both tables.
