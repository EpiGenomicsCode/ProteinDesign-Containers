# BindCraft2 Singularity / Apptainer Container

[BindCraft2](https://github.com/PacesaLab/BindCraft2) is an automated *de novo* protein binder design suite supporting miniproteins, large binders, linear and cyclic peptides, VHH nanobodies, scFvs, Fabs, Ankyrin Repeat Proteins (ARPs), and multi-state/multi-target objectives. This directory packages a Singularity/Apptainer image pinned to **BindCraft2 `1.0.4`** (`cuda12` JAX/cuEquivariance profile for broad CUDA 12.x and CUDA 13.x HPC driver compatibility) and convenience launch scripts only — the scientific method and code belong to the upstream authors (Pacesa Lab, University of Zurich).

ProteinMPNN weights ship inside the package, while AlphaFold 2 parameter weights (~5.3 GB) are kept **external** on the host (`./models/alphafold`) so the `.sif` stays around ~2.5 GB and fits well within GitHub Container Registry's 10 GB per-layer limit.

## Quick Start

### Option 1: Pull from GitHub Container Registry via ORAS (Recommended)

```bash
# Apptainer (or substitute `singularity` on SingularityCE systems)
apptainer pull bindcraft2_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/bindcraft2_x86:1.0.4

# Or pull the moving latest tag:
# apptainer pull bindcraft2_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/bindcraft2_x86:latest
```

> Pass `bindcraft2_x86.sif` explicitly as the target filename so `download_models.sh` and `run_bindcraft2.sh` locate it automatically.

### Option 2: Build from Definition File

```bash
apptainer build bindcraft2_x86.sif bindcraft2_x86.def
# or: singularity build bindcraft2_x86.sif bindcraft2_x86.def
```

## Setup

### 1. Download AlphaFold 2 Model Weights

Download the required AlphaFold 2 parameter checkpoints (~5.3 GB) externally to `./models/alphafold` on a login node before running on compute nodes:

```bash
mkdir -p models
chmod +x download_models.sh run_bindcraft2.sh
./download_models.sh
```

> **Reusing existing cluster AlphaFold 2 weights:** If your HPC cluster already provides AlphaFold 2 parameters (`params_model_1_ptm.npz` through `params_model_5_multimer_v3.npz`), you can skip `./download_models.sh` and export `BINDCRAFT2_MODEL_DIR=/path/to/alphafold/params` (or `BINDCRAFT_AF2_PARAMS=/path/to/alphafold/params`).

### 2. Directory Structure

```
bindcraft2/
├── bindcraft2_x86.sif
├── models/                  # External AlphaFold2 weights (./models/alphafold)
├── run_bindcraft2.sh
├── download_models.sh
└── bindcraft2_x86.def
```

## Running BindCraft2

### Verify GPU Detection

Before running a long campaign, verify that JAX detects your allocated GPU(s) (`CudaDevice`, not `CpuDevice`):

```bash
apptainer exec --cleanenv --nv --no-home --home /tmp bindcraft2_x86.sif \
  python3 -c "import jax; print(jax.devices())"
```

### Design Against Your Own Target

Place your target structure (`target.pdb`, `.cif`, or `.fasta`) alongside a `design.json` campaign file:

```json
{
  "targets": [{"name": "my_target", "target_path": "target.pdb", "chains": "A"}],
  "modality": "binder",
  "binder_lengths": [80, 80],
  "number_of_final_designs": 10,
  "project_folder": "results/my_target"
}
```

Run the campaign:

```bash
/path/to/bindcraft2/run_bindcraft2.sh design design.json
```

### Examples with Shipped Targets and Modalities

Shipped targets, modalities (`binder`, `large_binder`, `peptide`, `cyclic_peptide`, `VHH`, `ARP`, `scFv`, `Fab`, `homo_oligomer`, `multidomain`), and example campaigns live at `/opt/bindcraft` inside the container:

```bash
# List available modalities, properties, and shipped targets
/path/to/bindcraft2/run_bindcraft2.sh design --list-modalities
/path/to/bindcraft2/run_bindcraft2.sh design --list-properties
/path/to/bindcraft2/run_bindcraft2.sh design --list-targets

# Run the shipped PD-L1 example into ./results/pdl1_vhh as humanized VHHs
/path/to/bindcraft2/run_bindcraft2.sh design /opt/bindcraft/examples/pdl1.json \
  --modality VHH --humanize --set 'project_folder=results/pdl1_vhh'

# Re-rank or inspect filter outcomes on an existing campaign
/path/to/bindcraft2/run_bindcraft2.sh rank results/pdl1_vhh --on i_pTM
/path/to/bindcraft2/run_bindcraft2.sh filter results/pdl1_vhh
```

| Environment variable | Default | Purpose |
|----------------------|---------|---------|
| `BINDCRAFT2_SIF` | `./bindcraft2_x86.sif` | Path to the BindCraft2 `.sif` image |
| `BINDCRAFT2_MODEL_DIR` | `./models` | Host directory holding `alphafold/` (or AF2 `params_*.npz`) |
| `BINDCRAFT_AF2_PARAMS` | *(unset)* | Optional explicit host directory holding AF2 `params_*.npz` |
| `BINDCRAFT2_BIND` | *(unset)* | Optional extra `-B host:container` bind mount |

## Running on HPC Systems (SLURM)

BindCraft2 reads `CUDA_VISIBLE_DEVICES` to fan out one design worker per allocated GPU, so always request GPUs explicitly via `--gres=gpu:N` or `--gpus-per-node=N`:

```bash
#!/bin/bash
#SBATCH --job-name=bindcraft2
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=24:00:00

cd /path/to/your/project
/path/to/bindcraft2/run_bindcraft2.sh design design.json
```

## Publishing to GHCR (Maintainers)

Prebuilt `.sif` images are published to GitHub Container Registry via ORAS using the manual GitHub Actions workflow [`.github/workflows/build-bindcraft2-ghcr.yml`](../.github/workflows/build-bindcraft2-ghcr.yml):

1. Open **Actions → Build and Push BindCraft2 SIF to GHCR → Run workflow**.
2. Confirm `tag` (default `1.0.4`, matched against `Version 1.0.4` in `bindcraft2_x86.def`) and `push_latest` (default `true`). Use `dry_run: true` to verify the build and `.sif` size without pushing.
3. On the **first push**, open the package (`proteindesign-containers/bindcraft2_x86`) under the `EpiGenomicsCode` GitHub Packages settings and set visibility to **Public** so users can pull anonymously.

If pushing a locally/HPC-built image manually instead of via GitHub Actions:

```bash
echo "${GHCR_TOKEN}" | apptainer registry login --username "${GITHUB_USER}" --password-stdin oras://ghcr.io
apptainer push \
  --description "BindCraft2 1.0.4 Singularity/Apptainer container (CUDA 12, weights external)" \
  --annotation org.opencontainers.image.source=https://github.com/EpiGenomicsCode/ProteinDesign-Containers \
  --annotation org.opencontainers.image.version=1.0.4 \
  bindcraft2_x86.sif \
  oras://ghcr.io/epigenomicscode/proteindesign-containers/bindcraft2_x86:1.0.4
```

## Attribution & citation

**Upstream:** [PacesaLab/BindCraft2](https://github.com/PacesaLab/BindCraft2) (Pacesa Lab, University of Zurich)

Please cite BindCraft2 and its foundational methods when using this container in research:

```bibtex
@software{tredese2026bindcraft2,
  author    = {Tredese, L. and M{\"a}eots, M.-E. and Chernova, E. and Derni{\v{c}}, J. and Sch{\"a}rrer, T. and Pacesa, M.},
  title     = {{BindCraft2}},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24438235},
  url       = {https://doi.org/10.5281/zenodo.24438235}
}

@article{pacesa2025bindcraft,
  title   = {One-shot design of functional protein binders with {BindCraft}},
  author  = {Pacesa, Martin and Nickel, Lennart and Schellhaas, Christian and Schmidt, Joseph and Pyatova, Ekaterina and Kissling, Lucas and Barendse, Patrick and Choudhury, Jagrity and Kapoor, Srajan and Alcaraz-Serna, Ana and others},
  journal = {Nature},
  volume  = {646},
  pages   = {483--492},
  year    = {2025},
  doi     = {10.1038/s41586-025-09429-6}
}
```

## License note

Packaging scripts in this directory are under the repository MIT license. Upstream BindCraft2 is distributed under the **BindCraft2 Source-Available License (Hosting-Restricted)** (see `/opt/bindcraft/LICENSE` inside the image or [upstream LICENSE](https://github.com/PacesaLab/BindCraft2/blob/main/LICENSE)): it is free for academic and internal commercial use and permits redistributing containers for users to run on their own infrastructure, **excluding** offering BindCraft2 to third parties as a hosted service / SaaS / web API without a separate commercial license from the copyright holders. AlphaFold 2 parameters are downloaded separately by the user under their upstream license terms.
