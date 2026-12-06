# Benchmark: analytic evaluation of the RI-RS fit coefficients d_lP with k-points

This repository holds all inputs, outputs and scripts of the benchmark for the CP2K pull request that changes the parallel layout of the analytic evaluation of the RI-RS fit coefficients

d_lP(T) = Σ_μν (μ0 νS'|P T') φ_μ(r_l) φ_ν(r_l)

(AO functions μ, ν, RI functions P, grid points r_l; source file `src/ri_rs_kp_compute_d_lP_analytic.F`). The coefficients are used by periodic RI-RS G0W0 band structures (`BANDSTRUCTURE%GW`) and RI-RS RPA energies (`RI_RS_RPA`) with k-points.

## What was compared

- the current CP2K master, commit ac741e6bd2 (folder `master` of every test case)
- the pull request, branch `ri-rs-analytic-d_lP-auto-ri-columns`, commit 51bf7aad18 (folder `pr` of every test case)

Both run the same input with `D_LP_COMPUTATION ANALYTIC`.

## Result

In 31 of 31 test cases the d_lP time with the pull request is shorter than or equal to the time of the current CP2K master, and the results agree: the G0W0 band gaps within 1 meV (18 of the 19 to the printed 0.001 eV; MgO aug-TZVP-MOLOPT-GTH-tier-2: 7.401 and 7.402 eV), E^EXX and E_c within 0.014 meV per cell. The peak memory per MPI rank changes by at most 9 % (largest change: MgO cc-pVQZ-GTH-HF, 3.40 → 3.70 GB).

## Test cases

The 31 test cases were fixed before the runs:

- 19 G0W0 band gaps (PBE starting point, GTH-PBE pseudopotentials): the 3D crystals Si, C, SiC, c-BN, AlN, MgO, LiF, NaCl, Ar, GaAs, ZnS, wurtzite CdS and TiO₂ anatase with a 12x12x12 k mesh, and the monolayers MoS₂ and WSe₂ with a 16x16x1 k mesh. All 15 materials with the basis set aug-SZV-MOLOPT-GTH-tier-2 (folder suffix `aug-SZ2`); Si, MgO, LiF and the MoS₂ monolayer also with aug-TZVP-MOLOPT-GTH-tier-2 (folder suffix `aug-TZ2`).
- 12 RPA energies (exact exchange energy E^EXX and RPA correlation energy E_c; GTH-HF pseudopotentials): Si, SiC, C, c-BN, AlP and MgO with the basis sets cc-pVTZ-GTH-HF and cc-pVQZ-GTH-HF and a 6x6x6 k mesh.

## Hardware and run setup

Every run uses one Noctua 2 largemem node (PC2 Paderborn; 2 x 64 cores AMD Milan) with 16 MPI ranks x 8 OpenMP threads. The current CP2K master and the pull request ran on the same node type with the same toolchain (foss/2025b).

## Folder layout

```
cases/<case>/input.inp            CP2K input (the same for both codes)
cases/<case>/master/output.out    output of the current CP2K master (ac741e6bd2)
cases/<case>/pr/output.out        output of the pull request (51bf7aad18)
scripts/run_farm.sbatch           Slurm script: one node per run, several runs side by side in one job
scripts/collect.py                writes table_all_test_cases.md from the outputs: python3 scripts/collect.py > table_all_test_cases.md
peak_memory_per_rank_GB.txt       peak memory per MPI rank of every run (Slurm accounting)
table_all_test_cases.md           table of all test cases
```

## How the table is made

`scripts/collect.py` reads from every `output.out`

- the exact exchange energy E^EXX and the RPA correlation energy E_c (printed in Hartree, differences converted to meV per cell),
- the indirect and direct G0W0 band gap (printed in eV with three decimals, differences in meV),
- the d_lP time: the wall time of the routine `compute_d_lP_R_analytic` in the CP2K timing report at the end of the output. The entry "<2%" means that the routine took less than 2 % of the total wall time; the timing report lists only routines above that limit.

The peak memory per MPI rank is the largest MaxRSS of one rank of the run, read with `sacct` from the Slurm accounting and stored in `peak_memory_per_rank_GB.txt`. `run_farm.sbatch` contains the cluster paths of the original run folder; they have to be adapted to run it elsewhere.

## Table of all test cases

Differences are pull request minus current CP2K master. "-" means that the quantity is not computed in this test case. The same table is in `table_all_test_cases.md`.

