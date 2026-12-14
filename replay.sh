#!/bin/bash
set -eu
g++ -std=c++17 -O3 replay.cpp -o replay
for kind in notice matched; do
  ./replay cases.txt daily_${kind}.csv
  ./replay retail.txt retail_${kind}.csv
done
./replay single.txt single_notice.csv
