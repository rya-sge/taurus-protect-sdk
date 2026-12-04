#!/usr/bin/env bash
# Runs the static-analysis gates in pinned Docker images, so the result does not depend on the Go,
# JDK, Node or Python installed on this machine:
#
#   scripts/gates/docker.sh <go|java|python|typescript|repo|all>
#
#   <sdk>  that SDK's `./build.sh gates`, the same steps as its CI `gates` job
#   repo   scripts/gates/repo.sh, the repository-wide gates (CI workflow repo-checks.yml)
#   all    the four SDKs, then repo
#
# Images: official, pinned by digest below, at the versions the CI jobs use (see image_for).
# The image built for an SDK only adds python3 where it is missing (Dockerfile); the one for
# `repo` combines all four toolchains from the same pinned images (Dockerfile.repo).
#
# Caches (Go modules, Maven repository, npm and pip caches, the Python venv) live in
# ${TAURUS_GATES_CACHE:-~/.cache/taurus-sdk-gates}/<target>, so only the first run downloads.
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

# Keep each image in step with its CI workflow (.github/workflows/<sdk>-sdk.yml, and the setup
# steps of repo-checks.yml). To update one: pick the tag, `docker pull` it, and take the digest
# from `docker image inspect --format '{{index .RepoDigests 0}}' <tag>` (the multi-arch index,
# the same digest Docker Hub lists for the tag).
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
    echo "Usage: $0 <go|java|python|typescript|repo|all>" >&2
    exit 2
}

# Builds the image for a target (an SDK or `repo`) and prints its tag.
build_image() {
    local target="$1" id out
    local build=(docker build --quiet)
    if [[ "$target" == repo ]]; then
        id="$(for sdk in "${SDKS[@]}"; do image_for "$sdk"; done | sha256sum | cut -c1-12)"
        build+=(--file "$HERE/Dockerfile.repo"
            --build-arg "GO_IMAGE=$(image_for go)"
            --build-arg "MAVEN_IMAGE=$(image_for java)"
            --build-arg "NODE_IMAGE=$(image_for typescript)"
            --build-arg "PYTHON_IMAGE=$(image_for python)")
    else
        local base
        base="$(image_for "$target")"
        id="${base##*sha256:}"
        id="${id:0:12}"
        build+=(--file "$HERE/Dockerfile" --build-arg "BASE=$base")
    fi
    local tag="taurus-sdk-gates-$target:$id"
    if ! out="$("${build[@]}" --tag "$tag" "$HERE" 2>&1)"; then
        echo "$out" >&2
        return 1
    fi
    echo "$tag"
}

run_one() {
    local target="$1" tag cache
    echo "==> $target"
    tag="$(build_image "$target")"
    cache="$CACHE_ROOT/$target"
    mkdir -p "$cache/home"

    local args=(
        --rm --init
        --cap-drop=ALL --security-opt=no-new-privileges
        --user "$(id -u):$(id -g)"
        --env HOME=/cache/home
        --volume "$ROOT:/src"
        --volume "$cache:/cache"
        # Go: run the image's Go, never download another one (GOTOOLCHAIN=local).
        --env GOPATH=/cache/go --env GOCACHE=/cache/go-build --env GOTOOLCHAIN=local
        # Maven: Java takes user.home from the passwd entry, which this uid does not have.
        --env MAVEN_CONFIG=/cache/home/.m2 --env "MAVEN_OPTS=-Duser.home=/cache/home"
        # Python: a venv per image, in the cache rather than the checkout's .venv. Python's
        # build.sh and the docs extractor both read PYTHON_SDK_VENV.
        --env "PYTHON_SDK_VENV=/cache/venv-${tag##*:}"
    )
    if [[ "$target" == repo ]]; then
        docker run "${args[@]}" --workdir /src "$tag" scripts/gates/repo.sh
    else
        docker run "${args[@]}" --workdir "/src/taurus-protect-sdk-$target" "$tag" ./build.sh gates
    fi
}

[[ $# -eq 1 ]] || usage
case "$1" in
    all)
        failed=()
        for target in "${SDKS[@]}" repo; do
            run_one "$target" || failed+=("$target")
        done
        if [[ ${#failed[@]} -gt 0 ]]; then
            echo "==> gates failed: ${failed[*]}" >&2
            exit 1
        fi
        echo "==> gates passed: ${SDKS[*]} repo"
        ;;
    go|java|python|typescript|repo)
        run_one "$1"
        ;;
    *)
        usage
        ;;
esac
