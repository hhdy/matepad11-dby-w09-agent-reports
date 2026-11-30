#!/bin/bash
cd /mnt/d/workbuddy/2026-11-23-22-29-12
for L in Z1300 Z1100 Z2700; do
  echo "############ libafehalW2599 ############" $L
  python3 _ai1/elf_sym.py /tmp/vendor_x/lib64/libafehalW2599$L.so 2>&1
  echo
done
