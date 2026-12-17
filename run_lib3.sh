#!/bin/sh
# Larger-n group-invariant TD_min>=4 searches (big groups first), one core.
cd /home/claude/rtd-vc2-search
for g in agl2_4 s6_pairs psl2_13 psl2_17 agl1_17_full agl1_17_half \
         cyclic17_x2 cyclic16_x3 cyclic15_x2 pg23_39 agl1_13_order52 agl1_13_order39 xor16 torus4x4; do
  ls results/*_k4_$g.json >/dev/null 2>&1 && continue
  python3 src/search.py --lib $g --k 4 --timeout 900 > logs/lib_$g.log 2>&1
done
for n in 15 16; do
  python3 src/search.py --n $n --k 4 --group cyclic --timeout 1800 > logs/n${n}_cyclic.log 2>&1
done
