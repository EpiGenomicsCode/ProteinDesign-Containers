#!/bin/bash
# Download RFdiffusion3 / Foundry checkpoints into ./models (host-side).
# Weights stay outside the SIF so the image stays under Psy Labs' ~9 GB limit.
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
    echo "Build with: singularity build rfd3_x86.sif rfd3_x86.def" >&2
    echo "Or pull: singularity pull library://rfd3/default/rfd3_x86:slim" >&2
    exit 1
fi

mkdir -p "$MODEL_DIR"

# foundry install updates /app/foundry/.env via dotenv.
# Use --writable-tmpfs so that write succeeds on the read-only SIF.
# Do NOT bind-mount foundry.env here — os.replace() on a bind-mounted file
# fails with "Device or resource busy". Inference launchers bind foundry.env.
echo "Downloading Foundry checkpoints ($WHAT) into $MODEL_DIR ..."
echo "This does NOT modify the SIF."

singularity exec --cleanenv --no-home --home /tmp --writable-tmpfs \
    -B "$MODEL_DIR":/models \
    --env XDG_CACHE_HOME=/tmp/.cache \
    --env TMPDIR=/tmp \
    --env FOUNDRY_CHECKPOINT_DIRS=/models \
    "$SIF_FILE" \
    foundry install "$WHAT" --checkpoint-dir /models

echo "Download complete. Weights in: $MODEL_DIR"
ls -lh "$MODEL_DIR"