| Test case | d_lP time current CP2K master (s) | d_lP time PR (s) | Peak memory per rank current CP2K master (GB) | Peak memory per rank PR (GB) | ΔE^EXX (meV) | ΔE_c (meV) | Δ indirect G0W0 gap (meV) | Δ direct G0W0 gap (meV) |
|---|---|---|---|---|---|---|---|---|
| `gw_2D_MoS2_aug-SZ2` | 4.8 | 4.2 | 3.28 | 3.27 | - | - | 0 | 0 |
| `gw_2D_MoS2_aug-TZ2` | 204.9 | 169.0 | 8.09 | 8.10 | - | - | 0 | 0 |
| `gw_2D_WSe2_aug-SZ2` | 1.2 | 1.0 | 3.21 | 3.20 | - | - | 0 | 0 |
| `gw_AlN_aug-SZ2` | 19.0 | 15.0 | 12.77 | 12.81 | - | - | 0 | 0 |
| `gw_Ar_aug-SZ2` | <2% | <2% | 1.37 | 1.37 | - | - | 0 | 0 |
| `gw_BN_cubic_aug-SZ2` | 32.2 | 30.6 | 4.08 | 4.08 | - | - | 0 | 0 |
| `gw_C_aug-SZ2` | 31.3 | 25.7 | 4.06 | 4.05 | - | - | 0 | 0 |
| `gw_CdS_wurtzite_GTH_q20_q6_aug-SZ2` | 16.4 | 11.3 | 39.79 | 39.76 | - | - | 0 | 0 |
| `gw_GaAs_GTH_q21_q5_aug-SZ2` | 7.4 | 5.5 | 12.44 | 12.46 | - | - | 0 | 0 |
| `gw_LiF_aug-SZ2` | 33.4 | 33.3 | 2.76 | 2.81 | - | - | 0 | 0 |
| `gw_LiF_aug-TZ2` | 2454.9 | 1802.8 | 12.39 | 12.54 | - | - | 0 | 0 |
| `gw_MgO_aug-SZ2` | 15.4 | 11.6 | 4.25 | 4.30 | - | - | 0 | 0 |
| `gw_MgO_aug-TZ2` | 1543.6 | 1058.7 | 12.71 | 12.74 | - | - | 1 | 1 |
| `gw_NaCl_aug-SZ2` | <2% | <2% | 4.24 | 4.25 | - | - | 0 | 0 |
| `gw_SiC_aug-SZ2` | 8.5 | 7.6 | 3.98 | 3.99 | - | - | 0 | 0 |
| `gw_Si_aug-SZ2` | 2.7 | <2% | 3.94 | 3.93 | - | - | 0 | 0 |
| `gw_Si_aug-TZ2` | 1496.2 | 1062.9 | 17.40 | 17.44 | - | - | 0 | 0 |
| `gw_TiO2_anatase_aug-SZ2` | 102.8 | <2% | 36.99 | 36.90 | - | - | 0 | 0 |
| `gw_ZnS_GTH_q20_q6_aug-SZ2` | 8.2 | 5.9 | 11.29 | 11.24 | - | - | 0 | 0 |
| `rpa_AlP_cc-pVQZ-GTH-HF_k6x6x6` | 75.6 | 37.1 | 2.83 | 2.94 | 0.003 | 0.001 | - | - |
| `rpa_AlP_cc-pVTZ-GTH-HF_k6x6x6` | 11.2 | 6.2 | 2.17 | 2.13 | -0.002 | 0.001 | - | - |
| `rpa_BN_cc-pVQZ-GTH-HF_k6x6x6` | 247.3 | 118.2 | 3.23 | 3.19 | 0.004 | 0.014 | - | - |
| `rpa_BN_cc-pVTZ-GTH-HF_k6x6x6` | 38.9 | 24.0 | 2.35 | 2.29 | 0.005 | 0.000 | - | - |
| `rpa_C_cc-pVQZ-GTH-HF_k6x6x6` | 305.3 | 147.9 | 3.37 | 3.46 | 0.002 | 0.001 | - | - |
| `rpa_C_cc-pVTZ-GTH-HF_k6x6x6` | 43.5 | 26.8 | 2.31 | 2.30 | 0.004 | -0.000 | - | - |
| `rpa_MgO_cc-pVQZ-GTH-HF_k6x6x6` | 247.7 | 92.4 | 3.40 | 3.70 | -0.001 | 0.000 | - | - |
| `rpa_MgO_cc-pVTZ-GTH-HF_k6x6x6` | 26.9 | 12.2 | 2.41 | 2.38 | 0.005 | 0.002 | - | - |
| `rpa_SiC_cc-pVQZ-GTH-HF_k6x6x6` | 232.0 | 125.3 | 3.86 | 4.08 | 0.004 | -0.000 | - | - |
| `rpa_SiC_cc-pVTZ-GTH-HF_k6x6x6` | 39.2 | 25.0 | 2.47 | 2.44 | 0.003 | -0.001 | - | - |
| `rpa_Si_cc-pVQZ-GTH-HF_k6x6x6` | 151.7 | 73.5 | 3.48 | 3.43 | 0.003 | 0.001 | - | - |
| `rpa_Si_cc-pVTZ-GTH-HF_k6x6x6` | 22.1 | 12.4 | 2.34 | 2.31 | -0.002 | 0.001 | - | - |

`d_lP_speedup_31_cases.png` shows the d_lP time of the current CP2K master divided by the d_lP time of the pull request for all 31 test cases (one Noctua 2 node, 16 MPI ranks x 8 threads); it is made by `scripts/plot_d_lP_speedup.py` from `times_31.txt`.
