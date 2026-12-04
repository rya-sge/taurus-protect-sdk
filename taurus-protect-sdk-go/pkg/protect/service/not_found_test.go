package service

import (
	"context"
	"crypto/ecdsa"
	"crypto/elliptic"
	"crypto/rand"
	"errors"
	"net/http"
	"testing"
	"time"

	"github.com/taurushq-io/taurus-protect-sdk/taurus-protect-sdk-go/pkg/protect/cache"
	"github.com/taurushq-io/taurus-protect-sdk/taurus-protect-sdk-go/pkg/protect/model"
)

// A single read whose reply carries nothing reports it ONE way: a 404 *APIError, the same value
// the server returns for a missing entity, so errors.Is(err, protect.ErrNotFound) holds (that
// sentinel is an alias of &APIError{Code: 404}) and the error is not retryable. Reads used to
// report it three ways: (nil, nil), an untyped fmt.Errorf("… not found"), or a real 404, and
// tg-protect-mcpd mapped all three to not-found by hand.
func TestEmptySingleReadsReturnATypedNotFound(t *testing.T) {
	client := nilReplyClient(t, http.StatusOK, "{}")
	ctx := context.Background()

	key, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	if err != nil {
		t.Fatal(err)
	}
	superAdmins := []*ecdsa.PublicKey{&key.PublicKey}
	rules := cache.NewRulesContainerCache(time.Hour, func(context.Context) (*model.DecodedRulesContainer, error) {
		return &model.DecodedRulesContainer{}, nil
	})
	addresses := NewAddressService(client, rules)
	governance := NewGovernanceRuleServiceWithVerification(client, &GovernanceRuleServiceConfig{SuperAdminKeys: superAdmins, MinValidSignatures: 1})
	wla := NewWhitelistedAddressServiceWithVerification(client, &WhitelistedAddressServiceConfig{SuperAdminKeys: superAdmins, MinValidSignatures: 1})
	wca := NewWhitelistedAssetServiceWithVerification(client, &WhitelistedAssetServiceConfig{SuperAdminKeys: superAdmins, MinValidSignatures: 1})
	tokens := NewTokenMetadataService(client)
	reservations := NewReservationService(client)
	transactions := NewTransactionService(client)
	users := NewUserService(client)

	reads := map[string]func() error{
		"AddressService.GetAddress":               func() error { _, err := addresses.GetAddress(ctx, "1"); return err },
		"AddressService.GetAddressProofOfReserve": func() error { _, err := addresses.GetAddressProofOfReserve(ctx, "1", "c"); return err },
		"ChangeService.GetChange":                 func() error { _, err := NewChangeService(client).GetChange(ctx, "1"); return err },
		"ConfigService.GetTenantConfig":           func() error { _, err := NewConfigService(client).GetTenantConfig(ctx); return err },
		"CurrencyService.GetCurrency": func() error {
			_, err := NewCurrencyService(client).GetCurrency(ctx, &model.GetCurrencyOptions{Blockchain: "ETH", Network: "mainnet"})
			return err
		},
		"GovernanceRuleService.GetRules":                  func() error { _, err := governance.GetRules(ctx); return err },
		"GovernanceRuleService.GetRulesByID":              func() error { _, err := governance.GetRulesByID(ctx, "1"); return err },
		"GovernanceRuleService.GetRulesProposal":          func() error { _, err := governance.GetRulesProposal(ctx); return err },
		"RequestService.GetRequest":                       func() error { _, err := NewRequestService(client).GetRequest(ctx, "1"); return err },
		"ReservationService.GetReservation":               func() error { _, err := reservations.GetReservation(ctx, "1"); return err },
		"ReservationService.GetReservationUTXO":           func() error { _, err := reservations.GetReservationUTXO(ctx, "1"); return err },
		"StatisticsService.GetPortfolioStatistics":        func() error { _, err := NewStatisticsService(client).GetPortfolioStatistics(ctx); return err },
		"TaurusNetworkPledgeService.GetPledge":            func() error { _, err := NewTaurusNetworkPledgeService(client).GetPledge(ctx, "1"); return err },
		"TokenMetadataService.GetCryptoPunkMetadata":      func() error { _, err := tokens.GetCryptoPunkMetadata(ctx, "mainnet", "0xc", "1"); return err },
		"TokenMetadataService.GetERCTokenMetadata":        func() error { _, err := tokens.GetERCTokenMetadata(ctx, "mainnet", "0xc", "1", nil); return err },
		"TransactionService.GetTransaction":               func() error { _, err := transactions.GetTransaction(ctx, "1"); return err },
		"TransactionService.GetTransactionByHash":         func() error { _, err := transactions.GetTransactionByHash(ctx, "0xh"); return err },
		"UserService.GetMe":                               func() error { _, err := users.GetMe(ctx); return err },
		"UserService.GetUser":                             func() error { _, err := users.GetUser(ctx, "1"); return err },
		"WalletService.GetWallet":                         func() error { _, err := NewWalletService(client).GetWallet(ctx, "1"); return err },
		"WhitelistedAddressService.GetWhitelistedAddress": func() error { _, err := wla.GetWhitelistedAddress(ctx, "1"); return err },
		"WhitelistedAddressService.GetWhitelistedAddressEnvelope": func() error {
			_, err := wla.GetWhitelistedAddressEnvelope(ctx, "1")
			return err
		},
		"WhitelistedAssetService.GetWhitelistedAsset":         func() error { _, err := wca.GetWhitelistedAsset(ctx, "1"); return err },
		"WhitelistedAssetService.GetWhitelistedAssetEnvelope": func() error { _, err := wca.GetWhitelistedAssetEnvelope(ctx, "1"); return err },
		"WhitelistedContractService.GetWhitelistedContractAttribute": func() error {
			_, err := NewWhitelistedContractService(client).GetWhitelistedContractAttribute(ctx, "1", "2")
			return err
		},
	}

	for name, read := range reads {
		t.Run(name, func(t *testing.T) {
			err := read()
			if !errors.Is(err, &APIError{Code: http.StatusNotFound}) {
				t.Fatalf("got %v (%T), want a 404 *APIError", err, err)
			}
			var apiErr *APIError
			if !errors.As(err, &apiErr) || apiErr.IsRetryable() {
				t.Fatalf("a not-found must be a non-retryable *APIError, got %#v", err)
			}
		})
	}
}

// ApproveRulesProposal reads the pending proposal first. With none pending it must still refuse
// without signing, and the not-found stays matchable through the wrap.
func TestApproveRulesProposalWithNoPendingProposalIsANotFound(t *testing.T) {
	client := nilReplyClient(t, http.StatusOK, "{}")
	key, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	if err != nil {
		t.Fatal(err)
	}
	governance := NewGovernanceRuleServiceWithVerification(client, &GovernanceRuleServiceConfig{
		SuperAdminKeys: []*ecdsa.PublicKey{&key.PublicKey}, MinValidSignatures: 1,
	})
	err = governance.ApproveRulesProposal(context.Background(), key, "comment", "pin")
	if !errors.Is(err, &APIError{Code: http.StatusNotFound}) {
		t.Fatalf("got %v, want a wrapped 404 *APIError", err)
	}
}
