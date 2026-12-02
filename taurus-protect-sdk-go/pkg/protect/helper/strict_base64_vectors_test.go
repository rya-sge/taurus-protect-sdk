package helper

import (
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"os"
	"testing"
)

// The strict base64 contract shared by the four SDKs is Go's base64.StdEncoding: padding
// required, only CR and LF may wrap lines, every other character outside the standard alphabet
// rejected. Every governance path here decodes with base64.StdEncoding.DecodeString, so this pins
// the decoder those paths use. The other SDKs implement the same rule and load the same file.

const strictBase64VectorsRelPath = "../../../../scripts/resources/strict-base64-vectors.json"

func TestStrictBase64Vectors(t *testing.T) {
	raw, err := os.ReadFile(strictBase64VectorsRelPath)
	if err != nil {
		t.Fatalf("shared strict base64 vectors missing: %v", err)
	}
	var doc struct {
		Counts map[string]int `json:"counts"`
		Accept []struct {
			Name       string `json:"name"`
			Input      string `json:"input"`
			DecodedHex string `json:"decoded_hex"`
		} `json:"accept"`
		Reject []struct {
			Name  string `json:"name"`
			Input string `json:"input"`
		} `json:"reject"`
	}
	if err := json.Unmarshal(raw, &doc); err != nil {
		t.Fatal(err)
	}
	if doc.Counts["accept"] != 10 || doc.Counts["reject"] != 20 ||
		len(doc.Accept) != doc.Counts["accept"] || len(doc.Reject) != doc.Counts["reject"] {
		t.Fatalf("counts %v with %d/%d entries, want accept 10 / reject 20", doc.Counts, len(doc.Accept), len(doc.Reject))
	}
	for _, v := range doc.Accept {
		t.Run("accepts "+v.Name, func(t *testing.T) {
			got, err := base64.StdEncoding.DecodeString(v.Input)
			if err != nil {
				t.Fatalf("rejected: %v", err)
			}
			if hex.EncodeToString(got) != v.DecodedHex {
				t.Errorf("decoded %x, want %s", got, v.DecodedHex)
			}
		})
	}
	for _, v := range doc.Reject {
		t.Run("rejects "+v.Name, func(t *testing.T) {
			if got, err := base64.StdEncoding.DecodeString(v.Input); err == nil {
				t.Errorf("accepted, decoding to %x", got)
			}
		})
	}
}
