# TODOs

Deferred work from the 2026-09-03 cross-SDK alignment pass (see
[`docs/SDK_ALIGNMENT_REPORT.md`](docs/SDK_ALIGNMENT_REPORT.md)). Each entry carries enough
context to pick up cold.

## Release 1.1.0 summary

What was wrong in 1.0.0 (commit `1bbce52`) and how 1.1.0 fixes it, then what is still open.
[`CHANGELOG.md`](CHANGELOG.md) has the full detail; this is the overview. Every open item is
an entry below.

### Fixed in 1.1.0

| SDK | Problem in 1.0.0 | Fix in 1.1.0 |
|---|---|---|
| All four | When the verified re-read behind the asset-holders list or a whitelisted-address approval returned an id twice, the last copy was used (TypeScript excluded it from the holders list only) | The id is excluded with "row <id> was returned more than once", and an approval refuses to sign it; one helper per SDK in the shared by-id readers; `asset-holder-vectors.json` |
| All four | A request list whose rows all failed verification returned an empty page; Java, Python and TypeScript only logged the rows they dropped | All-dropped page raises the integrity error; exclusions returned as `{id, reason}` on the result, built in one seam per SDK; `request-list-exclusion-vectors.json` |
| Java, Python, TypeScript | Governance base64 decoded leniently (Java accepted unpadded input; all three skipped spaces and tabs), so the SDKs could read one string differently | Strict decoding by Go's rule (padding required, only CR/LF stripped); `strict-base64-vectors.json` |
| Java, Python | Encoding a rules container could weaken a whitelisting rule before signing: Java encoded an empty `raw` source as "match any", Python dropped the payload of an unknown source type | Java ignores an empty `raw`; both refuse a typed source of an unknown type; two vectors in `governance-lossless-vectors.json` |
| Go | Built with Go 1.24: `govulncheck` found 25 reachable standard-library vulnerabilities | Requires Go 1.26.11; `./build.sh vuln` runs `govulncheck` and fails on a reachable one |
| Go | Ten single reads returned `(nil, nil)` on an empty reply, fifteen an untyped "not found" | A typed 404 `*APIError` (`errors.Is(err, protect.ErrNotFound)`) |
| Go, TypeScript | Listing addresses right after creating one failed the page (an address still being generated has no string yet) | Each row goes through the single-address check: an empty address passes, a non-empty one needs a verifying HSM signature |
| TypeScript | Deep imports and 42 raw generated-API getters returned data nothing had verified | `exports` map exposes the root only; the getters a service wraps are removed |
| Java | `getOpenApiClient()` gave access to the generated client, skipping every verification | Removed |
| Python | ~180 service methods each listed which errors to pass through; some missed `IntegrityError` and others, and any SDK defect came back as a retryable `ServerError(500)` | One pass-through list in `_handle_error`; only HTTP and transport failures are mapped |
| Python | Many mappers read names the API never sends: fees, transactions, trails, audits, balance history, NFT and Taurus-NETWORK models were empty; `fee_payers.get` always raised | Mappers read the generated types; models rebuilt to the wire shape; `test_mapper_wire_names.py` fails on a new invented name |
| Python | The five pledge writes raised a retryable 500 after every successful call (a retry wrote twice); three creates returned `""` | They read what the replies carry and return the server's ids |
| TypeScript | Model fields the server never sends were always `undefined` (`Currency.isDisabled` read "not disabled" for a disabled currency) | Removed; mappers read rows through the generated types |
| All four | Unsupported runtimes: Go 1.24, Python 3.9, Node.js 18 | Go 1.26.11, Python 3.11, Node.js 22 |
| CI | No CI; Java's build failed from a fresh Maven repository (`maven-source-plugin` unpinned) | One workflow per SDK; plugin pinned to 3.4.0; Maven cache against HTTP 429; Java gates run on JDK 21, since PMD 7.0.0 cannot read JDK 25 classes |

### Still open after 1.1.0

