#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
g++ -O3 -std=c++17 robustness.cpp -o robustness
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
split -n r/7 variants.txt "$tmp/in"
for f in "$tmp"/in*; do ./robustness < "$f" > "$f.csv" & done
wait
echo 'id,variant,h,lower,upper,replay10,width8,width32,rank32' > robustness.csv
sort -t, -k1,1n -k2,2n -k3,3n "$tmp"/*.csv >> robustness.csv
