#!/bin/bash
# 12体版への作り直し。使い方: ./render12.sh ig gmc ufoo ...  /  ./render12.sh yt sue
#   ig → 03_画像/reel/run_reel_<char>_v2.mp4（下の行「プロフのリンクから走れる」）
#   yt → 03_画像/reel/run_reel_<char>_yt.mp4（下の行「チャンネルのリンクから走れる」）
# 公開中のゲームを手元のChromeで撮る。途中でゲームオーバーしたら3回まで撮り直す
cd "$(dirname "$0")"
OUT="/Users/KCL/Library/Mobile Documents/com~apple~CloudDocs/CHARAMARL/03_画像/reel"
MODE="$1"; shift
for c in "$@"; do
  case $c in gmc|inkumo|mony|yurucrazy|putti|mossun) FLIP=true;; *) FLIP=false;; esac
  case $c in blockma|putti) PIX=true;; *) PIX=false;; esac
  case $c in sue) HERO=/Users/KCL/charamarl/run-art/sue_pixel.png; PIX=true;; *) HERO=/Users/KCL/charamarl/run-art/run_$c.png;; esac
  for try in 1 2 3; do
    rm -rf frames; mkdir -p frames
    PW_CHANNEL=chrome node capture.js $c 11 "https://charamarl.com/run.html" > "log12_$c.txt" 2>&1
    n=$(ls frames | wc -l | tr -d ' ')
    if [ "$n" -ge 330 ]; then break; fi
  done
  if [ "$n" -lt 240 ]; then echo "capture failed $c ($n)"; continue; fi
  if [ "$MODE" = "yt" ]; then CTA="チャンネルのリンクから走れる"; NAME="run_reel_${c}_yt.mp4"; else CTA="プロフのリンクから走れる"; NAME="run_reel_${c}_v2.mp4"; fi
  rm -rf out; mkdir -p out
  printf '{"hero":"%s","flip":%s,"pixel":%s,"title1":"CHARAMARL","title2":"RUN","titleSize":94,"subtitle":"アクキーのキャラ12体で、かけっこ","url":"charamarl.com/run.html","endSub":"キャラは12体から選べる","cta":"%s"}' "$HERO" "$FLIP" "$PIX" "$CTA" > "cfg12_$c.json"
  PYTHONIOENCODING=utf-8 python3 -X utf8 compose.py "cfg12_$c.json" >> "log12_$c.txt" 2>&1 || { echo "compose failed $c"; continue; }
  ffmpeg -y -loglevel error -framerate 30 -i out/f_%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 20 -movflags +faststart "$OUT/$NAME" && echo "done $c frames=$n try=$try"
done
echo ALL_DONE