| Entry | Who can close it | Blocked on |
|---|---|---|
| A uniformly stale rules container is undetectable | validatord | A ruleset identity on `GetRules` and the whitelist replies |
| TPV1's canonical string is not injective (TPV2) | validatord, then all four SDKs | A versioned canonicalisation |
| TaurusNetwork `ProofOfOwnership` is never verified | validatord, then SDKs | Where the signing key comes from |
| Trust anchors for ProofOfReserve and SharedAddress | validatord, then SDKs | Caller-chosen challenges; key provenance |
| validatord: the approval queue ignores `externalRequestIDs` | validatord | A tg-validatord change |
| Asset holders are matched on the exact address string | SDKs | validatord opening the endpoint beyond Canton |
| Rules-container cache is shared across callers under a bearer token provider | SDKs | Confirming whether `GetRules` is role-gated |
| Stale shared swagger | SDKs (codegen) | Regenerating all four together, or recording that the spec leads them |
| Codegen is not byte-reproducible | Tooling | Nothing |
| Java: unforgeable witness for verified envelopes | Java | Extracting the verifiers (next row) |
| Extract Java's whitelist verification into verifier classes | Java | Nothing |
| Java's TaurusNetwork services are thinner than the peers | Java | Nothing |
| Revisit address/asset verifier duplication | All four | Nothing (an evaluation) |
| Promote the rich-container fixture to a shared vector | All four | Nothing |
| GetAddresses attribute filters and NFT selector | All four | Nothing |
| Adopt the whitelisted-address export endpoint | All four | Nothing |
| Paged operations missing from some SDKs | Some SDKs | Nothing |
| Paged operations no SDK wraps | All four | A caller that needs one |
| Revive or retire the Python lint gate | Python | A decision |

---

## Java: give the verified envelopes an unforgeable witness

**What:** Have `WhitelistedAssetVerifier` / `WhitelistedAddressVerifier` (once extracted —
see the entry below) return a `VerifiedWhitelistedAsset` / `VerifiedWhitelistedAddress`
value with private fields, and have the envelopes hold that instead of exposing a public
`markVerified`.

**Why:** the *exploitable* half is already closed. `setVerifiedWhitelistedAsset(asset)` and
`setVerifiedWhitelistedAddress(address)` were public and flipped the same `isInitialized`
gate the getters check, so a caller could construct an envelope, inject a fabricated
value, and read it back with no exception — a "verified" marker returning attacker-chosen
data. Both are now `markVerified(rulesContainer)`, which **derives** the value from the
envelope's own signed payload, so forging the marker is possible but useless (the property
Go's `helper.VerifiedAsset` has). What remains is that `markVerified` must be *public*,
because the services live in another package — so the marker can still be flipped, just
not usefully.

**Context:** `SignedWhitelistedAssetEnvelope.markVerified` and its address peer carry the
reasoning inline. `VerifiedEnvelopeDerivationTest` pins the derivation, including that a
payload-less envelope cannot be marked and that the getter still refuses an unmarked one.
Go is the model to copy (`helper.VerifiedAsset`, unexported fields); TypeScript's
`Verified<T>` brand is the compile-time equivalent. Python has no equivalent and could
only get a runtime assert.

**Depends on:** the verifier extraction below — a witness type is only unforgeable if the
verifier is the sole thing that can mint it, which needs it out of the services.

---

## TPV1's canonical string is not injective — needs a versioned scheme (TPV2)

**Status:** open, documentation only. Scan finding **4284627** (MEDIUM).

**What:** The HMAC input is built by dropping empty components and joining the rest with a single
space: `Stream.of("TPV1", apiKey, nonce, ts, method, host, path, query, contentType, body)
.filter(nonEmpty).collect(joining(" "))` (Java `CryptoTPV1.java:117-123`, and byte-for-byte the
same construction in Go `crypto/tpv1.go:95-110`, Python `crypto/tpv1.py:112-129`, TS
`crypto/tpv1.ts:226-246`, plus the Postman pre-request script).

**Why it is a defect:** the mapping (method, host, path, query, content-type, body) -> message is
not one-to-one, for two independent reasons. The delimiter legitimately occurs INSIDE components —
the normalised Content-Type is `application/json; charset=utf-8`, the body is arbitrary text, and
the path is signed percent-DECODED, so a wire `%20` becomes a delimiter. And empty components are
elided rather than kept as fixed slots, so a component can be emptied and its text moved into the
adjacent one with no change to the MAC.

Consequences for an on-path attacker who can read and rewrite one signed request (a TLS-terminating
proxy or CDN, corporate TLS inspection, a compromised session) — the exact position TPV1's
documented integrity property exists to defend against (`docs/AUTHENTICATION.md:51`):

