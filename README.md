# Protein Design Containers

Singularity/Apptainer packaging for open-source protein design tools, with prebuilt `.sif` images published via **ORAS** on **GitHub Container Registry (GHCR)**. Each tool lives in its own directory with a definition file, launcher, and README.

This repository provides **container definitions and convenience launchers only**. The scientific methods, model weights, and primary documentation belong to the original authors (see [Attribution](#attribution--citation)).

## Tools

| Tool | Directory | Docs | Weights in SIF? | Prebuilt image (GHCR ORAS) |
|------|-----------|------|-----------------|----------------------------|
| **RFdiffusion** (`1.1.0`) | [`rfdiffusion/`](rfdiffusion/) | [`rfdiffusion/README.md`](rfdiffusion/README.md) | Yes (baked in) | `oras://ghcr.io/epigenomicscode/proteindesign-containers/rfdiffusion_x86:1.1.0` |
| **RFdiffusion3 / Foundry** (`slim`) | [`rfd3/`](rfd3/) | [`rfd3/README.md`](rfd3/README.md) | No (host `./models`) | `oras://ghcr.io/epigenomicscode/proteindesign-containers/rfd3_x86:slim` |
| **RFD4-Proteina** (`0.0.3`) | [`rfd4/`](rfd4/) | [`rfd4/README.md`](rfd4/README.md) | No (host `./models`) | `oras://ghcr.io/epigenomicscode/proteindesign-containers/rfd4_x86:0.0.3` |
| **BoltzGen** (`0.3.2`) | [`boltzgen/`](boltzgen/) | [`boltzgen/README.md`](boltzgen/README.md) | No (host `./models`) | `oras://ghcr.io/epigenomicscode/proteindesign-containers/boltzgen_x86:0.3.2` |
| **BindCraft2** (`1.0.4`) | [`bindcraft2/`](bindcraft2/) | [`bindcraft2/README.md`](bindcraft2/README.md) | No (AF2 in `./models`; MPNN shipped) | `oras://ghcr.io/epigenomicscode/proteindesign-containers/bindcraft2_x86:1.0.4` |

## Repository layout

```
ProteinDesign-Containers/
├── .github/workflows/        # GitHub Actions GHCR ORAS build/push workflows
├── README.md                 # This overview
├── keys/                     # Legacy public keys (archived Sylabs signatures)
├── build_container.slurm     # Optional SLURM helper (RFdiffusion build)
├── rfdiffusion/              # Original RFdiffusion 1.1.0 (baked-in weights, GHCR ORAS)
├── rfd3/                     # Foundry slim image: RFD3, RF3, MPNN, … (external weights, GHCR ORAS)
├── rfd4/                     # RFD4-Proteina 0.0.3 (CUDA 12, external weights, GHCR ORAS)
├── boltzgen/                 # BoltzGen 0.3.2 (external weights, GHCR ORAS)
└── bindcraft2/               # BindCraft2 1.0.4 (CUDA 12, external AF2 weights, GHCR ORAS)
```

## Quick start

Pick a tool and follow its README (substitute `singularity` for `apptainer` on SingularityCE systems):

```bash
# RFdiffusion3 / Foundry (slim, external weights)
cd rfd3
apptainer pull rfd3_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/rfd3_x86:slim
./download_models.sh
python run_foundry_launcher.py --out_dir ./out --inputs ./design.json --ckpt_path rfd3

# Original RFdiffusion 1.1.0 (weights baked into the SIF)
cd ../rfdiffusion
apptainer pull rfdiffusion_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/rfdiffusion_x86:1.1.0
# see rfdiffusion/README.md

# BoltzGen 0.3.2 (external weights)
cd ../boltzgen
apptainer pull boltzgen_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/boltzgen_x86:0.3.2
./download_models.sh
# see boltzgen/README.md

# RFD4-Proteina 0.0.3 (external weights)
cd ../rfd4
apptainer pull rfd4_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/rfd4_x86:0.0.3
./download_models.sh
# see rfd4/README.md

# BindCraft2 1.0.4 (external AlphaFold2 weights)
cd ../bindcraft2
apptainer pull bindcraft2_x86.sif oras://ghcr.io/epigenomicscode/proteindesign-containers/bindcraft2_x86:1.0.4
./download_models.sh
# see bindcraft2/README.md
```

**Prerequisites:** Apptainer or Singularity; NVIDIA drivers for GPU runs; Python 3 with `absl-py` for the Python launchers (`spython` also for the RFdiffusion launcher).

## Attribution & citation

If you use these containers in research, **cite the upstream tools**, not only this packaging repo.

### RFdiffusion (original)

Watson et al., *Nature* (2023). [Paper](https://doi.org/10.1038/s41586-023-06415-8) · [GitHub](https://github.com/RosettaCommons/RFdiffusion) · Baker Lab / Institute for Protein Design, University of Washington.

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

### RFdiffusion3 / Foundry (RFD3, RF3, MPNN)

Butcher et al. (RFdiffusion3); Corley et al. (AtomWorks / RF3); Dauparas et al. (ProteinMPNN / LigandMPNN). [Foundry](https://github.com/RosettaCommons/foundry) · [RFD3 preprint](https://doi.org/10.1101/2025.09.18.676967) · Institute for Protein Design / RosettaCommons.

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

### BoltzGen

Stark et al. [GitHub](https://github.com/HannesStark/boltzgen) · [Paper](https://hannes-stark.com/assets/boltzgen.pdf)

```bibtex
@article{stark2025boltzgen,
  author  = {Stark, Hannes and Faltings, Felix and Choi, MinGyu and others},
  title   = {{BoltzGen}: Toward Universal Binder Design},
  year    = {2025},
  journal = {bioRxiv}
}
```

### RFD4-Proteina

Corley et al. [GitHub](https://github.com/RosettaCommons/RFD4-Proteina) · [Preprint](https://doi.org/10.64898/2026.11.12.766037) · Institute for Protein Design / NVIDIA GenAIR.

```bibtex
@article{corley2026rfd4proteina,
  title   = {Biomolecular design through latent reasoning with {RFD4-Proteina}},
  author  = {Corley, Nathaniel and Didi, Kieran and Kazman, Maxwell W. and Brent, Rafael I. and others},
  year    = {2026},
  journal = {bioRxiv},
  doi     = {10.64898/2026.11.12.766037}
}
```

### BindCraft2

Tredese et al. (BindCraft2); Pacesa et al. (BindCraft). [GitHub](https://github.com/PacesaLab/BindCraft2) · [Zenodo](https://doi.org/10.5281/zenodo.24438235) · Pacesa Lab, University of Zurich.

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
  year    = {2025}
}
```

## Acknowledgements (packaging)

Container packaging and launchers in this repository are maintained for HPC / Singularity workflows. Funding and computational support for the packaging effort include Cornell University BRC Epigenomics Core Facility (RRID:SCR_021287), Penn State Institute for Computational and Data Sciences (RRID:SCR_025154), Penn State AIMI (RRID:SCR_022867), a gift to AIMI research from Dell Technologies, and NSF ACCESS (BIO230041) to William KM Lai and Gretta Kellogg.

Upstream software remains under the licenses of the original projects (e.g. BSD-3-Clause for Foundry and RFD4-Proteina, MIT for BoltzGen, and the BindCraft2 Source-Available Hosting-Restricted License for BindCraft2; see each directory's README and upstream repository).
