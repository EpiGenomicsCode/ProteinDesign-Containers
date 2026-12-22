<p align="center">
  <img src="assets/proteindesign-containers-banner.jpg" alt="Protein Design Containers — RFdiffusion · RFdiffusion3 · RFD4-Proteina · BoltzGen · BindCraft2 (Apptainer / Singularity)" width="100%">
</p>

<p align="center">
  <a href="https://github.com/orgs/EpiGenomicsCode/packages?repo_name=ProteinDesign-Containers">
    <img src="https://img.shields.io/badge/GHCR-oras%3A%2F%2Fghcr.io-0d5c63?logo=github" alt="GHCR ORAS Registry">
  </a>
  <a href="https://apptainer.org/">
    <img src="https://img.shields.io/badge/Apptainer_%2F_Singularity-%E2%89%A51.1_%2F_%E2%89%A53.6-1d7088" alt="Apptainer / Singularity">
  </a>
  <a href="https://developer.nvidia.com/cuda-gpus">
    <img src="https://img.shields.io/badge/NVIDIA_GPU---nv_(Linux_x86__64)-1d7088?logo=nvidia&logoColor=white" alt="NVIDIA GPU Linux x86_64">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/Packaging_License-MIT-e0a96d.svg" alt="Packaging License: MIT">
  </a>
</p>

<p align="center">
  <strong>Version-pinned Apptainer / Singularity container definitions and launchers for open-source protein design on HPC clusters.</strong><br>
  Maintained by the <a href="https://github.com/EpiGenomicsCode">EpiGenomicsCode (EGC)</a> community.
</p>

<p align="center">
  <a href="#which-container-do-i-need">Design Guide</a> &middot;
  <a href="#container-catalog">Container Catalog</a> &middot;
  <a href="#quick-start">Quick Start</a> &middot;
  <a href="#hpc-execution--troubleshooting">HPC Guide</a> &middot;
  <a href="#repository-layout">Layout</a> &middot;
  <a href="#attribution--citation">Citation</a> &middot;
  <a href="#acknowledgements--license">License</a>
</p>

---

