# BoltzGen Singularity Container

[BoltzGen](https://github.com/HannesStark/boltzgen) is a generative model for protein binder design. This container provides a ready-to-use Singularity/Apptainer image with all dependencies pre-installed.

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

Model weights (~6GB) need to be downloaded before running. Create a `models` directory and run the download script:

```bash
mkdir -p models
chmod +x download_models.sh
./download_models.sh
```

### 2. Directory Structure

After setup, your directory should look like:

```
boltzgen/
├── boltzgen_x86.sif      # Container image
├── models/               # Model weights (downloaded)
├── run_boltzgen.sh       # Run script
├── download_models.sh    # Download script
└── boltzgen_x86.def      # Definition file (for building)
```

## Running BoltzGen

### Basic Usage

```bash
cd /path/to/your/yaml/files
/path/to/run_boltzgen.sh run your_design.yaml --output output_dir
```

### Example with BoltzGen Examples

```bash
# Clone the BoltzGen repo for example YAML files
git clone https://github.com/HannesStark/boltzgen.git

# Run an example
cd boltzgen/examples/binding_disordered_peptides
/path/to/run_boltzgen.sh run tpp4.yaml --output output_tpp4 --num_designs 100
```

### Common Options

```bash
# Specify number of designs
/path/to/run_boltzgen.sh run design.yaml --output output --num_designs 1000

# Use specific protocol
/path/to/run_boltzgen.sh run design.yaml --output output --protocol protein-anything

# Reuse existing results (resume interrupted run)
/path/to/run_boltzgen.sh run design.yaml --output output --reuse

# Run specific pipeline steps only
/path/to/run_boltzgen.sh run design.yaml --output output --steps filtering
```


## Running on HPC Systems

### SLURM Example

```bash
#!/bin/bash
#SBATCH --job-name=boltzgen
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --time=24:00:00
#SBATCH --mem=64G

module load singularity  # if needed

cd /path/to/your/project
/path/to/run_boltzgen.sh run design.yaml --output output --num_designs 10000
```

## Troubleshooting

### GPU not detected

Make sure you're running on a GPU node and that `--nv` flag is being used (it's included in the run script).

### Cache directory errors

The run script redirects all cache directories to `/tmp`. If you still encounter issues, you can set additional environment variables:

```bash
export SINGULARITYENV_HOME=/tmp
export SINGULARITYENV_XDG_CACHE_HOME=/tmp/.cache
```

## References

- [BoltzGen Paper](https://hannes-stark.com/assets/boltzgen.pdf)
- [BoltzGen GitHub](https://github.com/HannesStark/boltzgen)
- [BoltzGen Documentation](https://github.com/HannesStark/boltzgen#readme)

## Citation

```bibtex
@article{stark2025boltzgen,
    author = {Stark, Hannes and Faltings, Felix and Choi, MinGyu and others},
    title = {BoltzGen: Toward Universal Binder Design},
    year = {2025},
    journal = {bioRxiv}
}
```
