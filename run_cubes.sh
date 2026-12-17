#!/bin/sh
# Solve the deg(0) cubes for n=9 on two cores; one log per cube.
cd /home/claude/rtd-vc2-search
D=cnf/cubes_n9_d2_k4
mkdir -p logs/cubes_n9
ls $D/cube_*.cnf | sort -t_ -k3 -n -r | xargs -P 2 -I{} sh -c 'b=$(basename {} .cnf); s=$(date +%s); /home/claude/tools/kissat -q --time=11000 {} > logs/cubes_n9/$b.out 2>&1; echo "$b exit=$? secs=$(( $(date +%s) - s ))" >> logs/cubes_n9/summary.txt'
