#!/bin/sh
# Cyclic-invariant VC-2 / TD>=4 searches, increasing n.
cd /home/claude/rtd-vc2-search
for n in 8 9 10 11 12 13 14; do
  python3 src/search.py --n $n --k 4 --group cyclic --timeout 1500 > logs/n${n}_cyclic.log 2>&1
done
