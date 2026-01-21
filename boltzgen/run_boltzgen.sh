#!/bin/bash

# This script runs BoltzGen using the Singularity container with the downloaded weights.

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
MODEL_DIR="${SCRIPT_DIR}/models"
SIF_FILE="${SCRIPT_DIR}/boltzgen_x86.sif"

if [ ! -f "$SIF_FILE" ]; then
    echo "Error: $SIF_FILE not found."
    exit 1
fi

if [ ! -d "$MODEL_DIR" ] || [ -z "$(ls -A "$MODEL_DIR")" ]; then
    echo "Warning: Model directory $MODEL_DIR is empty or missing."
    echo "Please run ./download_models.sh first."
fi

# Run boltzgen with GPU support (--nv) and bind the models directory
# --cleanenv prevents host environment variables from breaking the container
# --no-home prevents host's Python packages from shadowing container packages
# Redirect all cache directories to /tmp since home is not mounted
singularity exec --cleanenv --nv --no-home \
    -B "$MODEL_DIR":/models \
    --env HF_HOME=/models \
    --env HOME=/tmp \
    --env XDG_CACHE_HOME=/tmp/.cache \
    --env TRITON_CACHE_DIR=/tmp/.triton \
    --env NUMBA_CACHE_DIR=/tmp/numba_cache \
    --env MPLCONFIGDIR=/tmp/matplotlib \
    "$SIF_FILE" \
    boltzgen "$@"
