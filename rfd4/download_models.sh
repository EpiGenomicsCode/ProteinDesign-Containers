#!/bin/bash
# Download RFD4-Proteina released Hugging Face model bundle (~1.7 GB, including autoencoder)
# and antibody CDR torsion reference data into ./models (host-side HF_HOME).
#
# Upstream: https://github.com/RosettaCommons/RFD4-Proteina
# Cite Corley et al., bioRxiv 2026 (doi:10.64898/2026.11.12.766037) — see README.md.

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

mkdir -p "$MODEL_DIR/data"

EXTRA_ARGS=()
if [ -n "${HF_TOKEN:-}" ]; then
    EXTRA_ARGS+=(--env "HF_TOKEN=${HF_TOKEN}")
fi

echo "Downloading RFD4-Proteina model weights into $MODEL_DIR ..."
echo "This does NOT modify the SIF."

"$CONTAINER_BIN" exec --cleanenv --no-home --home /tmp \
    -B "$MODEL_DIR":/models \
    --env HF_HOME=/models \
    --env DATA_PATH=/models/data \
    --env XDG_CACHE_HOME=/tmp/.cache \
    --env TMPDIR=/tmp \
    "${EXTRA_ARGS[@]}" \
    "$SIF_FILE" \
    bash -c '
        set -euo pipefail
        source /opt/rfd4/scripts/oracle_artifacts.sh
        resolve_hf_release /opt/rfd4/configs/inference.yaml
        echo ">>> Caching pinned RFD4-Proteina model bundle (${HF_RELEASE_REPO} @ ${HF_RELEASE_REVISION:-main})..."
        hf download "${HF_RELEASE_REPO}" config.json model.safetensors ${HF_RELEASE_REVISION:+--revision "${HF_RELEASE_REVISION}"}
        if [ -n "${HF_RELEASE_REVISION:-}" ]; then
            hf download "${HF_RELEASE_REPO}" config.json model.safetensors
        fi
        echo ">>> Caching CDR torsion reference data for antibody metrics..."
        hf download "${HF_RELEASE_REPO}" --repo-type dataset --include "metrics/cdr_torsion_data/*"
    '

echo "Download complete. Weights cached under: $MODEL_DIR"
ls -lh "$MODEL_DIR/hub"
