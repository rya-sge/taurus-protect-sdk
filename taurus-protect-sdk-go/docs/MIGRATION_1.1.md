# Upgrading the Go SDK from 1.0 to 1.1

This page is for code written against the Go SDK 1.0.0 (for example a service such as
`tg-protect-mcpd`). It lists every Go change in 1.1.0 that can affect such code, what each one
does to a build, and what to change. The full list of changes, all four SDKs included, is in the
repository [CHANGELOG](../../CHANGELOG.md).

## Summary

| # | Change | Does 1.0 code still compile? | What to do |
|---|---|---|---|
| 1 | `go.mod` requires Go 1.26.11, was 1.24 | Only with Go 1.26.11 or newer | Build with Go 1.26.11+ and raise your own `go` line to at least `1.26.11` |
| 2 | Empty single reads return a 404 `*APIError` instead of `(nil, nil)` | Yes | Check the error with `errors.Is(err, protect.ErrNotFound)`; a `result == nil` check after a nil error is now dead code |
| 3 | 15 single reads return a 404 `*APIError` instead of an untyped `"… not found"` error | Yes | Prefer `errors.Is(err, protect.ErrNotFound)` to matching the message |
| 4 | A request list whose rows all fail verification returns an integrity error instead of an empty page | Yes | Handle `protect.IsIntegrityError(err)` on `ListRequests` / `ListRequestsForApproval` |
| 5 | `RequestResult.ExcludedUnverified` is **deprecated**; `ExcludedUnverifiedRequests` adds the reason | Yes (staticcheck reports `SA1019`) | Read `ExcludedUnverifiedRequests` (`ID`, `Reason`) |
| 6 | Address pages keep an address that is still being created | Yes | Expect an `Address` with an empty `Address` string and a `Status`, as for a single read |
| 7 | `ListWalletsOptions.Currencies` (new) | Yes | Optional: one search for up to 10 currencies |
| 8 | `SignedRequest.Attributes` (new) | Yes | Optional: carries the on-chain hash as `transaction_hash` on chains such as Canton and ICP |

Rows 1 to 6 change what existing code sees; rows 7 and 8 only add.

## 1. Go 1.26.11

The `go` line of the SDK's `go.mod` is the oldest supported Go release that carries every
standard-library fix the SDK reaches. With Go 1.24.13, `govulncheck` finds 25 reachable
standard-library vulnerabilities (`net/http`, `crypto/tls`, `crypto/x509`, `net/url`); with
1.26.11 it finds none. A module that requires this SDK must use Go 1.26.11 or newer.

## 2. Empty single reads return a typed not-found

When the server's reply carries nothing, these reads returned `(nil, nil)`. They now return a
404 `*APIError`, the same error the server returns for a missing entity:

`GetWhitelistedAsset`, `GetWhitelistedAssetEnvelope`, `GetCurrency`, `GetRules`, `GetRulesByID`,
`GetRulesProposal`, `GetAddressProofOfReserve`, `GetWhitelistedContractAttribute`,
`GetTenantConfig`, `GetPortfolioStatistics`.

```go
// 1.0
rules, err := client.GovernanceRules().GetRules(ctx)
if err != nil {
    return err
}
if rules == nil {
    return errNoRules
}

// 1.1
rules, err := client.GovernanceRules().GetRules(ctx)
if errors.Is(err, protect.ErrNotFound) {
    return errNoRules
}
if err != nil {
    return err
}
```

`GetRulesProposal` with no pending proposal is the case most likely to matter: it was
`(nil, nil)`, a normal "nothing pending", and is now a not-found error. `ApproveRulesProposal`
still refuses to sign in that case; its error wraps the 404, so `errors.Is` matches it.

The error is not retryable: `IsRetryable()` is false.

## 3. Untyped not-found errors became typed

These reads already returned an error, as a plain `fmt.Errorf("… not found")`; it is now a 404
`*APIError`: `GetWallet`, `GetAddress`, `GetRequest`, `GetTransaction`, `GetTransactionByHash`,
`GetUser`, `GetMe`, `GetChange`, `GetReservation`, `GetReservationUTXO`, `GetPledge`,
`GetCryptoPunkMetadata`, `GetERCTokenMetadata`, `GetWhitelistedAddress`,
`GetWhitelistedAddressEnvelope`, and the two request and address verification seams behind the
creates and lists.

The message keeps its text and gains the status, for example `wallet not found (code=404)`, so
code matching `"not found"` in the message still matches. `errors.Is(err, protect.ErrNotFound)`
now works too, and is the reliable way to test for it.

## 4. A request page where every row fails verification is an error

`ListRequests` and `ListRequestsForApproval` verify each row's metadata hash. One failing row is
excluded and reported (see 5). If the server returned rows and none of them verified, the call now
returns an integrity error instead of an empty page, because an empty page reads as "nothing to
approve".

```go
result, err := client.Requests().ListRequestsForApproval(ctx, nil)
if protect.IsIntegrityError(err) {
    // Every request on this page failed verification: treat it as an attack or a
    // server fault, never as an empty queue.
}
```

An empty page from the server is still an empty page with no error.

## 5. `ExcludedUnverified` is deprecated

`RequestResult` reports the requests a list dropped because their metadata failed verification.
In 1.0 that was `ExcludedUnverified []string`, the ids only. 1.1 adds
`ExcludedUnverifiedRequests []model.ExcludedRequest`, which carries why each request was
excluded; a hash mismatch names the computed and provided hashes. It is the same `{id, reason}`
shape the whitelist lists and the other three SDKs use.

`ExcludedUnverified` keeps its 1.0 type and still holds the same ids, in the same order, so 1.0
code compiles and behaves as before. It is marked `Deprecated:`, so staticcheck (and
golangci-lint) report `SA1019` where it is read, and it will be removed in the next major
version.

```go
// 1.0, still works in 1.1 (deprecated)
for _, id := range result.ExcludedUnverified {
    log.Printf("request %s excluded", id)
}

// 1.1
for _, e := range result.ExcludedUnverifiedRequests {
    log.Printf("request %s excluded: %s", e.ID, e.Reason)
}
```

## 6. Address pages keep an address that is still being created

Address creation is asynchronous, so a page can hold an address whose string the HSM has not
produced yet. `ListAddresses` and `AssetService.GetAssetAddresses` failed the whole page on such a
row; they now return it with an empty `Address` string and its `Status` (`created`, `creating`,
…), as `GetAddress` already did. A non-empty address still needs a verifying HSM signature, or it
is refused.

If your code uses `Address.Address` directly, skip the rows where it is empty and re-read them
once their status advances.

## 7. `ListWalletsOptions.Currencies`

`Currencies []string` searches several currencies in one request; validatord accepts up to 10. It
takes precedence over `Currency`. Code that ran one search per currency can run one per ten.

## 8. `SignedRequest.Attributes`

`SignedRequest.Attributes` (`ID`, `Key`, `Value`, `ContentType`) is mapped from the reply. On
chains such as Canton and ICP it carries the on-chain hash under the key `transaction_hash`.
