#!/usr/bin/env bash
# The repository-wide gates: the checks that span all four SDKs, so no SDK's `./build.sh gates`
# runs them.
#
#   1. Signing-site inventory (scripts/signing-sites): every ECDSA signing call site in the four
#      SDKs is declared in its manifest as `verifies` or `signs-own-bytes`.
#   2. Cross-SDK API surface (scripts/api-surface): each SDK's surface is extracted and its
#      docs/SERVICES.md checked, then the differ fails on a service missing from any SDK; its
#      self-test first proves the differ detects a gap.
#
# The CI workflow repo-checks.yml runs this; `scripts/gates/docker.sh repo` runs it in a pinned
# image. Needs Go, a JDK with Maven, Python >= 3.11 and Node on PATH: each surface is extracted
# with its own language's tooling, so the Python package is installed (into the SDK's venv), the
# TypeScript dependencies installed (npm ci) and the Java client compiled first.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

echo "==> Signing-site inventory"
python3 scripts/signing-sites/check.py

echo "==> Preparing each SDK for its API-surface extractor"
taurus-protect-sdk-python/build.sh install
(cd taurus-protect-sdk-typescript && npm ci --ignore-scripts)
(cd taurus-protect-sdk-java && mvn -B -q compile -pl client -am \
    -Dcheckstyle.skip=true -Dpmd.skip=true -Dspotbugs.skip=true)

echo "==> Cross-SDK API surface"
scripts/api-surface/selftest.sh
scripts/api-surface/generate.sh all check

echo "==> Repository gates passed"
