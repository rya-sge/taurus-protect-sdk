package service

import (
	"context"
	"encoding/json"
	"errors"
	"net/http"
	"os"
	"reflect"
	"testing"

	"github.com/taurushq-io/taurus-protect-sdk/taurus-protect-sdk-go/pkg/protect/model"
)

// The request-list verification contract, shared by the four SDKs: a row whose metadata fails
// verification is excluded AND named on the result with a reason; rows returned with none
// surviving is an integrity error, never a confident empty page.
const requestListExclusionVectorsRelPath = "../../../../scripts/resources/request-list-exclusion-vectors.json"

type requestListExclusionVectors struct {
	Counts map[string]int `json:"counts"`
	Pages  []struct {
		Description string            `json:"description"`
		Rows        []json.RawMessage `json:"rows"`
		Expect      struct {
			Kept     []string `json:"kept"`
			Excluded []string `json:"excluded"`
			Error    bool     `json:"error"`
		} `json:"expect"`
	} `json:"pages"`
}

func TestRequestListExclusionVectors(t *testing.T) {
	raw, err := os.ReadFile(requestListExclusionVectorsRelPath)
	if err != nil {
		t.Fatalf("shared request-list exclusion vectors missing: %v", err)
	}
	var doc requestListExclusionVectors
	if err := json.Unmarshal(raw, &doc); err != nil {
		t.Fatal(err)
	}
	if doc.Counts["pages"] != 7 || len(doc.Pages) != doc.Counts["pages"] {
		t.Fatalf("counts %v with %d pages, want 7", doc.Counts, len(doc.Pages))
	}

	for _, page := range doc.Pages {
		t.Run(page.Description, func(t *testing.T) {
			rows := page.Rows
			if rows == nil {
				rows = []json.RawMessage{}
			}
			body, err := json.Marshal(map[string]any{"result": rows})
			if err != nil {
				t.Fatal(err)
			}
			for name, list := range map[string]func(*RequestService) (*model.RequestResult, error){
				"ListRequests": func(s *RequestService) (*model.RequestResult, error) {
					return s.ListRequests(context.Background(), nil)
				},
				"ListRequestsForApproval": func(s *RequestService) (*model.RequestResult, error) {
					return s.ListRequestsForApproval(context.Background(), nil)
				},
			} {
				result, err := list(NewRequestService(nilReplyClient(t, http.StatusOK, string(body))))
				if page.Expect.Error {
					var integrity *model.IntegrityError
					if !errors.As(err, &integrity) {
						t.Fatalf("%s: got (%v, %v), want an *model.IntegrityError", name, result, err)
					}
					continue
				}
				if err != nil {
					t.Fatalf("%s: %v", name, err)
				}
				kept := []string{}
				for _, r := range result.Requests {
					kept = append(kept, r.ID)
				}
				excluded := []string{}
				for _, e := range result.ExcludedUnverifiedRequests {
					if e.Reason == "" {
						t.Errorf("%s: exclusion %q carries no reason", name, e.ID)
					}
					excluded = append(excluded, e.ID)
				}
				// The deprecated []string field still carries the same ids, for 1.0 callers.
				if deprecated := result.ExcludedUnverified; !reflect.DeepEqual(append([]string{}, deprecated...), excluded) { //nolint:staticcheck // SA1019: pinning the deprecated field
					t.Errorf("%s: deprecated ExcludedUnverified %v, want the ids %v", name, deprecated, excluded)
				}
				if !reflect.DeepEqual(kept, page.Expect.Kept) || !reflect.DeepEqual(excluded, page.Expect.Excluded) {
					t.Errorf("%s: kept %v excluded %v, want kept %v excluded %v",
						name, kept, excluded, page.Expect.Kept, page.Expect.Excluded)
				}
			}
		})
	}
}
