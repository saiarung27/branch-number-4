#!/bin/sh
# Remaining and larger group-invariant searches (low priority while cubes run).
cd /home/claude/rtd-vc2-search
for g in psl2_11 tricyclic4 cyc11fix1 cyc10fix2 cyc9fix3 \
         pg23_39 agl1_13_order39 agl1_13_order52 psl2_13 cyc12fix1 cyc11fix2 cyc10fix3 \
         cyclic15_x2 s6_pairs c6_pairs tricyclic5 bicyclic7 cyc12fix2 cyc11fix3 cyc12fix3 \
         cyclic16_x3 agl2_4 xor16 torus4x4 agl1_17_full agl1_17_half cyclic17_x2 psl2_17 \
         agl1_19_full agl1_19_half; do
  [ -f results/*_k4_$g.json ] && continue
  nice -n 19 python3 src/search.py --lib $g --k 4 --timeout 900 > logs/lib_$g.log 2>&1
done
