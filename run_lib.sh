#!/bin/sh
# Group-invariant VC-2 / TD>=4 searches over the library in src/groups.py.
cd /home/claude/rtd-vc2-search
while pgrep -f run_cyclic.sh > /dev/null; do sleep 20; done
for g in cyc5fix3 cyc6fix2 cyc7fix1 xor8 bicyclic4 \
         torus3x3 cyc8fix1 cyc7fix2 cyc6fix3 \
         s5_pairs d5_pairs c5_pairs bicyclic5 cyc9fix1 cyc8fix2 cyc7fix3 \
         agl1_11_full agl1_11_order55 cyc10fix1 cyc9fix2 cyc8fix3 \
         torus3x4 bicyclic6 tricyclic4 cyc11fix1 cyc10fix2 cyc9fix3 \
         pg23_39 agl1_13_order39 agl1_13_order52 cyc12fix1 cyc11fix2 cyc10fix3 \
         s6_pairs c6_pairs tricyclic5 bicyclic7 cyc12fix2 cyc11fix3 cyc12fix3 \
         agl2_4 xor16 torus4x4; do
  python3 src/search.py --lib $g --k 4 --timeout 600 > logs/lib_$g.log 2>&1
done