| rewrite | effect |
|---|---|
| move a GET's query into the `Content-Type` header | the server runs the UNFILTERED, unpaginated operation under the integrator's key, and the response flows back through the attacker |
| move a POST's body into `Content-Type`, send an empty body | the path-identified operation (reject, cancel, update) executes with its payload blanked |
| shift the path/query split where a path parameter carries `%20` | re-targets the call |

The attacker cannot INJECT content, only redistribute the signed bytes across adjacent fields, so
the gain is bounded — but the signature no longer uniquely binds the request it protects.

**Why this is documentation and not a patch:** the server verifies the same string, so any fix is a
protocol change that has to land in lock-step across four SDKs, the Postman collection and
tg-validatord. The fix itself is well understood: a fixed number of fields with empty fields
represented explicitly, each field length-prefixed or replaced by its SHA-256 digest (at minimum
body and Content-Type), and the path signed in the exact raw form sent on the wire. Ship it as
**TPV2** rather than mutating TPV1, or every deployed client breaks at once.

**Assumption stated explicitly:** that tg-validatord reconstructs the documented string from the
received request, taking the Content-Type header verbatim and dropping empty components. That is
what interoperability with these SDKs requires — the vendor's own Postman script signs
`application/json` while the SDKs sign `application/json; charset=utf-8`, so the server must accept
whatever it is sent. A server that re-normalised Content-Type, or rejected a Content-Type header on
a bodiless request, would defeat the header-based rewrites.

**What WAS fixed on 2026-09-10:** the separate, non-protocol half — Python and TS upper-cased the
HTTP method while Java and Go signed it verbatim, so a caller issuing lowercase `get` produced a
different canonical string in the two families and one of them could not authenticate. All four now
normalise, and a new canonical-string vector pins it. That is X2 in the security-fix plan; it is
NOT this entry.

**Depends on:** a validatord decision on adopting a versioned canonicalisation.

## TaurusNetwork `ProofOfOwnership` is never verified anywhere

**What:** Determine whether `signedPayloadHash` / `signedPayloadAsString` on a shared
address can be verified client-side, and if so verify it on the sharing read paths.

**Why:** the field pair is the same shape as every other signed artefact in this SDK, and
it is straight-copied and never compared in any of the four. Go maps it
(`model/taurusnetwork/shared.go:83-89`) and never checks it; TypeScript the same
(`sharing-service.ts` field mapping); Java does not model it at all; Python defines
`proof_of_ownership` on `SharedAddress` but the mapper never populates it, so it is always
`None` — dead wiring on top of an unverified field.

**Context:** verifying it needs the OWNER participant's public key, and whether an SDK
consumer can obtain that is unresolved — which is why the 2026-09-07 pass recorded it
rather than guessing. Start by establishing where that key comes from (the participant
record? the governance container?); the answer decides whether this is a verification job
or a documentation one. Python's dead field is worth fixing either way.

**Depends on:** the key-provenance answer.

---
## 2. Java's TaurusNetwork services are systematically thinner than the peers

**What:** Implement the missing TaurusNetwork methods in Java.

**Why:** These are not naming differences — the operations are absent, so a Java caller
cannot perform them at all. Sharing is the starkest: Java has `listSharedAddresses` and
nothing else, so a Java caller cannot share or unshare an address or an asset.

**Context:** `scripts/api-surface/diff.py` reports the spread (regenerate with
`./scripts/api-surface/generate.sh all`):

| Service | Go | Java | Python | TypeScript |
|---|---|---|---|---|
| lending | 14 | **4** | 16 | 14 |
| pledge | 14 | **3** | 14 | 14 |
| settlement | 6 | **2** | 6 | 6 |
| sharing | 6 | **1** | 6 | 6 |

Use Go or TypeScript as the model — they agree closely. The Java service classes are in
`client/src/main/java/com/taurushq/sdk/protect/client/service/TaurusNetwork*Service.java`
and the generated APIs they need are already present in the `openapi` module (the
`taurusNetworkService*` operations), so this is wiring plus mappers, not code generation.

`docs/SDK_ALIGNMENT_REPORT.md` used to claim SharingService was "Aligned" across all four;
that row is now corrected, so the report and this TODO agree.

**Depends on / blocked by:** Nothing, but do it before promoting any TaurusNetwork
behaviour into a shared vector gate.

---

## 3. Promote the rich-container fixture to a shared vector

**What:** Move the hand-built "rich container" fixture out of the four round-trip suites
into `scripts/resources/`, the way the lossless vectors now are, and assert its
encoded bytes are identical across SDKs.