> **Scope & Attribution:** This repository provides **container definitions and convenience HPC launchers only**. Scientific methods, model weights, and primary documentation belong to the original upstream authors — please cite their publications when using these tools in research (see [Attribution & Citation](#attribution--citation)).

---

## Which Container Do I Need?

| Design task or goal | Container | What you get |
| --- | --- | --- |
| **All-atom joint sequence–structure co-design** (binders, monomers, DNA binders, antibodies/VHHs, enzymes, ligand pockets) | [`rfd4/`](rfd4/) (**RFD4-Proteina**) | Flow-matching co-design from YAML condition specs or annotated CIFs with motif, hotspot, H-bond & burial constraints |
| **All-atom diffusion + inverse folding + refolding** (proteins, nucleic acids, ligands/glycans) | [`rfd3/`](rfd3/) (**RFdiffusion3 / Foundry**) | Unified Foundry image exposing `rfd3`, `rfd3na`, `rf3` structure prediction, and `mpnn` (ProteinMPNN + LigandMPNN) |
| **End-to-end universal binder pipeline** (proteins, disordered peptides, non-protein ligands/glycans) | [`boltzgen/`](boltzgen/) (**BoltzGen**) | Automated 6-step design → inverse folding → Boltz-2 complex folding → analysis & ranking |
| **Automated AF2 hallucination binder campaigns** (miniproteins, linear/cyclic peptides, VHH, scFv, Fab, ARP) | [`bindcraft2/`](bindcraft2/) (**BindCraft2**) | Multi-GPU trajectory fan-out, positive/detargeting multi-target optimization, built-in ProteinMPNN redesign & AF2 filtering |
| **Classic geometric backbone diffusion & motif scaffolding** | [`rfdiffusion/`](rfdiffusion/) (**RFdiffusion 1.1.0**) | Original SE(3) backbone diffusion with checkpoints baked into the `.sif` *(pair with `mpnn` in [`rfd3/`](rfd3/) for sequence design)* |

---

## Container Catalog

| Container | Definition File | Docs | Model Weights | GHCR `oras://` Tag | Pinned Stack & CUDA Profile |
| --- | --- | --- | --- | --- | --- |
| [`rfdiffusion`](rfdiffusion/) | [`rfdiffusion_x86.def`](rfdiffusion/rfdiffusion_x86.def) | [`rfdiffusion/README.md`](rfdiffusion/README.md) | Baked into `.sif` | `rfdiffusion_x86:1.1.0` | RFdiffusion `1.1.0`, PyTorch `1.12.1+cu116`, DGL `1.0.2` (CUDA 11.6) |
| [`rfd3`](rfd3/) | [`rfd3_x86.def`](rfd3/rfd3_x86.def) | [`rfd3/README.md`](rfd3/README.md) | External (`./models`) | `rfd3_x86:slim` | RosettaCommons Foundry `slim` (`rfd3`, `rfd3na`, `rf3`, `mpnn`) |
| [`rfd4`](rfd4/) | [`rfd4_x86.def`](rfd4/rfd4_x86.def) | [`rfd4/README.md`](rfd4/README.md) | External (`./models`, ~1.7 GB) | `rfd4_x86:0.0.3` | RFD4-Proteina `0.0.3`, PyTorch `cu126`, `tmol-ops-cu12`, `cuequivariance` (CUDA 12) |
| [`boltzgen`](boltzgen/) | [`boltzgen_x86.def`](boltzgen/boltzgen_x86.def) | [`boltzgen/README.md`](boltzgen/README.md) | External (`./models`, ~6 GB) | `boltzgen_x86:0.3.2` | BoltzGen `0.3.2`, PyTorch `2.11.0+cu129`, `cuequivariance` `0.14.1` (CUDA 12.9) |
| [`bindcraft2`](bindcraft2/) | [`bindcraft2_x86.def`](bindcraft2/bindcraft2_x86.def) | [`bindcraft2/README.md`](bindcraft2/README.md) | External AF2 (`./models`, ~5.3 GB; MPNN in `.sif`) | `bindcraft2_x86:1.0.4` | BindCraft2 `1.0.4`, `jax[cuda12]`, `cuequivariance-jax` (CUDA 12) |

All prebuilt images are published under `oras://ghcr.io/epigenomicscode/proteindesign-containers/<image>:<tag>`. Multi-gigabyte checkpoints for `rfd3`, `rfd4`, `boltzgen`, and `bindcraft2` are kept external on the host (`./models`) so every `.sif` stays compact and well below GHCR's 10 GB single-blob limit.

---

## Quick Start

> **Runtime prerequisites:** **Apptainer ≥ 1.1** (recommended) or **SingularityCE ≥ 3.6** on **Linux `x86_64`** with NVIDIA GPU drivers (`--nv`). Substitute `singularity` for `apptainer` on SingularityCE clusters. The Python launchers in `rfd3/` and `rfdiffusion/` additionally use host Python 3 with `absl-py` (`spython` also for `rfdiffusion/`); `rfd4/`, `boltzgen/`, and `bindcraft2/` ship zero-dependency Bash launchers.

### 1. Pull Prebuilt `.sif` Images from GHCR & Download Weights

```bash
# RFdiffusion 1.1.0 (weights already baked into the SIF)
cd rfdiffusion
apptainer pull rfdiffusion_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/rfdiffusion_x86:1.1.0

# RFdiffusion3 / Foundry (slim image + host-side checkpoints)
cd ../rfd3
apptainer pull rfd3_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/rfd3_x86:slim
./download_models.sh              # rfd3 (~3 GB), or: ./download_models.sh base-models
python run_foundry_launcher.py --out_dir ./out --inputs ./design.json --ckpt_path rfd3

# RFD4-Proteina 0.0.3 (host-side Hugging Face bundle)
cd ../rfd4
apptainer pull rfd4_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/rfd4_x86:0.0.3
./download_models.sh
./run_rfd4.sh inputs=binder.yaml num_replicates=4 out_dir=./runs/first '~metrics'

# BoltzGen 0.3.2 (host-side Hugging Face checkpoints)
cd ../boltzgen
apptainer pull boltzgen_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/boltzgen_x86:0.3.2
./download_models.sh
./run_boltzgen.sh run design.yaml --output ./output --num_designs 100

# BindCraft2 1.0.4 (shipped ProteinMPNN + host-side AlphaFold2 weights)
cd ../bindcraft2
apptainer pull bindcraft2_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/bindcraft2_x86:1.0.4
./download_models.sh
./run_bindcraft2.sh design design.json
```

### 2. Build Locally from Definition Files (`.def`)

Every image can also be built directly from its Apptainer/Singularity definition file (or via GitHub Actions workflows under [`.github/workflows/`](.github/workflows/)):

```bash
apptainer build rfd4/rfd4_x86.sif             rfd4/rfd4_x86.def
apptainer build bindcraft2/bindcraft2_x86.sif bindcraft2/bindcraft2_x86.def
apptainer build boltzgen/boltzgen_x86.sif     boltzgen/boltzgen_x86.def
apptainer build rfd3/rfd3_x86.sif             rfd3/rfd3_x86.def
apptainer build rfdiffusion/rfdiffusion_x86.sif rfdiffusion/rfdiffusion_x86.def
```

---

## HPC Execution & Troubleshooting

- **Store images and weights on project/scratch storage:** Place `.sif` files and `./models` directories on shared project/work filesystems rather than quota-limited `$HOME` directories.
- **Redirect Apptainer pull/build caches:** Export `APPTAINER_CACHEDIR` and `APPTAINER_TMPDIR` to node-local scratch (`/tmp/$USER` or `$SLURMTMPDIR`) before pulling multi-gigabyte `.sif` images so `~/.apptainer/cache` does not exhaust home quotas.
- **Pre-stage weights on login nodes:** Run `./download_models.sh` once on an internet-connected login or data-transfer node before submitting jobs to offline GPU compute nodes.
- **Built-in host environment isolation:** Launchers invoke `--cleanenv --no-home --nv` and redirect compiler/JIT caches (`TRITON_CACHE_DIR`, `TORCHINDUCTOR_CACHE_DIR`, `NUMBA_CACHE_DIR`, `XDG_CACHE_HOME`) to `/tmp` so host `~/.local` Python installs and cluster modules cannot leak into container runs.

| Symptom | Cause | Fix |
| --- | --- | --- |
| `Disk quota exceeded` during `apptainer pull` | Apptainer caches OCI/ORAS blobs under `~/.apptainer/cache` in `$HOME` by default | Export `APPTAINER_CACHEDIR="/scratch/$USER/apptainer_cache"` and `APPTAINER_TMPDIR="/scratch/$USER/apptainer_tmp"` before pulling |
| `UNAUTHORIZED` when pulling from GHCR | Expired or differently scoped token cached in `~/.apptainer/remote.yaml` or `~/.docker/config.json` | Run `apptainer registry logout oras://ghcr.io` — all public EGC packages support anonymous pulls |
| `No such file or directory` on input structures or shared weights | Input path or physical symlink target resides on a filesystem not mounted into the container | Pass extra bind mounts (`--bind_mounts`, `RFD4_BIND`, `BINDCRAFT2_BIND`, or `APPTAINER_BINDPATH`) covering the physical target path |
| Campaign runs slowly on CPU instead of GPU | SLURM job omitted GPU allocation (`CUDA_VISIBLE_DEVICES` unset) or `--nv` was omitted | Request GPUs explicitly (`#SBATCH --gres=gpu:1` or `--gpus-per-node=1`) and launch via the provided `--nv` scripts |

---

## Repository Layout

```text
ProteinDesign-Containers/
├── rfdiffusion/              # Original RFdiffusion 1.1.0 (.def, Python launcher, README; baked-in weights)
├── rfd3/                     # Foundry slim: RFD3, RFD3NA, RF3, MPNN (.def, downloader, Python launcher, README)
├── rfd4/                     # RFD4-Proteina 0.0.3 (.def, downloader, Bash launcher, README; CUDA 12)
├── boltzgen/                 # BoltzGen 0.3.2 (.def, downloader, Bash launcher, README; CUDA 12.9)
├── bindcraft2/               # BindCraft2 1.0.4 (.def, AF2 downloader, Bash launcher, README; CUDA 12)
├── assets/                   # Repository banner and visual assets
├── keys/                     # Legacy public keys (archived Sylabs signatures)
├── .github/workflows/        # Manual GHCR ORAS build, verification & publish workflows
├── build_container.slurm     # Optional SLURM helper template for cluster container builds
├── README.md                 # Repository overview and catalog
└── LICENSE                   # MIT License (container packaging & launcher scripts)
```

---

## Attribution & Citation

If you use these containers in published research, **please cite the original upstream methods and model releases**:

### RFdiffusion (original)

Watson et al., *Nature* (2023). [Paper](https://doi.org/10.1038/s41586-023-06415-8) &middot; [GitHub](https://github.com/RosettaCommons/RFdiffusion) &middot; Baker Lab / Institute for Protein Design, University of Washington.

```bibtex
@article{watson2023rfdiffusion,
  title   = {De novo design of protein structure and function with {RFdiffusion}},
  author  = {Watson, Joseph L. and Juergens, David and Bennett, Nathaniel R. and Trippe, Brian L. and Yim, Jason and Eisenach, Helen E. and Ahern, Woody and Borst, Andrew J. and Ragotte, Robert J. and Milles, Lukas F. and Wicky, Basile I. M. and Hanikel, Nikita and Pellock, Samuel J. and Courbet, Alexis and Sheffler, William and Wang, Jue and Venkatesh, Preetham and Sappington, Isaac and Torres, Susana V{\'a}zquez and Lauko, Anna and De Bortoli, Valentin and Mathieu, Emile and Ovchinnikov, Sergey and Barzilay, Regina and Jaakkola, Tommi S. and DiMaio, Frank and Baek, Minkyung and Baker, David},
  journal = {Nature},
  volume  = {620},
  pages   = {1089--1100},
  year    = {2023},
  doi     = {10.1038/s41586-023-06415-8}
}
```

### RFdiffusion3 / Foundry (RFD3, RF3, ProteinMPNN / LigandMPNN)

Butcher et al. (RFdiffusion3); Corley et al. (AtomWorks / RF3); Dauparas et al. (ProteinMPNN / LigandMPNN). [Foundry GitHub](https://github.com/RosettaCommons/foundry) &middot; [RFD3 Preprint](https://doi.org/10.1101/2025.09.18.676967) &middot; Institute for Protein Design / RosettaCommons.

```bibtex
@article{butcher2025_rfdiffusion3,
  author  = {Butcher, Jasper and Krishna, Rohith and Mitra, Raktim and Brent, Rafael Isaac and Li, Yanjing and Corley, Nathaniel and Kim, Paul T and Funk, Jonathan and Mathis, Simon Valentin and Salike, Saman and Muraishi, Aiko and Eisenach, Helen and Thompson, Tuscan Rock and Chen, Jie and Politanska, Yuliya and Sehgal, Enisha and Coventry, Brian and Zhang, Odin and Qiang, Bo and Didi, Kieran and Kazman, Maxwell and DiMaio, Frank and Baker, David},
  title   = {De novo Design of All-atom Biomolecular Interactions with {RFdiffusion3}},
  year    = {2025},
  doi     = {10.1101/2025.09.18.676967},
  journal = {bioRxiv}
}

@article{corley2025accelerating,
  title   = {Accelerating biomolecular modeling with atomworks and rf3},
  author  = {Corley, Nathaniel and Mathis, Simon and Krishna, Rohith and Bauer, Magnus S and Thompson, Tuscan R and Ahern, Woody and Kazman, Maxwell W and Brent, Rafael I and Didi, Kieran and Kubaney, Andrew and others},
  journal = {bioRxiv},
  year    = {2025}
}

@article{dauparas2022robust,
  title   = {Robust deep learning--based protein sequence design using {ProteinMPNN}},
  author  = {Dauparas, Justas and Anishchenko, Ivan and Bennett, Nathaniel and Bai, Hua and Ragotte, Robert J and Milles, Lukas F and Wicky, Basile IM and Courbet, Alexis and de Haas, Rob J and Bethel, Neville and others},
  journal = {Science},
  volume  = {378},
  number  = {6615},
  pages   = {49--56},
  year    = {2022}
}
```

### RFD4-Proteina

Corley et al. [GitHub](https://github.com/RosettaCommons/RFD4-Proteina) &middot; [Preprint](https://doi.org/10.64898/2026.11.12.766037) &middot; Institute for Protein Design / NVIDIA GenAIR.

```bibtex
@article{corley2026rfd4proteina,
  title   = {Biomolecular design through latent reasoning with {RFD4-Proteina}},
  author  = {Corley, Nathaniel and Didi, Kieran and Kazman, Maxwell W. and Brent, Rafael I. and others},
  year    = {2026},
  journal = {bioRxiv},
  doi     = {10.64898/2026.11.12.766037}
}
```

### BoltzGen

Stark et al. [GitHub](https://github.com/HannesStark/boltzgen) &middot; [Paper](https://hannes-stark.com/assets/boltzgen.pdf)

```bibtex
@article{stark2025boltzgen,
  author  = {Stark, Hannes and Faltings, Felix and Choi, MinGyu and others},
  title   = {{BoltzGen}: Toward Universal Binder Design},
  year    = {2025},
  journal = {bioRxiv}
}
```

### BindCraft2

Tredese et al. (BindCraft2); Pacesa et al. (BindCraft). [GitHub](https://github.com/PacesaLab/BindCraft2) &middot; [Zenodo](https://doi.org/10.5281/zenodo.24438235) &middot; [BindCraft *Nature* Paper](https://doi.org/10.1038/s41586-025-09429-6) &middot; Pacesa Lab, University of Zurich.

```bibtex
@software{tredese2026bindcraft2,
  author    = {Tredese, L. and M{\"a}eots, M.-E. and Chernova, E. and Derni{\v{c}}, J. and Sch{\"a}rrer, T. and Pacesa, M.},
  title     = {{BindCraft2}},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24438235}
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

---

## Acknowledgements & License

Container packaging and launchers in this repository are maintained for HPC / Singularity workflows. Funding and computational support for the packaging effort include Cornell University BRC Epigenomics Core Facility (`RRID:SCR_021287`), Penn State Institute for Computational and Data Sciences (`RRID:SCR_025154`), Penn State AIMI (`RRID:SCR_022867`), a gift to AIMI research from Dell Technologies, and NSF ACCESS (`BIO230041`) to William KM Lai and Gretta Kellogg.

Packaging definitions and convenience scripts in this repository are distributed under the [MIT License](LICENSE). Upstream software and model checkpoints remain governed by the licenses of their respective projects (e.g. `BSD-3-Clause` for Foundry and RFD4-Proteina, `MIT` for BoltzGen and RFdiffusion, and the `BindCraft2 Source-Available Hosting-Restricted License` for BindCraft2; see each directory's `README.md` and upstream repository).
