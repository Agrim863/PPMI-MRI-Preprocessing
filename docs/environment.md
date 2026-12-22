# Environment setup

The completed pipeline ran under Ubuntu Server 24.04.5 with Miniforge, Python 3.11.18, Clinica 0.12.0, ANTs 2.6.5 and dcm2bids 3.3.1. The Python packages are listed in `environment.yml`.

## 1. System packages

```bash
sudo apt update
sudo apt install -y build-essential git curl wget unzip
```

Install Miniforge for Linux x86_64 from its official distribution, then initialize Conda and open a new shell.

## 2. Python environment

```bash
conda env create -f environment.yml
conda activate clinica
conda install -c conda-forge ants -y
```

## 3. dcm2niix

Install dcm2niix from conda-forge in the same environment:

```bash
conda install -c conda-forge dcm2niix -y
```

## 4. FSL BET

FSL was kept in a separate Conda environment in the completed run. One possible setup is:

```bash
conda create -n fsl-bet -c conda-forge python=3.11 fsl-bet -y
```

Check the package availability for your platform before relying on this command; alternatively use the official FSL installer. The project expects the `bet` executable on `PATH`. The original run used this wrapper at `~/bin/bet`:

```bash
#!/usr/bin/env bash
FSLDIR="$HOME/miniforge3/envs/fsl-bet"
export FSLDIR
export FSLOUTPUTTYPE=NIFTI_GZ
export PATH="$FSLDIR/bin:$PATH"
exec "$FSLDIR/bin/bet" "$@"
```

Then:

```bash
chmod +x ~/bin/bet
export PATH="$HOME/bin:$PATH"
```

## 5. Verify tools

```bash
python --version
clinica --version
dcm2bids --version
dcm2niix --version
antsRegistration --version
bet -h
```

Recorded versions: Python 3.11.18, Clinica 0.12.0, ANTs 2.6.5, dcm2bids 3.3.1. Exact package builds may differ when recreating the environment later; capture `conda list --explicit` and `pip freeze` in the actual environment for strict reproducibility.