**Why:** It is the most complex container the suites build — users, groups, thresholds,
transaction rules with nested EVM call-contract details, address and contract whitelisting
rules, properties maps. Cross-SDK byte equality on it would cover far more of the encoder
than the current vectors do, and it is exactly the shape a real tenant's rules take.

**Context:** This was blocked until now because the fixtures were not the same container:
Java set `blockchain` to `"Ethereum"` where Go, Python and TypeScript used `"ETH"`. That is
fixed (`RulesContainerRoundtripTest.java`), so the four fixtures should now encode
identically — verify that first, because any remaining field-level difference will show up
as a byte mismatch and needs resolving before the vector is trustworthy.

The pattern to follow is `scripts/resources/governance-lossless-vectors.json` plus the four
loaders (`lossless_vectors_test.go`, `tests/unit/mappers/lossless_vectors.py`,
`tests/unit/mappers/lossless-vectors.ts`, `mapper/LosslessVectors.java`). Each loader
already asserts a vector count, so bump it in lockstep.

**Depends on / blocked by:** Confirming the four fixtures now produce identical bytes.

---

## 4. Revive or retire the Python lint gate (Java PMD: done)

**What:** Decide, and record the decision, whether the Python lint gate is a gate.
Java PMD was the other half and is resolved — see below.

**Why:** Both are red on committed `main` and have been ignored for long enough that every
alignment pass rediscovers them, spends time establishing they are pre-existing, and skips
them. Either state is fine; the ambiguity is what costs time.

**Context:** Measured baselines (see the per-SDK `CLAUDE.md` files):

- **Python** `./build.sh lint`: 96 files fail flake8 (mostly E501 at the 100-char limit),
  79 would be reformatted by black, mypy reports 3008 errors in 124 files. Reformatting the
  package to chase it is a repo-wide project that would bury any review in churn.
- **Java** — **RESOLVED 2026-09-10: PMD is a real gate now, at 0.** It was 10 on master, and
  every one was mechanical: unused imports and unnecessary fully-qualified names left behind
  when logic moved, plus two `PreserveStackTrace` in `RequestService` (chain the cause). Fixed
  in passing during the security-scan pass, so `mvn pmd:check -pl client` exits 0 and its exit
  code now means something. Checkstyle was already a real gate at 0, and SpotBugs is at 0 (note
  `spotbugs:check` must run **without** `-o`; `findsecbugs-plugin` is not in the local `~/.m2`
  cache). **Only the Python half of this item is still open.**

The realistic middle path, already the working convention, is to keep *new* files free of
real findings (F401 dead imports, F841 unused locals) and leave E501 alone. If that is the
decision, encode it — a flake8 config with E501 disabled and a PMD baseline file — so the
command's exit code means something.

**Depends on / blocked by:** Nothing. Independent of the other three.

---

## GetAddresses attribute filters and NFT selector

**What:** Wire `attributeFiltersJson`, `attributeFiltersOperator` and `nfts` from the
generated `ApiWalletServiceGetAddressesRequest` into `model.ListAddressesOptions`.

**Why:** `GetAddresses` exposes 33 client parameters; the service layer now plumbs the
identity, balance and score filters, leaving these three the only reachable-but-unexposed
ones. A filter the SDK drops forces every consumer to over-fetch and narrow in memory —
which is what motivated the wider filter pass in the first place.

**Context:** Deliberately excluded from that pass. `attributeFiltersJson` takes a JSON
blob whose shape is not described anywhere in the swagger, so exposing it needs a schema
decision of its own: either a typed Go struct mirroring validatord's
`attributes_model.AttributeFilter` (which pins the SDK to an internal type) or a
pass-through `json.RawMessage` (which pushes the shape problem onto the caller and gives
an MCP tool nothing to put in a `jsonschema` description). Neither is obviously right, and
the balance and score filters — which ARE wired — cover the operator-facing questions.

Note the deprecated flat score parameters (`scoreProvider`, `scoreInBelow`, `scoreOutBelow`,
`scoreExclusive`, `coinfirmScoreGreater`, `chainalysisScoreGreater`) are excluded on purpose:
`wallet-service.proto` marks all six `deprecated = true` with "Use scoreFilter instead", and
the generated client still exposes both generations, so "add the score filters" naively wires
six dead fields. `AddressScoreFilter` is a pointer precisely so nil omits the whole group.

