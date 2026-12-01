#!/bin/bash
# Cắt 3 đoạn 5' từ test4.webm (giữ chất lượng gốc, wav mono 16 kHz — transcribe.py lọc tiếp bằng ffmpeg)
set -e
cd "$(dirname "$0")"
mkdir -p clips
cut() { ffmpeg -nostdin -hide_banner -loglevel error -y -ss "$2" -t 300 -i test4.webm -ac 1 -ar 16000 -c:a pcm_s16le "clips/$1.wav"; }
cut A 0
cut B 1320
cut C 600
ls -la clips
