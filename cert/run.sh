#!/usr/bin/env bash
# Run in a writable copy. Scripts require Python 3.12 and GNU g++.
set -euo pipefail
cd "$(dirname "$0")"
if [[ ${1:-} != --prepared ]]; then
 (cd ../extension
  if [[ ! -s foot.zip ]]; then
   curl -fLSs 'https://data.mendeley.com/public-api/zip/pf2w725pw3/download/1' -o foot.tmp
   mv foot.tmp foot.zip
  fi
  python manifests.py)
fi
sha256sum -c expected/waves.sha256
g++ -std=c++17 -O3 calendar.cpp -o cal
g++ -std=c++17 -O3 grid.cpp -o grid
python study.py small jitter initial displaced dense large random retry
python report.py > report.log
(cd output;sha256sum -c ../expected/objectives.sha256)
python -u verify.py | tee verification.log
python grid.py | ./grid | tee -a verification.log
diff expected/verification.log verification.log
echo "All objective digests and checks matched."
