#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-3}
for f in exact frontier stress window; do g++ -O3 -std=c++17 -fopenmp "$f.cpp" -o "$f"; done
python manifests.py
python small.py | tee small.log
./exact < waves.txt > raw_exact.csv
./frontier < waves.txt > portfolio.csv
python validate.py | tee audit.log
./stress <waves.txt >stress.csv
./window < waves.txt > windows.csv
python analysis.py | tee analysis.log
python figures.py

python restricted.py | tee restricted.log
bash extra.sh
g++ -O3 -std=c++17 parallel.cpp -o parallel
./parallel < waves.txt > parallel.csv
python paired.py | tee paired.log
bash crews.sh
python crew_check.py | tee crew_check.log
