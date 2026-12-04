# Image for scripts/gates/docker.sh: one official language image, pinned by digest in that
# script, plus python3 when the image lacks it. The docs check (scripts/api-surface) runs
# python3 for every SDK; the Go, Node and Python images ship it, the Maven image does not.
ARG BASE
FROM ${BASE}
USER root
RUN if ! command -v python3 >/dev/null 2>&1; then \
        apt-get update \
        && apt-get install -y --no-install-recommends python3 \
        && rm -rf /var/lib/apt/lists/*; \
    fi