**Depends on / blocked by:** A decision on the JSON-blob shape. Independent of the codegen work.

---

## Extract Java's whitelist verification into verifier classes

**What:** Create `WhitelistedAddressVerifier` / `WhitelistedAssetVerifier` under
`client/.../helper/`, matching Go/Python/TypeScript, and reduce `WhitelistedAddressService`
(~870 lines) and `WhitelistedAssetService` (~600 lines) to orchestration.

**Why:** Java is the only SDK that inlines verification in its services, and that is *where
the drift happened*. Four non-constant-time `List.contains` comparisons survived at
`WhitelistedAddressService:373,617` and `WhitelistedAssetService:411,553` while the correct
`SignatureVerifier.verifyHashCoverage` sat unused in another file with **zero callers** — the
same shape as the earlier threshold-core bug this repo already records.

**Context:** The 2026-09-04 verification pass relocated only the crypto helpers, to keep the
diff proportionate during an already-wide change. The structural cause remains. The alignment
report now records the layering as an accepted difference *with this TODO as the plan to stop
accepting it*.

**Depends on:** nothing further — the hash-function consolidation it needed has landed.

---

## Revisit address/asset verifier duplication

**What:** Evaluate a shared 5-step skeleton for the address and asset verifiers: roughly 400
duplicated lines per SDK (Go 520+383, Python 522+486, TypeScript 772+618), ~1600 total.

**Why:** Every divergence found in the 2026-09-04 pass had to be checked twice per SDK, once
per entity — and several had been fixed in one and not the other. Python carried two different
`_contains_hash` implementations in a single SDK for exactly this reason.

**Context:** Deliberately **not** done then: the flows genuinely differ (6 vs 5 steps,
different legacy-hash functions, different rule container types), so unifying would have been
premature abstraction. Revisit now that `verification-behaviour-vectors.json` pins the shared
primitives — the gate is what makes the refactor safe rather than speculative.

**Depends on:** the verification behaviour gate staying green (it is).

---

## Adopt the whitelisted-address export endpoint

**What:** Wire `WhitelistService_ExportWhitelistedAddresses` into a service method in all four
SDKs.

**Why:** `TgvalidatordExportWhitelistedAddressesReply` exists in the generated models of all
four, but no service wraps it — the capability is present in the client and unreachable from
the SDK.

**Context:** `scripts/resources/swagger/apis.swagger.json` is a stale snapshot shared by all
four generators, so this is a codegen job, not plumbing: patch only the new path plus its
schemas from validatord's per-service spec, then regenerate **all four** (regenerating one
leaves the others built from a spec that has since moved). Same procedure as the other
known-missing endpoints recorded in the root `CLAUDE.md`.

**Depends on:** nothing; independent.

---

## Trust anchors for ProofOfReserve and TaurusNetwork SharedAddress

**What:** Decide, with validatord, what these two flows can actually prove — then either
implement the check or document the scope honestly. Today neither is verified and the SDKs
present both as ordinary reads.

**Why:** They look verifiable and are not, which is worse than an obviously unverified read.
`ProofOfReserve`'s challenge response proves possession of the key **the response supplied**,
not that the key controls the address — binding them needs per-chain pubkey-to-address
derivation the SDKs do not have, plus a challenge the *caller* chooses rather than the server.
TaurusNetwork `SharedAddress` carries the owner participant's key in the same untrusted
response, so any check is a consistency check, not an authenticity one; an anchored participant
key would have to come from somewhere the response cannot influence.

**Context:** Both were examined in the 2026-09-07 verification review and skipped rather than
fixed, because no amount of client-side work closes them without a server-side answer. Without
this entry the next reader has to re-derive that. The `SharedAddress` model also diverges four
ways across the SDKs, so aligning it is a prerequisite for any shared gate.

**Depends on:** a validatord decision on (a) caller-chosen challenges for proof-of-reserve and
(b) an out-of-band source for participant keys.

## Rules-container cache is shared across callers under a bearer token provider

**What:** Key the rules-container cache per credential identity, or otherwise stop one
client's cache from serving containers fetched with another caller's token.

**Why:** `BearerTokenProviderCredentials` exists so one client can serve many callers, each
carrying its own token (`BearerTokenProvider` takes a `ctx` and `bearerTransport.RoundTrip`
resolves per request). The rules-container cache is a single unkeyed slot. On a cache MISS the
fetch uses the calling context's token; on a HIT no request is issued at all, so the next
caller receives the container the first caller fetched and their own authorization for
`GetRules` is never exercised.

