# BoltzGen Singularity Container

[BoltzGen](https://github.com/HannesStark/boltzgen) is a generative model for protein binder design. This directory packages a Singularity/Apptainer image and launch scripts only — the method and weights are from the upstream authors (Stark et al.).

## Quick Start

### Option 1: Pull from Sylabs Cloud (Recommended)

```bash
singularity pull library://boltzgen/default/boltzgen_x86:latest
```

### Option 2: Build from Definition File

```bash
singularity build boltzgen_x86.sif boltzgen_x86.def
```

## Setup

### 1. Download Model Weights

Model weights (~6GB) need to be downloaded before running:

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
