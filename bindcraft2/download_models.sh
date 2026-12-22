#!/bin/bash
# Download AlphaFold2 parameter weights (~5.3 GB) for BindCraft2 into ./models.
# ProteinMPNN weights are already bundled inside the BindCraft2 package in the SIF.
#
# Upstream: https://github.com/PacesaLab/BindCraft2
# Cite Tredese et al. 2026 (doi:10.5281/zenodo.24438235) and Pacesa et al., Nature 2025 — see README.md.

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
MODEL_DIR="${BINDCRAFT2_MODEL_DIR:-${SCRIPT_DIR}/models}"
SIF_FILE="${BINDCRAFT2_SIF:-${SCRIPT_DIR}/bindcraft2_x86.sif}"

if [ ! -e "$SIF_FILE" ]; then
    echo "Error: SIF not found: $SIF_FILE" >&2
    echo "Pull from GHCR: apptainer pull $SIF_FILE oras://ghcr.io/epigenomicscode/proteindesign-containers/bindcraft2_x86:1.0.4" >&2
    echo "Or build locally: apptainer build $SIF_FILE bindcraft2_x86.def" >&2
    exit 1
fi

CONTAINER_BIN="$(command -v apptainer || command -v singularity || true)"
if [ -z "$CONTAINER_BIN" ]; then
    echo "Error: Neither apptainer nor singularity found on PATH." >&2
    exit 1
fi

mkdir -p "$MODEL_DIR"

echo "Downloading AlphaFold2 parameters for BindCraft2 into $MODEL_DIR/alphafold ..."
echo "This does NOT modify the SIF."

"$CONTAINER_BIN" exec --cleanenv --no-home --home /tmp \
    -B "$MODEL_DIR":/models \
    --env BINDCRAFT_WEIGHTS=/models \
    --env XDG_CACHE_HOME=/tmp/.cache \
    --env MPLCONFIGDIR=/tmp/matplotlib \
    --env TMPDIR=/tmp \
    "$SIF_FILE" \
    bindcraft fetch-weights

echo "Download complete. Weights are located in: $MODEL_DIR"
ls -lh "$MODEL_DIR/alphafold"