**Context:** Not a cross-tenant leak today. `tg-protect-mcpd` —
`internal/cmd/provider/tenant_registry.go` — already builds one client per tenant, each with
its own SuperAdmin keys and its own cache, LRU-bounded at 256, and its comment calls that the
multi-tenant verification boundary. Governance containers are tenant-wide and
SuperAdmin-signed, so what users of one tenant share is the same document. The residual gap is
intra-tenant: a user without the governance-read role can still obtain the container from a
warm cache.

Per-user keying was **considered and rejected on 2026-09-04**: the cache is consulted on every
address verification (Go `service/address.go`), so keying per user would require every user to
hold `GetRules` authorization merely to verify an address.
`tg-validatord/api/proto/v1/rule-service.proto` carries no role annotation on `GetRules` and
validatord enforces roles in the authcontext filter layer, so whether that would 403 ordinary
users is unconfirmed — which is why address verification was not bet on it. The caveat is
documented in all four `docs/AUTHENTICATION.md` and on Go's `Client.RulesCache()`.

**Evidence so far (2026-12-03), from the public API reference, not validatord:** the three
ruleset reads (`GET /api/rest/v1/rules`, `/rules/{id}`, `/rules/history`) name no required
role, while the proposal read beside them (`GET /api/rest/v1/rules/proposal`) states
"Required role: **SuperAdmin** or **SuperAdminReadOnly**". That fits enforced rules being
readable by any authenticated user, which would make the intra-tenant gap above moot. It is
not proof: a page that omits a role may simply be incomplete. Leave this open until
validatord's authcontext filter confirms it.

**Depends on:** confirming validatord's role model for `GetRules`. If it is not role-gated,
per-credential keying becomes safe and this can proceed; if it is, any scheme must keep
per-user authorization off the address-verification path.

---

## Stale shared swagger — the service-layer consequences

**What:** Decide, per missing endpoint, whether to patch
`scripts/resources/swagger/apis.swagger.json` and regenerate all four SDKs, or to state
plainly that the spec now leads them.

**Why:** The generator emits only what the spec contains, so a live validatord endpoint can be
**absent from all four clients with no error anywhere** — it simply has no generated method. A
`List*Options` gap is then un-fillable by hand, and the absence looks like an SDK design
choice rather than a codegen lag.

**Context:** Adopted 2026-09-24 with `scripts/swagger/adopt-from-validatord.py`:
`PriceService_QueryPricesV2`, `AssetServiceV2_{QueryAssetsV2,QueryAssetAddressesV2,ListAssetOperationsV2}`,
`EarnService_GetRewards`, `FiatProviderService_GetFiatProviderEntities`, and `includeDisabledAddresses`
on `WalletService_GetAddresses`. Still missing, with consequences at the service layer:

| Missing | Consequence |
|---|---|
| `PriceService_GetPriceByID` | no read of one price by id; callers page `QueryPricesV2` |
| `Entities`, `FieldKey`, `FieldValue` on `ChangeServiceGetChanges` | `ListChangesOptions` can only reach 8 of the endpoint's 11 fields |

Grep the generated client before writing any builder call — a plausible-looking method that
does not exist costs an options field, a mapping and a consumer before the compiler says so.
Do **not** do a wholesale spec refresh: that pulls in every validatord change since the
snapshot, an uncontrolled diff across all services, on top of an already-large uncommitted
tree. Patch only the new path plus its request/response schemas — the adopt script does
exactly that and refuses anything that removes or retypes a member.

**Depends on:** a decision on regenerating all four SDKs together vs recording the spec as
ahead of them. The "Adopt the whitelisted-address export endpoint" entry above is the same
codegen job and should be batched with it.

---

## Codegen is not byte-reproducible (Java dates, Go formatting)

**What:** Make `scripts/generate-openapi.sh` reproduce the committed generated clients exactly
when the spec has not changed: Java with `hideGenerationTimestamp=true`, Go with one formatting
convention for every generated file.

**Why:** Regenerating from an unchanged spec rewrites every Java file (each carries a
`@Generated(date = …)` stamp) and reformats 10 Go files that happen to be committed gofmt'd while
the generator's output is not. So the diff of a real spec change drowns in noise, and "only the
files the patch explains" has to be established by a comparison script instead of `git diff`.
TypeScript and Python already regenerate byte-exact.

