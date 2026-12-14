#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
g++ -O3 -std=c++17 crews.cpp -o crews
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
awk '$2==1' waves.txt | split -n r/6 - "$tmp/job"
pids=()
for f in "$tmp"/job*; do
 ./crews < "$f" > "$f.csv" 2> "$f.rank" &
 pids+=($!)
done
for pid in "${pids[@]}"; do wait "$pid" || { cat "$tmp"/*.rank >&2; exit 1; }; done
echo 'id,n,rule,horizon,fixed,notice' > crews.csv
sort -t, -k1,1n -k3,3n "$tmp"/*.csv >> crews.csv
echo 'id,h,width,alternate,forward,backward' > directions.csv
sort -t, -k1,1n -k2,2n -k3,3n -k4,4n "$tmp"/*.rank >> directions.csv
