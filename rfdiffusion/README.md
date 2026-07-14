# RFdiffusion Singularity Container

Singularity/Apptainer packaging for **[RFdiffusion](https://github.com/RosettaCommons/RFdiffusion)** (original RoseTTAFold diffusion), developed by the Baker Lab and collaborators at the Institute for Protein Design, University of Washington.

This directory contains only the container definition and a convenience launcher. For design protocols, inputs, and scientific documentation, use the [official RFdiffusion repository](https://github.com/RosettaCommons/RFdiffusion).

## Quick Start

### Option 1: Pull from Sylabs Cloud (Recommended)

```bash
singularity pull --arch amd64 library://rfdiffusion/repo/rfdiffusion:amd64
```

Verify (optional):

```bash
singularity key import ../keys/mypublic.pem
```

### Option 2: Build from Definition File

From the repository root (after setting `#SBATCH` placeholders in `build_container.slurm`):

```bash
sbatch build_container.slurm /path/to/build/directory
```

Or locally:

```bash
singularity build rfdiffusion_x86.sif rfdiffusion_x86.def
```

Model weights are downloaded during the image build via the upstream `scripts/download_models.sh`.

## Running

Requires `pip install spython absl-py`.

```bash
export RFDIFFUSION_SIF=/path/to/rfdiffusion_x86.sif

python run_rfdiffusion_launcher.py \
  --input_pdb /path/to/input.pdb \
  --output_prefix /path/to/out/design \
  --num_designs 5 \
  "contigmap.contigs=[100-100]"
```

Or with `singularity exec --nv` and manual bind mounts (see `%runscript` in `rfdiffusion_x86.def`).

## Directory structure

```
rfdiffusion/
├── rfdiffusion_x86.def
└── run_rfdiffusion_launcher.py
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
