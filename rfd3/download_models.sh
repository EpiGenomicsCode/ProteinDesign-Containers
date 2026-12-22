#!/bin/bash
# Download RFdiffusion3 / Foundry checkpoints into ./models (host-side).
# Weights stay outside the SIF (~3.4 GB) so the image stays well within GHCR's 10 GB single-blob limit.
#
# Upstream: https://github.com/RosettaCommons/foundry
# Cite Butcher et al., bioRxiv 2025 (doi:10.1101/2025.09.18.676967) and related
# Foundry papers when using these models — see README.md.

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
MODEL_DIR="${RFD3_MODEL_DIR:-${SCRIPT_DIR}/models}"
SIF_FILE="${RFD3_SIF:-${SCRIPT_DIR}/rfd3_x86.sif}"

# Default: rfd3 only (~3 GB). Use "base-models" (~6 GB) or "all" for the full set.
WHAT="${1:-rfd3}"

if [ ! -e "$SIF_FILE" ]; then
    echo "Error: SIF not found: $SIF_FILE" >&2
    echo "Pull from GHCR: apptainer pull $SIF_FILE oras://ghcr.io/epigenomicscode/proteindesign-containers/rfd3_x86:slim" >&2
    echo "Or build locally: apptainer build $SIF_FILE rfd3_x86.def" >&2
    exit 1
fi

CONTAINER_BIN="$(command -v apptainer || command -v singularity || true)"
if [ -z "$CONTAINER_BIN" ]; then
    echo "Error: Neither apptainer nor singularity found on PATH." >&2
    exit 1
fi

mkdir -p "$MODEL_DIR"

# /app/foundry/.env is removed during SIF %post so python-dotenv find_dotenv()
# returns "" and skips .env persistence cleanly on a read-only SIF without
# requiring --writable-tmpfs (set RFD3_WRITABLE_TMPFS=1 only for legacy SIFs).
EXTRA_ARGS=()
if [ "${RFD3_WRITABLE_TMPFS:-0}" = "1" ]; then
    EXTRA_ARGS+=(--writable-tmpfs)
fi

echo "Downloading Foundry checkpoints ($WHAT) into $MODEL_DIR ..."
echo "This does NOT modify the SIF."

"$CONTAINER_BIN" exec --cleanenv --no-home --home /tmp "${EXTRA_ARGS[@]}" \
    -B "$MODEL_DIR":/models \
    --env XDG_CACHE_HOME=/tmp/.cache \
    --env TMPDIR=/tmp \
    --env FOUNDRY_CHECKPOINT_DIRS=/models \
    "$SIF_FILE" \
    foundry install "$WHAT" --checkpoint-dir /models

echo "Download complete. Weights in: $MODEL_DIR"
ls -lh "$MODEL_DIR"
