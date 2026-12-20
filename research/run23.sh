#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python equal23.py
python results23.py >results23.log
diff reference/results23.log results23.log
sha256sum -c reference/exact23.sha256
python bench23.py
python bench23.py --eight
python timings23.py
