#!/usr/bin/env bash
# Run after cert/run.sh and research/run.sh or with S2 reference inputs.
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sed -n '/^int main()/q;p' tie.cpp > lex.inc
for f in cold frontier22 screen dated; do g++ -O3 -std=c++17 "$f.cpp" -o "$f"; done
g++ -O3 -std=c++17 ../cert/calendar.cpp -o ../cert/cal
python front22.py
python retain.py >retention.log
diff reference/retention.log retention.log
python -u tick22.py >tick22.log
diff reference/tick22.log tick22.log
python phase22.py
python stress.py
python encoding.py
./screen <warehouse.in >screen.csv
python panel.py
python evidence22.py >evidence22.log
python check22.py >check22.log
python figures22.py
echo 'Frontiers, stress tests, exact objectives and independent checks passed.'
