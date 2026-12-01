#!/bin/bash
# ./run.sh <cấu hình> [đối số thêm cho transcribe.py: --prompt "..." --hotwords "..."]
set -e
cd "$(dirname "$0")"
NAME="$1"; shift
APP=/var/www/tpe/shared/meeting-ai
mkdir -p "out/$NAME"
for c in A B C; do
  t0=$(date +%s)
  nice -n 19 "$APP/venv/bin/python" transcribe.py "clips/$c.wav" "out/$NAME/$c.json" --model "$APP/models/large-v3" --threads 4 --beam 5 "$@"
  echo "$NAME $c $(( $(date +%s) - t0 ))s" | tee -a "out/$NAME/time.log"
done
