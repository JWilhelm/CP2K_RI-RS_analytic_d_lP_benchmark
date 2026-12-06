#!/usr/bin/env python3
"""Table of all test cases, current CP2K master (cases/<case>/master) vs the PR (cases/<case>/pr).
Energies in meV per cell, gaps in meV, d_lP time = time of compute_d_lP_R_analytic in the CP2K timing report
("<2%": below 2 % of the total time, not listed in the timing report), peak memory per rank from
peak_memory_per_rank_GB.txt. Usage: python3 scripts/collect.py > table_all_test_cases.md"""
import glob, os, re
HA = 27211.386245988  # meV per Hartree
def parse(path):
    v = {}
    for line in open(path, errors="replace"):
        if "Exact exchange energy E^EXX:" in line:
            v["exx"] = float(line.split()[-1]) * HA
        elif "RPA correlation energy E_c^RPA:" in line:
            v["ec"] = float(line.split()[-1]) * HA
        elif re.match(r" G0W0 indirect band gap \(eV\):", line):
            v["gi"] = float(line.split()[-1]) * 1000
        elif re.match(r" G0W0 direct band gap \(eV\):", line):
            v["gd"] = float(line.split()[-1]) * 1000
        elif line.split()[:1] == ["compute_d_lP_R_analytic"]:
            v["t"] = float(line.split()[-1])
    return v
memory = {l.split()[0]: l.split()[1:] for l in open("peak_memory_per_rank_GB.txt") if not l.startswith("#")}
print("| Case | d_lP time current CP2K master [s] | d_lP time PR [s] | Peak memory per rank current CP2K master [GB]"
      " | PR [GB] | ΔE^EXX PR − current CP2K master [meV] | ΔE_c [meV] | Δ indirect gap [meV] | Δ direct gap [meV] |")
print("|---|---|---|---|---|---|---|---|---|")
for d in sorted(glob.glob("cases/*/")):
    c = os.path.basename(d.rstrip("/"))
    m, p = parse(d + "master/output.out"), parse(d + "pr/output.out")
    t = lambda v: "%.1f" % v["t"] if "t" in v else "<2%"
    diff = lambda k, f: f % (p[k] - m[k]) if k in m and k in p else "-"
    print("| %s |" % c + " | ".join([t(m), t(p)] + memory[c] + [diff("exx", "%.3f"), diff("ec", "%.3f"),
                                                             diff("gi", "%.0f"), diff("gd", "%.0f")]) + " |")
