package service

import (
	"encoding/json"
	"os"
	"strings"
	"testing"
)

// The asset-holders contract, shared by the four SDKs: see the file's _comment.
const assetHolderVectorsRelPath = "../../../../scripts/resources/asset-holder-vectors.json"

type assetHolderVectors struct {
	Counts         map[string]int `json:"counts"`
	RepeatedReread []struct {
		Description string `json:"description"`
		Kind        string `json:"kind"`
		Holders     []struct {
			Address string `json:"address"`
			ID      string `json:"id"`
		} `json:"holders"`
		Reread []struct {
			ID      string `json:"id"`
			Address string `json:"address"`
			Valid   bool   `json:"valid"`
		} `json:"reread"`
		Expect struct {
			Kept     []string `json:"kept"`
			Excluded []struct {
				ID             string `json:"id"`
				ReasonContains string `json:"reason_contains"`
			} `json:"excluded"`
		} `json:"expect"`
	} `json:"repeated_reread"`
}

func TestAssetHolderVectors(t *testing.T) {
	raw, err := os.ReadFile(assetHolderVectorsRelPath)
	if err != nil {
		t.Fatalf("shared asset-holder vectors missing: %v", err)
	}
	var doc assetHolderVectors
	if err := json.Unmarshal(raw, &doc); err != nil {
		t.Fatal(err)
	}
	if doc.Counts["repeated_reread"] != 4 || len(doc.RepeatedReread) != doc.Counts["repeated_reread"] {
		t.Fatalf("counts %v with %d repeated_reread cases, want 4", doc.Counts, len(doc.RepeatedReread))
	}

	for _, tc := range doc.RepeatedReread {
		t.Run(tc.Description, func(t *testing.T) {
			f := newHoldersFixture(t)
			for _, h := range tc.Holders {
				switch tc.Kind {
				case "internal":
					f.holders = append(f.holders, holderRow(h.Address, holderInternal, h.ID, ""))
				case "whitelisted":
					f.holders = append(f.holders, holderRow(h.Address, holderWhitelisted, "", h.ID))
				default:
					t.Fatalf("unknown kind %q", tc.Kind)
				}
			}
			for _, r := range tc.Reread {
				if tc.Kind == "internal" {
					signed := r.Address
					if !r.Valid {
						signed = "not " + r.Address
					}
					f.managedReply = append(f.managedReply, f.managedRow(r.ID, r.Address, signed))
				} else {
					f.whitelistedReply = append(f.whitelistedReply, f.whitelist.row(t, r.ID, !r.Valid))
				}
			}

			result, err := f.query(t)
			if err != nil {
				t.Fatal(err)
			}
			var kept []string
			for _, a := range result.Addresses {
				if !a.Verified {
					t.Errorf("%s was returned unverified", a.Address)
				}
				kept = append(kept, a.Address)
			}
			if strings.Join(kept, ",") != strings.Join(tc.Expect.Kept, ",") {
				t.Errorf("kept %v, want %v", kept, tc.Expect.Kept)
			}
			if len(result.ExcludedUnverified) != len(tc.Expect.Excluded) {
				t.Fatalf("excluded %+v, want %+v", result.ExcludedUnverified, tc.Expect.Excluded)
			}
			for i, want := range tc.Expect.Excluded {
				got := result.ExcludedUnverified[i]
				if got.ID != want.ID || !strings.Contains(got.Reason, want.ReasonContains) {
					t.Errorf("excluded[%d] = %+v, want id %s with a reason containing %q",
						i, got, want.ID, want.ReasonContains)
				}
			}
		})
	}
}
