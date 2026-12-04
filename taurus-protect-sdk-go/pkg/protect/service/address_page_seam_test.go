package service

import (
	"context"
	"crypto/ecdsa"
	"crypto/elliptic"
	"crypto/rand"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"testing"
	"time"

	"github.com/taurushq-io/taurus-protect-sdk/taurus-protect-sdk-go/pkg/protect/cache"
	"github.com/taurushq-io/taurus-protect-sdk/taurus-protect-sdk-go/pkg/protect/crypto"
	"github.com/taurushq-io/taurus-protect-sdk/taurus-protect-sdk-go/pkg/protect/model"
)

// ListAddresses and GetAssetAddresses return their page through verifiedAddress, the one seam, so
// a page follows the rule a single read does. Address creation is asynchronous: an address whose
// string is not generated yet comes back with its status instead of failing the whole page. A
// non-empty address still needs a verifying HSM signature, or the page fails.

type addressPageFixture struct {
	t    *testing.T
	hsm  *ecdsa.PrivateKey
	rows []map[string]any
}

func newAddressPageFixture(t *testing.T, rows func(f *addressPageFixture) []map[string]any) *addressPageFixture {
	t.Helper()
	hsm, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	if err != nil {
		t.Fatal(err)
	}
	f := &addressPageFixture{t: t, hsm: hsm}
	f.rows = rows(f)
	return f
}

// signed is a confirmed address whose HSM signature covers signedAddress.
func (f *addressPageFixture) signed(id, address, signedAddress string) map[string]any {
	signature, err := crypto.SignData(f.hsm, []byte(signedAddress))
	if err != nil {
		f.t.Fatal(err)
	}
	return map[string]any{"id": id, "address": address, "signature": signature, "status": "confirmed"}
}

// pages returns the two page reads under test, both served from f.rows.
func (f *addressPageFixture) pages() map[string]func(context.Context) ([]*model.Address, error) {
	client := walkClient(f.t, func(w http.ResponseWriter, r *http.Request) {
		reply := map[string]any{"addresses": f.rows} // GetAssetAddresses (POST)
		if r.Method == http.MethodGet {              // ListAddresses
			reply = map[string]any{"result": f.rows, "totalItems": fmt.Sprint(len(f.rows))}
		}
		if err := json.NewEncoder(w).Encode(reply); err != nil {
			f.t.Error(err)
		}
	})
	container := &model.DecodedRulesContainer{
		Users: []*model.RuleUser{{ID: "hsm", PublicKey: &f.hsm.PublicKey, Roles: []string{"HSMSLOT"}}},
	}
	rules := cache.NewRulesContainerCache(time.Hour, func(context.Context) (*model.DecodedRulesContainer, error) {
		return container, nil
	})
	addresses := NewAddressService(client, rules)
	assets := NewAssetService(client, rules, addresses, newSignedWhitelist(f.t).service(client))
	return map[string]func(context.Context) ([]*model.Address, error){
		"ListAddresses": func(ctx context.Context) ([]*model.Address, error) {
			page, _, err := addresses.ListAddresses(ctx, nil)
			return page, err
		},
		"GetAssetAddresses": func(ctx context.Context) ([]*model.Address, error) {
			result, err := assets.GetAssetAddresses(ctx, &model.GetAssetAddressesRequest{Asset: model.AssetFilter{Currency: "ETH"}})
			if err != nil {
				return nil, err
			}
			return result.Addresses, nil
		},
	}
}

func TestAddressPagesReturnAnAddressNotGeneratedYet(t *testing.T) {
	f := newAddressPageFixture(t, func(f *addressPageFixture) []map[string]any {
		return []map[string]any{
			{"id": "1", "status": "creating"}, // async creation: no address string yet
			f.signed("2", "ADDR2", "ADDR2"),
		}
	})
	for name, page := range f.pages() {
		t.Run(name, func(t *testing.T) {
			got, err := page(context.Background())
			if err != nil {
				t.Fatalf("an address still being created failed the page: %v", err)
			}
			if len(got) != 2 {
				t.Fatalf("got %d addresses, want 2", len(got))
			}
			if got[0].ID != "1" || got[0].Address != "" || got[0].Status != "creating" {
				t.Errorf("in-flight row = %+v, want id 1, no address, status creating", got[0])
			}
			if got[1].ID != "2" || got[1].Address != "ADDR2" {
				t.Errorf("signed row = %+v, want id 2 with ADDR2", got[1])
			}
		})
	}
}

func TestAddressPagesRefuseAnUnverifiedAddress(t *testing.T) {
	for name, row := range map[string]func(f *addressPageFixture) map[string]any{
		"no signature": func(*addressPageFixture) map[string]any {
			return map[string]any{"id": "3", "address": "ADDR3", "status": "confirmed"}
		},
		"signature over another address": func(f *addressPageFixture) map[string]any {
			return f.signed("4", "EVIL4", "ADDR4")
		},
	} {
		f := newAddressPageFixture(t, func(f *addressPageFixture) []map[string]any {
			return []map[string]any{f.signed("2", "ADDR2", "ADDR2"), row(f)}
		})
		for path, page := range f.pages() {
			t.Run(name+"/"+path, func(t *testing.T) {
				got, err := page(context.Background())
				var integrity *model.IntegrityError
				if !errors.As(err, &integrity) {
					t.Fatalf("got %d addresses and error %v, want an IntegrityError", len(got), err)
				}
			})
		}
	}
}
