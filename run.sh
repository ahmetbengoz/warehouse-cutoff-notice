#!/bin/bash
set -euo pipefail
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-5}
g++ -std=c++17 -O3 -fopenmp notice.cpp -o notice
g++ -std=c++17 -O3 -fopenmp solve.cpp -o solve
python prepare.py
python retail.py
./solve <cases.txt > pilot.csv
./solve <retail.txt > retail.csv
./notice <cases.txt > daily_notice.csv
./notice <retail.txt > retail_notice.csv
./notice 20 2 <single.txt > single_notice.csv
python test.py | tee checks.log
python summary.py | tee -a checks.log

bash matched.sh
bash replay.sh | tee replay.log

bash extension/run.sh
