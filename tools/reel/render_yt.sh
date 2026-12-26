#!/bin/bash
# 使い方: ./render_yt.sh putti mossun   → frames_<char>/ から iCloud/CHARAMARL/03_画像/reel/run_reel_<char>_yt.mp4（YouTubeショート用・下の行は「チャンネルのリンクから走れる」）
# 先に: PW_CHANNEL=chrome node capture.js <char> 11 <ゲームURL> して frames を frames_<char> にコピーしておく
cd "$(dirname "$0")"
OUT="/Users/KCL/Library/Mobile Documents/com~apple~CloudDocs/CHARAMARL/03_画像/reel"
N="${CHARS_N:-12}"
for c in "$@"; do
  case $c in sue) HERO=/Users/KCL/charamarl/run-art/sue_pixel.png; PIX=true; FLIP=false;; putti) HERO=/Users/KCL/charamarl/run-art/run_putti.png; PIX=true; FLIP=true;; *) HERO=/Users/KCL/charamarl/run-art/run_$c.png; PIX=false; FLIP=true;; esac
  rm -rf frames out; mkdir -p out; cp -R "frames_$c" frames
  printf '{"hero":"%s","flip":%s,"pixel":%s,"title1":"CHARAMARL","title2":"RUN","titleSize":94,"subtitle":"アクキーのキャラ%s体で、かけっこ","url":"charamarl.com/run.html","endSub":"キャラは%s体から選べる","cta":"チャンネルのリンクから走れる"}' "$HERO" "$FLIP" "$PIX" "$N" "$N" > "cfg_${c}_yt.json"
  PYTHONIOENCODING=utf-8 python3 -X utf8 compose.py "cfg_${c}_yt.json" >> "log_${c}_yt.txt" 2>&1 || { echo "compose failed $c"; continue; }
  ffmpeg -y -loglevel error -framerate 30 -i out/f_%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 20 -movflags +faststart "$OUT/run_reel_${c}_yt.mp4" && echo "done $c"
done
echo ALL_DONE
