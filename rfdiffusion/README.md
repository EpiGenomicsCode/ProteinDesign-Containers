# RFdiffusion Singularity / Apptainer Container

Singularity/Apptainer packaging for **[RFdiffusion](https://github.com/RosettaCommons/RFdiffusion)** (`1.1.0`, original RoseTTAFold diffusion), developed by the Baker Lab and collaborators at the Institute for Protein Design, University of Washington.

This directory contains only the container definition and a convenience launcher. For design protocols, inputs, and scientific documentation, use the [official RFdiffusion repository](https://github.com/RosettaCommons/RFdiffusion).

All 9 upstream RFdiffusion model checkpoints (~4.1 GB) are **baked directly into the `.sif`** (~7 GB total, within GitHub Container Registry's 10 GB single-blob limit), so no separate weight download step is required after pulling.

## Quick Start

### Option 1: Pull from GitHub Container Registry via ORAS (Recommended)

```bash
# Apptainer (or substitute `singularity` on SingularityCE systems)
apptainer pull rfdiffusion_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/rfdiffusion_x86:1.1.0

# Or pull the moving latest tag:
# apptainer pull rfdiffusion_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/rfdiffusion_x86:latest
```

> Pass `rfdiffusion_x86.sif` explicitly as the target filename so `run_rfdiffusion_launcher.py` locates it automatically when placed in this directory (or point `RFDIFFUSION_SIF` / `--sif_path` to it).

### Option 2: Build from Definition File

From the repository root (after setting `#SBATCH` placeholders in `build_container.slurm`):

```bash
sbatch build_container.slurm /path/to/build/directory
```

Or locally:

```bash
apptainer build rfdiffusion_x86.sif rfdiffusion_x86.def
# or: singularity build rfdiffusion_x86.sif rfdiffusion_x86.def
```

Model weights are downloaded during the image build via the upstream `scripts/download_models.sh`.

## Running

Requires `pip install spython absl-py`.

```bash
# Uses ./rfdiffusion_x86.sif automatically if present, or set RFDIFFUSION_SIF
export RFDIFFUSION_SIF=/path/to/rfdiffusion_x86.sif

python run_rfdiffusion_launcher.py \
  --input_pdb /path/to/input.pdb \
  --output_prefix /path/to/out/design \
  --num_designs 5 \
  "contigmap.contigs=[100-100]"
```

Or with `apptainer exec --nv` / `singularity exec --nv` and manual bind mounts (see `%runscript` in `rfdiffusion_x86.def`).

## Directory structure

```
rfdiffusion/
├── rfdiffusion_x86.sif         # Pulled from GHCR or built locally
├── rfdiffusion_x86.def
└── run_rfdiffusion_launcher.py
```

## Publishing to GHCR (Maintainers)

Prebuilt `.sif` images are published to GitHub Container Registry via ORAS using the manual GitHub Actions workflow [`.github/workflows/build-rfdiffusion-ghcr.yml`](../.github/workflows/build-rfdiffusion-ghcr.yml):

1. Open **Actions → Build and Push RFdiffusion SIF to GHCR → Run workflow**.
2. Confirm `tag` (default `1.1.0`) and `push_latest` (default `true`). Use `dry_run: true` to verify the build, imports, baked-in checkpoints, and `.sif` size without pushing.
3. On the **first push**, open the package (`proteindesign-containers/rfdiffusion_x86`) under the `EpiGenomicsCode` GitHub Packages settings and set visibility to **Public** so users can pull anonymously.

If pushing a locally/HPC-built image manually instead of via GitHub Actions:

```bash
echo "${GHCR_TOKEN}" | apptainer registry login --username "${GITHUB_USER}" --password-stdin oras://ghcr.io
apptainer push \
  --description "RFdiffusion 1.1.0 Singularity/Apptainer container (weights baked in)" \
  --annotation org.opencontainers.image.source=https://github.com/EpiGenomicsCode/ProteinDesign-Containers \
  --annotation org.opencontainers.image.version=1.1.0 \
  rfdiffusion_x86.sif \
  oras://ghcr.io/epigenomicscode/proteindesign-containers/rfdiffusion_x86:1.1.0
```

## Attribution & citation

**Upstream:** [RosettaCommons/RFdiffusion](https://github.com/RosettaCommons/RFdiffusion)  
RFdiffusion builds on RoseTTAFold (Baek, DiMaio, and colleagues). Please cite:

```bibtex
@article{watson2023rfdiffusion,
  title={De novo design of protein structure and function with {RFdiffusion}},
  author={Watson, Joseph L. and Juergens, David and Bennett, Nathaniel R. and Trippe, Brian L. and Yim, Jason and Eisenach, Helen E. and Ahern, Woody and Borst, Andrew J. and Ragotte, Robert J. and Milles, Lukas F. and Wicky, Basile I. M. and Hanikel, Nikita and Pellock, Samuel J. and Courbet, Alexis and Sheffler, William and Wang, Jue and Venkatesh, Preetham and Sappington, Isaac and Torres, Susana V{\'a}zquez and Lauko, Anna and De Bortoli, Valentin and Mathieu, Emile and Ovchinnikov, Sergey and Barzilay, Regina and Jaakkola, Tommi S. and DiMaio, Frank and Baek, Minkyung and Baker, David},
  journal={Nature},
  volume={620},
  pages={1089--1100},
  year={2023},
  doi={10.1038/s41586-023-06415-8}
}
```

Preprint: [bioRxiv 10.1101/2022.12.09.519842](https://doi.org/10.1101/2022.12.09.519842)

## License note

This packaging code is under the repository MIT license. RFdiffusion itself is subject to its upstream license terms.
