#!/bin/bash
# Run BindCraft2 via the Singularity/Apptainer container with host-side AlphaFold2 weights.
# Upstream: https://github.com/PacesaLab/BindCraft2 — cite Tredese et al. 2026 & Pacesa et al. 2025.
# See README.md for attribution and license terms.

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

if [ ! -d "$MODEL_DIR" ] || [ -z "$(ls -A "$MODEL_DIR" 2>/dev/null)" ]; then
    echo "Warning: Model directory $MODEL_DIR is empty or missing." >&2
    echo "Run ./download_models.sh first, or point BINDCRAFT2_MODEL_DIR at existing AlphaFold2 params." >&2
fi

mkdir -p "$MODEL_DIR"
WORK_DIR="$(pwd)"

EXTRA_ARGS=()
# Forward GPU device visibility under --cleanenv (BindCraft2 reads CUDA_VISIBLE_DEVICES to fan out workers).
if [ -n "${CUDA_VISIBLE_DEVICES:-}" ]; then
    EXTRA_ARGS+=(--env "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES}")
fi
if [ -n "${NVIDIA_VISIBLE_DEVICES:-}" ]; then
    EXTRA_ARGS+=(--env "NVIDIA_VISIBLE_DEVICES=${NVIDIA_VISIBLE_DEVICES}")
fi

# Support both ./download_models.sh layout (MODEL_DIR/alphafold/params_*.npz via BINDCRAFT_WEIGHTS=/models)
# and pointing BINDCRAFT2_MODEL_DIR directly at an existing cluster AlphaFold2 params directory.
if [ -n "${BINDCRAFT_AF2_PARAMS:-}" ]; then
    AF2_HOST_DIR="$(cd "$BINDCRAFT_AF2_PARAMS" && pwd)"
    EXTRA_ARGS+=(-B "${AF2_HOST_DIR}:/af2_params" --env BINDCRAFT_AF2_PARAMS=/af2_params)
elif compgen -G "${MODEL_DIR}/params_*.npz" > /dev/null || compgen -G "${MODEL_DIR}/params/params_*.npz" > /dev/null; then
    EXTRA_ARGS+=(--env BINDCRAFT_AF2_PARAMS=/models)
fi

if [ -n "${BINDCRAFT2_BIND:-}" ]; then
    EXTRA_ARGS+=(-B "${BINDCRAFT2_BIND}")
fi

exec "$CONTAINER_BIN" exec --cleanenv --nv --no-home --home /tmp \
    --pwd "$WORK_DIR" \
    -B "$WORK_DIR":"$WORK_DIR" \
    -B "$MODEL_DIR":/models \
    --env BINDCRAFT_WEIGHTS=/models \
    --env XDG_CACHE_HOME=/tmp/.cache \
    --env MPLCONFIGDIR=/tmp/matplotlib \
    --env TMPDIR=/tmp \
    "${EXTRA_ARGS[@]}" \
    "$SIF_FILE" \
    bindcraft "$@"
