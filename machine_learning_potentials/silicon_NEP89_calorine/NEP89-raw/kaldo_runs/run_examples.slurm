#!/bin/bash
#SBATCH -A m5411
#SBATCH -C gpu
#SBATCH -q regular
#SBATCH -t 48:00:00
#SBATCH -N 1
#SBATCH --ntasks-per-node=1
#SBATCH --gpus-per-node=1
#SBATCH -J NEP-Si
# --------------------------------------------------------------#

# Activate enviroment
export UV_CACHE_DIR=$PSCRATCH/.cache/uv
source ../../kaldo-rerun/bin/activate

# Lanuch run script
python thermal_conductivity.py
