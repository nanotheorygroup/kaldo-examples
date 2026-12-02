#!/bin/bash
#SBATCH -A m5411
#SBATCH -C gpu&hbm80g
#SBATCH -q regular
#SBATCH -t 48:00:00
#SBATCH -N 1
#SBATCH --ntasks-per-node=1
#SBATCH --gpus-per-node=1
#SBATCH -J kAlN
# --------------------------------------------------------------#

# Activate enviroment
export UV_CACHE_DIR=$PSCRATCH/.cache/uv
source $PSCRATCH/envs/grace-env/bin/activate

# Lanuch run script
#python phonon.py
python thermal_conductivity.py 
