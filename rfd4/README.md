# RFD4-Proteina Singularity / Apptainer Container

[RFD4-Proteina](https://github.com/RosettaCommons/RFD4-Proteina) is a flow-matching foundation model developed by the Baker Lab (Institute for Protein Design) and NVIDIA GenAIR for joint sequence–structure co-design across monomers, protein and DNA binders, antibodies/nanobodies, enzymes/motif scaffolding, and small-molecule binding pockets.

This directory packages a Singularity/Apptainer image pinned to **RFD4-Proteina `0.0.3`** (`all-cuda12` / PyTorch `cu126` + fused cuEquivariance + TMol CUDA operators for broad CUDA 12.x and CUDA 13.x HPC driver compatibility) and launch scripts only — the scientific method and weights belong to the upstream authors.

Model weights (`nvidia/RFD4-Proteina`, ~1.7 GB including the autoencoder) are cached **externally** on the host (`./models`) so the `.sif` fits comfortably within GitHub Container Registry's 10 GB per-layer limit.

**CLIs in the image:** `rfd4-generate`, `rfd4-evaluate`, `rfd4-train`, `rfd4-train-ae`

## Quick Start

### Option 1: Pull from GitHub Container Registry via ORAS (Recommended)

```bash
# Apptainer (or substitute `singularity` on SingularityCE systems)
apptainer pull rfd4_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/rfd4_x86:0.0.3

# Or pull the moving latest tag:
# apptainer pull rfd4_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/rfd4_x86:latest
```

> Pass `rfd4_x86.sif` explicitly as the target filename so `download_models.sh` and `run_rfd4.sh` locate it automatically.

### Option 2: Build from Definition File

```bash
apptainer build rfd4_x86.sif rfd4_x86.def
# or: singularity build rfd4_x86.sif rfd4_x86.def
```

## Setup

### 1. Download Model Weights

Download the released Hugging Face model bundle (`nvidia/RFD4-Proteina`, ~1.7 GB) and CDR torsion reference data into `./models` on a login node:

```bash
mkdir -p models
chmod +x download_models.sh run_rfd4.sh
./download_models.sh
```

*(If your Hugging Face environment requires authentication, export `HF_TOKEN=...` before running `./download_models.sh`; public weights need no token.)*

### 2. Directory Structure

```
rfd4/
├── rfd4_x86.sif
├── models/                  # External Hugging Face cache (HF_HOME=/models) & DATA_PATH (/models/data)
├── run_rfd4.sh
├── download_models.sh
└── rfd4_x86.def
```

## Running RFD4-Proteina

`run_rfd4.sh` invokes `rfd4-generate` by default (or pass `rfd4-evaluate`, `python`, or `bash` as the first argument).

### Example: De Novo Binder Design via YAML Spec

Create a `binder.yaml` design specification (this example uses the cropped PD-L1 structure shipped inside the container at `/opt/rfd4/docs/examples/inputs/5o45_cropped.cif.zst`; replace `input:` with your own `.cif` or `.pdb` path):

```yaml
binder:
  input: /opt/rfd4/docs/examples/inputs/5o45_cropped.cif.zst
  contig: "50-120, /0, A17-131"
  conditions:
    C_CRDGRP:
      1:
        - select: "sel('A/*/*/[N,CA,C,O]')"
    C_SEQ:
      true:
        - select: "sel('A')"
```

Run generation:

```bash
# Quick smoke test (skips scoring and torch.compile warm-up)
/path/to/rfd4/run_rfd4.sh \
  inference_experiment=quickstart \
  inputs=binder.yaml \
  out_dir=./runs/first

# Standard generation run (quote '~metrics' so your shell does not expand ~)
/path/to/rfd4/run_rfd4.sh \
  inputs=binder.yaml \
  num_replicates=4 \
  out_dir=./runs/pdl1_binders \
  '~metrics'
```

Generated structures are written to `<out_dir>/inference_samples/`.

### Scoring / Evaluation CLI & Python API

```bash
# Evaluate generated structures
/path/to/rfd4/run_rfd4.sh rfd4-evaluate --help

# Run a Python script using the rfd4_proteina API inside the container
/path/to/rfd4/run_rfd4.sh python my_design_script.py
```

| Environment variable | Default | Purpose |
|----------------------|---------|---------|
| `RFD4_SIF` | `./rfd4_x86.sif` | Path to the RFD4-Proteina `.sif` image |
| `RFD4_MODEL_DIR` | `./models` | Host directory bind-mounted to `/models` (`HF_HOME=/models`, `DATA_PATH=/models/data`) |
| `RFD4_BIND` | *(unset)* | Optional extra `-B host:container` bind mount |
| `HF_TOKEN` | *(unset)* | Forwarded into the container when set on the host |

For detailed condition specifications (fixed motifs, hotspots, burial, hydrogen bonds, partial diffusion, antibodies/nanobodies, enzymes, and small molecules), see the [RFD4-Proteina Documentation](https://rfd4-proteina.org/latest/).

## Running on HPC Systems (SLURM)

```bash
#!/bin/bash
#SBATCH --job-name=rfd4
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=12:00:00

cd /path/to/your/project
/path/to/rfd4/run_rfd4.sh \
  inputs=design.yaml \
  num_replicates=50 \
  out_dir=./runs/campaign1 \
  '~metrics'
```

## Publishing to GHCR (Maintainers)

Prebuilt `.sif` images are published to GitHub Container Registry via ORAS using the manual GitHub Actions workflow [`.github/workflows/build-rfd4-ghcr.yml`](../.github/workflows/build-rfd4-ghcr.yml):

1. Open **Actions → Build and Push RFD4-Proteina SIF to GHCR → Run workflow**.
2. Confirm `tag` (default `0.0.3`, matched against `Version 0.0.3` in `rfd4_x86.def`) and `push_latest` (default `true`). Use `dry_run: true` to verify the build and `.sif` size without pushing.
3. On the **first push**, open the package (`proteindesign-containers/rfd4_x86`) under the `EpiGenomicsCode` GitHub Packages settings and set visibility to **Public** so users can pull anonymously.

If pushing a locally/HPC-built image manually instead of via GitHub Actions:

```bash
echo "${GHCR_TOKEN}" | apptainer registry login --username "${GITHUB_USER}" --password-stdin oras://ghcr.io
apptainer push \
  --description "RFD4-Proteina 0.0.3 Singularity/Apptainer container (CUDA 12, weights external)" \
  --annotation org.opencontainers.image.source=https://github.com/EpiGenomicsCode/ProteinDesign-Containers \
  --annotation org.opencontainers.image.version=0.0.3 \
  rfd4_x86.sif \
  oras://ghcr.io/epigenomicscode/proteindesign-containers/rfd4_x86:0.0.3
```

## Attribution & citation

**Upstream software:** [RosettaCommons/RFD4-Proteina](https://github.com/RosettaCommons/RFD4-Proteina)  
**Model weights:** [nvidia/RFD4-Proteina on Hugging Face](https://huggingface.co/nvidia/RFD4-Proteina)  
**Documentation:** [rfd4-proteina.org](https://rfd4-proteina.org/latest/)

Please cite RFD4-Proteina when using this container in research:

```bibtex
@article{corley2026rfd4proteina,
  title   = {Biomolecular design through latent reasoning with {RFD4-Proteina}},
  author  = {Corley, Nathaniel and Didi, Kieran and Kazman, Maxwell W. and Brent, Rafael I. and others},
  year    = {2026},
  journal = {bioRxiv},
  doi     = {10.64898/2026.11.12.766037},
  url     = {https://www.biorxiv.org/content/10.64898/2026.11.12.766037v1}
}
```

## License note

Packaging scripts in this directory are under the repository MIT license. Upstream RFD4-Proteina code is licensed under the **BSD 3-Clause License** ([upstream LICENSE](https://github.com/RosettaCommons/RFD4-Proteina/blob/main/LICENSE)); model checkpoints are subject to the terms on their [Hugging Face model card](https://huggingface.co/nvidia/RFD4-Proteina).
