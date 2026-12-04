#!/usr/bin/env bash
# Runs an SDK's static-analysis gates -- `./build.sh gates`, the same steps as its CI `gates`
# job -- in a pinned Docker image, so the result does not depend on the Go, JDK, Node or Python
# installed on this machine.
#
#   scripts/gates/docker.sh <go|java|python|typescript|all>
#
# Images: official, pinned by digest below, at the versions the CI gates jobs use (see
# image_for). The local image built from them only adds python3 where it is missing.
#
# Caches (Go modules, Maven repository, npm and pip caches, the Python venv) live in
# ${TAURUS_GATES_CACHE:-~/.cache/taurus-sdk-gates}/<sdk>, so only the first run downloads.
# Network: needed for that first run, and for govulncheck's database on every Go run.
#
# The repository is mounted read-write and the gates write into it as a local run does, as the
# current user: Java's target/ directories, TypeScript's node_modules (reinstalled by npm ci),
# the docs method index. Python's venv is the one exception: the container uses its own, in the
# cache, because a venv made on this machine points at this machine's interpreter.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
HERE="$ROOT/scripts/gates"
CACHE_ROOT="${TAURUS_GATES_CACHE:-$HOME/.cache/taurus-sdk-gates}"
SDKS=(go java python typescript)

# Keep each image in step with its CI workflow (.github/workflows/<sdk>-sdk.yml, `gates` job).
# To update one: pick the tag, `docker pull` it, and take the digest from
# `docker image inspect --format '{{index .RepoDigests 0}}' <tag>` (the multi-arch index, the
# same digest Docker Hub lists for the tag).
image_for() {
    case "$1" in
        # setup-go reads go.mod's `go` line: the image is that exact release.
        go) echo "golang:1.26.11-trixie@sha256:9d04cecbc3a5e9781700b86e19d52cb120f13a4bd201f5efb35de29e4c25ba1d" ;;
        # setup-java Temurin 21 (not 25: PMD and SpotBugs cannot read its classes) and the
        # runner's Maven, the newest Maven 3.
        java) echo "maven:3.10.2-eclipse-temurin-21-noble@sha256:0cf232de876e2139e51ba71fefec7067f69313777135dd19f30ec093f76fcb90" ;;
        # setup-python "3.15": the newest 3.15.
        python) echo "python:3.15.2-slim-trixie@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e" ;;
        # setup-node "26": the newest 26.
        typescript) echo "node:26.14.0-trixie@sha256:6d0ae40489ede3f88e546051a5cfb39e4f84390909f8966590da1956b37ad65c" ;;
        *) return 1 ;;
    esac
}

usage() {
    echo "Usage: $0 <go|java|python|typescript|all>" >&2
    exit 2
}

run_one() {
    local sdk="$1" base digest tag cache
    base="$(image_for "$sdk")"
    digest="${base##*sha256:}"
    tag="taurus-sdk-gates-$sdk:${digest:0:12}"
    cache="$CACHE_ROOT/$sdk"
    mkdir -p "$cache/home"

    echo "==> $sdk: $base"
    local out
    if ! out="$(docker build --quiet --build-arg "BASE=$base" --tag "$tag" "$HERE" 2>&1)"; then
        echo "$out" >&2
        return 1
    fi

    local args=(
        --rm --init
        --cap-drop=ALL --security-opt=no-new-privileges
        --user "$(id -u):$(id -g)"
        --env HOME=/cache/home
        --volume "$ROOT:/src"
        --volume "$cache:/cache"
        --workdir "/src/taurus-protect-sdk-$sdk"
    )
    local cmd=(./build.sh gates)
    case "$sdk" in
        go)
            # GOTOOLCHAIN=local: run the image's Go, never download another one.
            args+=(--env GOPATH=/cache/go --env GOCACHE=/cache/go-build --env GOTOOLCHAIN=local)
            ;;
        java)
            # Java takes user.home from the passwd entry, which this uid does not have.
            args+=(--env MAVEN_CONFIG=/cache/home/.m2 --env "MAVEN_OPTS=-Duser.home=/cache/home")
            ;;
        python)
            # A venv per image, in the cache rather than the checkout's .venv. build.sh
            # activates it, so the docs extractor's `python3` is the venv's.
            args+=(--env "PYTHON_SDK_VENV=/cache/venv-${digest:0:12}")
            ;;
    esac

    docker run "${args[@]}" "$tag" "${cmd[@]}"
}

[[ $# -eq 1 ]] || usage
case "$1" in
    all)
        failed=()
        for sdk in "${SDKS[@]}"; do
            run_one "$sdk" || failed+=("$sdk")
        done
        if [[ ${#failed[@]} -gt 0 ]]; then
            echo "==> gates failed: ${failed[*]}" >&2
            exit 1
        fi
        echo "==> gates passed: ${SDKS[*]}"
        ;;
    go|java|python|typescript)
        run_one "$1"
        ;;
    *)
        usage
        ;;
esac
