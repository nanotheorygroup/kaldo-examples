#!/bin/bash
#SBATCH -A m5411
#SBATCH -C gpu
#SBATCH -q premium
#SBATCH -t 6:00:00
#SBATCH -N 1
#SBATCH --ntasks-per-node=1
#SBATCH --gpus-per-node=1
#SBATCH -J k-CNT
# --------------------------------------------------------------#

# Activate enviroment
export UV_CACHE_DIR=$PSCRATCH/.cache/uv
source ../../../kaldo-rerun/bin/activate

# Lanuch run script
python 1_CNT_Tersoff_thermal_conductivity_quantum.py
