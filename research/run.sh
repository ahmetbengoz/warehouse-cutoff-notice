#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
if [[ ${1:-} != --prepared ]]; then
 python inputs.py >build.log
 tail -n +2 sources.sha256 | sha256sum -c -
 python prepare_two.py
fi
for name in solve curves pauses tie shocks; do
 g++ -O3 -std=c++17 "$name.cpp" -o "$name"
done
for name in mil external synth warehouse; do
 ./solve < "$name.in" > "$name.csv"
done
python two.py
./curves <warehouse.in >curves.csv
python exhaustive.py |tee exhaustive.log
diff reference/exhaustive.log exhaustive.log
python pauses.py
python extras.py lex
python shocks.py
python width.py
python milp.py mip
python extras.py target
python metrics.py >metrics.log
python more.py >more.log
python plots.py >plots.log
python verify.py
echo 'Verified the new scheduling objectives.'