**Context:** Measured 2026-09-24 while adopting six operations. Turning either fix on churns the
whole generated tree once (every Java file loses its date; either the 10 Go files or all the others
change format), so it wants its own commit, separate from any spec change.

**Depends on:** nothing.

---

## Paged operations no SDK wraps

**What:** Nine paged operations in the shared swagger have no method in any SDK. When one is
wrapped, add it to `scripts/pagination-vectors/generate.py` first, so it lands on the pagination
contract (root `CLAUDE.md` § Pagination) with vectors in all four suites.

| Operation | Paging |
|---|---|
| `RequestService_GetAutoTransferEventHandlers` | `cursor.*` |
| `RequestService_GetRequestBundles`, `RequestService_GetRequestBundlesForApproval` | `cursor.*` |
| `StatisticsService_GetIndividualTagStats` | `cursor.*` |
| `StatisticsService_GetPortfolioStatisticsHistoryExport` | `cursor.*` |
| `WalletService_GetAddressesStatus` | `cursor.*` |
| `WalletService_GetAddressTokens` | token (`cursor` bytes + `limit`), like wallet tokens |
| `StatisticsService_GetCurrencyStatisticsHistory` | body `limit` only |
| `StatisticsService_GetForApprovalStatistics` | `limit` only |

**Why:** Found by diffing the swagger's paged operations against the vector inventory on
2026-09-24. The remaining four paged operations in the spec are deprecated
(`RequestService_GetRequests`, `RequestService_GetRequestsForApproval`,
`RuleService_GetBusinessRules`, `WalletService_GetWalletsInfo`) and must stay unwrapped.

**Depends on:** a caller that needs one of them.

---

## validatord: the approval queue ignores `externalRequestIDs`

**What:** Ask validatord to pass `ExternalRequestIDs` through the approval paginator's data getter
(`pkg/request/service/paginator/paginator.go`, `GetRequestsForApprovalV2`), then offer the filter on
the four SDKs' approval-queue methods again and flip the error vector.

**Why:** The swagger declares the parameter and the controller copies it into the paginator request,
but the data getter drops it, so a filtered call returns the whole queue. Until 2026-09-24 Python and
TypeScript sent it anyway, handing callers an unfiltered queue that read as filtered; all four now
refuse it.

**Depends on:** a tg-validatord change (out of scope for the SDK repo).

---

## Paged operations missing from some SDKs

**What:** Wrap these in the SDKs that lack them, on the pagination contract (their vectors already
exist; each loader lists the operation as not wrapped, with a reason, and fails if it starts being
wrapped without an adapter).

| Operation | Missing in |
|---|---|
| `FiatProviderService_GetFiatProviderCounterpartyAccounts`, `FiatProviderService_GetFiatProviderOperations` | Go, Python |
| `WalletService_GetNFTCollectionBalances` | Go |
| `StakingService_GetStakeAccounts` | Python |
| `PriceService_ExportPricesHistory`, `StatisticsService_GetAggregatedTagStats`, `StatisticsService_GetPortfolioStatisticsHistory` | Python, TypeScript, Java (Go only) |
| `ExchangeService_GetExchanges`, `TaurusNetworkService_GetSharedAssets`, `TaurusNetworkService_GetLendingAgreementsForApproval`, `TaurusNetworkService_GetPledgeActions`, `TaurusNetworkService_GetPledgeActionsForApproval`, `TaurusNetworkService_GetSettlementsForApproval` | Java |

**Why:** Found by the 2026-09-24 pagination pass, whose vector loaders must name every operation
they skip. The Java Taurus-NETWORK gaps are the "systematically thinner" item above.

**Depends on:** nothing.

---

## Asset holders are matched on the exact address string

**What:** `QueryAssetAddresses` keeps an INTERNAL/WHITELISTED holder row only when its address
equals the verified reader's byte for byte. If validatord ever opens the endpoint beyond Canton,
decide the comparison per chain (EVM checksum case, for one) before a valid row is excluded.

**Why:** Today `AssetControllerV2.QueryAssetAddressesV2` refuses any non-Canton asset
(`internal/api/v1/asset-controller-v2.go:855`), and Canton party ids are exact strings, so the
strict match is correct.

**Depends on:** validatord widening the endpoint.

---

## A uniformly stale rules container is undetectable by the SDKs — needs a server-side answer

