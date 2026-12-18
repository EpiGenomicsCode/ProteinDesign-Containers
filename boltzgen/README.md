# BoltzGen Singularity / Apptainer Container

[BoltzGen](https://github.com/HannesStark/boltzgen) is a generative model for protein binder design. This directory packages a Singularity/Apptainer image pinned to **BoltzGen `0.3.2`** and launch scripts only — the method and weights are from the upstream authors (Stark et al.).

Model weights are kept **external** on the host (`./models`) so the `.sif` stays around ~5.5 GB and fits within GitHub Container Registry's 10 GB per-layer limit.

## Quick Start

### Option 1: Pull from GitHub Container Registry via ORAS (Recommended)

```bash
# Apptainer (or substitute `singularity` on SingularityCE systems)
apptainer pull boltzgen_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/boltzgen_x86:0.3.2

# Or pull the moving latest tag:
# apptainer pull boltzgen_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/boltzgen_x86:latest
```

> Pass `boltzgen_x86.sif` explicitly as the target filename so `download_models.sh` and `run_boltzgen.sh` locate it automatically.

### Option 2: Build from Definition File

```bash
apptainer build boltzgen_x86.sif boltzgen_x86.def
# or: singularity build boltzgen_x86.sif boltzgen_x86.def
```

## Setup

### 1. Download Model Weights

Core model weights (~6 GB) are downloaded externally to `./models` before running:

```bash
mkdir -p models
chmod +x download_models.sh
./download_models.sh
```

### 2. Directory Structure

```
boltzgen/
├── boltzgen_x86.sif
├── models/
├── run_boltzgen.sh
├── download_models.sh
└── boltzgen_x86.def
```

## Running BoltzGen

```bash
cd /path/to/your/yaml/files
/path/to/run_boltzgen.sh run your_design.yaml --output output_dir
```

Example using upstream examples:

```bash
git clone https://github.com/HannesStark/boltzgen.git
cd boltzgen/examples/binding_disordered_peptides
/path/to/run_boltzgen.sh run tpp4.yaml --output output_tpp4 --num_designs 100
```

## Running on HPC Systems

```bash
#!/bin/bash
#SBATCH --job-name=boltzgen
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --time=24:00:00
#SBATCH --mem=64G

cd /path/to/your/project
/path/to/run_boltzgen.sh run design.yaml --output output --num_designs 10000
```

## Publishing to GHCR (Maintainers)

Prebuilt `.sif` images are published to GitHub Container Registry via ORAS using the manual GitHub Actions workflow [`.github/workflows/build-boltzgen-ghcr.yml`](../.github/workflows/build-boltzgen-ghcr.yml):

1. Open **Actions → Build and Push BoltzGen SIF to GHCR → Run workflow**.
2. Confirm `tag` (default `0.3.2`, matched against the `boltzgen==0.3.2` pin in `boltzgen_x86.def`) and `push_latest` (default `true`). Use `dry_run: true` if you want to verify the build and `.sif` size without pushing.
3. On the **first push**, open the package (`proteindesign-containers/boltzgen_x86`) under the `EpiGenomicsCode` GitHub Packages settings and set visibility to **Public** so users can pull anonymously.

If pushing a locally/HPC-built image manually instead of via GitHub Actions:

```bash
echo "${GHCR_TOKEN}" | apptainer registry login --username "${GITHUB_USER}" --password-stdin oras://ghcr.io
apptainer push \
  --description "BoltzGen 0.3.2 Singularity/Apptainer container (weights external)" \
  --annotation org.opencontainers.image.source=https://github.com/EpiGenomicsCode/ProteinDesign-Containers \
  --annotation org.opencontainers.image.version=0.3.2 \
  boltzgen_x86.sif \
  oras://ghcr.io/epigenomicscode/proteindesign-containers/boltzgen_x86:0.3.2
```

## Attribution & citation

**Upstream:** [HannesStark/boltzgen](https://github.com/HannesStark/boltzgen)

```bibtex
@article{stark2025boltzgen,
    author = {Stark, Hannes and Faltings, Felix and Choi, MinGyu and others},
    title = {{BoltzGen}: Toward Universal Binder Design},
    year = {2025},
    journal = {bioRxiv}
}
```

- [BoltzGen Paper](https://hannes-stark.com/assets/boltzgen.pdf)
- [BoltzGen Documentation](https://github.com/HannesStark/boltzgen#readme)
