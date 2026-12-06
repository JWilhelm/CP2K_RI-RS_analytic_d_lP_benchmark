#!/bin/bash
# Runs the cases of list file $1 on one node each, as many at a time as the job has nodes (Noctua 2, PC2 Paderborn).
# List lines: <case directory> <binary tag>; binary $B/runtime_<tag>, each run goes to <case>/<tag>/
# The srun step is named <case>_<tag> so that sacct gives its peak memory (MaxRSS per rank).
#SBATCH --ntasks-per-node=16
#SBATCH --cpus-per-task=8
#SBATCH --exclusive
#SBATCH --mem=0
set -uo pipefail
module --force purge >/dev/null 2>&1; module load DefaultModules toolchain/foss/2025b >/dev/null 2>&1
R=/scratch/hpc-prf-metdyn/eprop2d1_Jan/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp
B=$R/0000_build_s7
export CP2K_DATA_DIR=$B/tree_src/data OMP_NUM_THREADS=8 OMP_PLACES=cores OMP_PROC_BIND=close OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=256M
run_one() {
  d=$1/$2; mkdir -p $d; cp $1/input.inp $d/; cp $1/BASIS_* $1/POTENTIAL* $d/ 2>/dev/null; cd $d; t0=$(date +%s)
  LD_LIBRARY_PATH=$B/runtime_$2:$LD_LIBRARY_PATH srun --exact -N1 --ntasks=16 --cpus-per-task=8 --cpu-bind=cores \
    --job-name=$(basename $1)_$2 $B/runtime_$2/cp2k.psmp -i input.inp -o output.out > cp2k.stdout 2> cp2k.stderr < /dev/null
  rc=$?
  echo "$1 $2 rc=$rc wall=$(( $(date +%s)-t0 )) s nodes=1 job=$SLURM_JOB_ID node=$(hostname)" | tee -a $d/wall.txt
  rm -f $d/running; [ $rc -eq 0 ] && grep -q "PROGRAM ENDED" output.out && touch $d/done
}
while read -r c tag; do
  [ -z "$c" ] && continue
  [ -f $c/$tag/done ] || [ -f $c/$tag/running ] && continue
  mkdir -p $c/$tag; touch $c/$tag/running
  while [ $(jobs -rp | wc -l) -ge $SLURM_JOB_NUM_NODES ]; do sleep 5; done
  echo "$(date '+%F %T') start $c $tag"
  run_one $PWD/$c $tag &
  sleep 2
done < $1
wait
echo JOB_FINISHED