**Status:** open. Intra-page mixing is closed; this is the part that cannot be.

All four SDKs now recompute the normalized-list container label
(`base64(SHA256(<the base64 container text>))`, validatord's convention in
`internal/api/v1/whitelist-controller.go`) and reject a row whose `rulesContainerHash` names
bytes that do not hash to it. That stops a server filing container A under container B's label
and steering individual rows to a different, weaker ruleset within one page.

**It does not stop the uniform case.** The rules container arrives *in-band* with the whitelist
response, so a hostile or compromised validatord can serve one older-but-still-validly-signed
container for **every** row. There is no mismatch to detect: every label is self-consistent,
every container passes the SuperAdmin threshold, and every row verifies cleanly against a
ruleset whose group thresholds may be lower than the ones currently enforced. All four SDKs
report success.

**Why the SDKs cannot close it today.** The only exact test is to compare against the currently
enforced ruleset from `GetRules`, and that is racy — a ruleset can be promoted between the two
calls — because validatord exposes **no ruleset identity to pin against**: the `Rules` message
returned by `GetRules` carries `rulesContainer`, `rulesSignatures`, `locked`, `creationDate`,
`updateDate` and `trails`, but **no `id` and no `enforced` flag**
(`internal/api/v1/rule-controller.go`), while the server tracks both internally (`rules` table,
`enforced BOOL`, index `rules_tenantid_enforced_idx`). A naive cross-check would reject
legitimate mid-rotation pages.

**`enforcedRulesHash` does not solve it and must not be used for this.** It is a *backlink* set
on a proposal to point at the ruleset it was diffed against, so after promotion a container
carries its predecessor's hash, not its own. It also uses a **different preimage** —
`base64(SHA256(raw protobuf))` rather than the base64 text
(`pkg/rule/store/cockroach/rule-storage.go`) — and both are 44-character base64 SHA-256
digests, so confusing the two is silent. Despite the comment claiming the backend checks it,
its only two non-test references in validatord are the writes.

**Depends on:** validatord exposing a ruleset identity on `GetRules` and on the whitelist
envelope — an `id`, a generation counter, or an `enforced` flag — so a client can assert that
the container it was handed is the one currently in force. This is a server-side change; raise
it with the validatord team rather than working around it in the SDKs.

### 2026-09-10 update — the SIGNING consequence is now closed; the READ consequence is not

The security scan filed the signing half of this four times: findings **4284629** (Go),
**4284644** (Java), **4284643** (Python), **4284632** (TS), all HIGH. Their common shape was that
the whitelist approval took bare row ids, re-read them, and signed whatever came back under those
ids — so a stale-but-validly-signed container was not just a misleading READ, it was the thing
that let a substituted row survive verification and get an approver's signature.

**What changed:** all four approvals now take a content pin minted by the preceding verified read
(a witness type whose map of `id -> reviewed metadata hash` cannot be built by hand), and refuse to
sign when a re-read row's hash differs. That closes the *harvest*: a substituted row can no longer
be signed regardless of which container cleared it. Comparison is constant-time, matching
`approveRulesProposal`'s `expectedContainerHash`.

**What is still open, and is what this entry remains about:** a uniformly stale container still
misleads every READ. Two further notes for whoever picks this up:

- **The pin does not make the read-path fix unnecessary**, it just removes the worst consequence.
  A caller who reads a whitelist and acts on it without approving anything is still judged against
  whatever ruleset the server chose to serve.
- **Fix option 2 from the findings ("check the in-band container against an independently obtained
  current ruleset") is a bigger change than it sounds:** none of the four whitelist services holds
  a `RulesContainerCache` today — only `AddressService`, `AssetService` and `PriceService` do — so
  it means threading the cache or a `GovernanceRuleService` into a whitelist-service constructor in
  all four SDKs. Worth knowing before scoping it. And it is still racy without the ruleset identity
  this entry asks for, because a ruleset can be promoted between the two calls.

**A pin mismatch is a real signal, not a false positive.** `metadata.hash` is recomputed by the
server on every read (`enrichWLAs` -> `ToWLAMetadata`) from the immutable envelope PLUS the row's
live linked-address and linked-wallet rows, so it moves when a linked address is renamed. Usually
that also breaks signature coverage and the row is excluded anyway; for a legacy-signed row the
strip removes the inner labels, so the hash can move while the row still verifies. Either way the
content changed since review — re-read, re-review, re-approve.
