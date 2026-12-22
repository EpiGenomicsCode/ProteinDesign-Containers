#!/bin/bash
# Run RFD4-Proteina via the Singularity/Apptainer container with host-side weights.
# Upstream: https://github.com/RosettaCommons/RFD4-Proteina — cite Corley et al. 2026.
# See README.md for attribution.

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
MODEL_DIR="${RFD4_MODEL_DIR:-${SCRIPT_DIR}/models}"
SIF_FILE="${RFD4_SIF:-${SCRIPT_DIR}/rfd4_x86.sif}"

if [ ! -e "$SIF_FILE" ]; then
    echo "Error: SIF not found: $SIF_FILE" >&2
    echo "Pull from GHCR: apptainer pull $SIF_FILE oras://ghcr.io/epigenomicscode/proteindesign-containers/rfd4_x86:0.0.3" >&2
    echo "Or build locally: apptainer build $SIF_FILE rfd4_x86.def" >&2
    exit 1
fi

CONTAINER_BIN="$(command -v apptainer || command -v singularity || true)"
if [ -z "$CONTAINER_BIN" ]; then
    echo "Error: Neither apptainer nor singularity found on PATH." >&2
    exit 1
fi

if [ ! -d "$MODEL_DIR/hub" ]; then
    echo "Warning: Hugging Face cache $MODEL_DIR/hub not found." >&2
    echo "Run ./download_models.sh on a login node before running on offline compute nodes." >&2
fi

mkdir -p "$MODEL_DIR/data"
WORK_DIR="$(pwd)"

EXTRA_ARGS=()
for var in CUDA_VISIBLE_DEVICES NVIDIA_VISIBLE_DEVICES HF_TOKEN WANDB_API_KEY CC CXX; do
    if [ -n "${!var:-}" ]; then
        EXTRA_ARGS+=(--env "${var}=${!var}")
    fi
done

if [ -n "${RFD4_BIND:-}" ]; then
    EXTRA_ARGS+=(-B "${RFD4_BIND}")
fi

CMD=("rfd4-generate")
if [ $# -eq 0 ]; then
    CMD=("rfd4-generate" "--help")
elif [[ "$1" == "rfd4-generate" || "$1" == "rfd4-evaluate" || "$1" == "rfd4-train" || "$1" == "rfd4-train-ae" || "$1" == "python" || "$1" == "python3" || "$1" == "bash" ]]; then
    CMD=("$@")
else
    CMD=("rfd4-generate" "$@")
fi

exec "$CONTAINER_BIN" exec --cleanenv --nv --no-home --home /tmp \
    --pwd "$WORK_DIR" \
    -B "$WORK_DIR":"$WORK_DIR" \
    -B "$MODEL_DIR":/models \
    --env HF_HOME=/models \
    --env DATA_PATH=/models/data \
    --env PYTHONNOUSERSITE=1 \
    --env TMOL_DISABLE_WHEEL_FETCH=1 \
    --env TMOL_JIT_FALLBACK=0 \
    --env TMOL_USE_JIT=0 \
    --env XDG_CACHE_HOME=/tmp/.cache \
    --env TRITON_CACHE_DIR=/tmp/.triton \
    --env TORCHINDUCTOR_CACHE_DIR=/tmp/torchinductor \
    --env NUMBA_CACHE_DIR=/tmp/numba_cache \
    --env MPLCONFIGDIR=/tmp/matplotlib \
    --env TMPDIR=/tmp \
    "${EXTRA_ARGS[@]}" \
    "$SIF_FILE" \
    "${CMD[@]}"
