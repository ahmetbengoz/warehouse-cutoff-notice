#!/bin/bash
set -eu
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-5}
./notice 20 2 5 <cases.txt > daily_matched.csv
./notice 20 2 5 <retail.txt > retail_matched.csv
python matched.py
