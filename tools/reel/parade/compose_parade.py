# TAP PARADE の動画を仕上げる：撮ったコマ（frames/）＋ タップの時刻（events.json）から、音を作って mp4 にする。
#   python3 compose_parade.py [出力.mp4]
# 音は、ページがタップのたびに鳴らす鈴の音（12/1〜12/25 のジングルベル）と同じ式で作る。
#   1タップ＝SONG の1音（基音＋1オクターブ上＋その上の5度）／さいごのタップ＝のこりの音を 0.12 秒後から 0.21 秒おき（最後だけ長い）
import json, os, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'out', 'tap_parade_x.mp4')
ev = json.load(open(os.path.join(HERE, 'events.json'), encoding='utf-8'))
SR = 44100
C, D, E, F, G = 3, 5, 7, 8, 10
SONG = [E,E,E, E,E,E, E,G,C,D,E, F,F,F,F,F,E,E,E,E,D,D,E,D,G, E,E,E, E,E,E, E,G,C,D,E, F,F,F,F,F,E,E,E,G,G,F,D,C]
buf = np.zeros(int((ev['secs'] + 0.5) * SR))

def note(semi, t0, dur, vol):
    n = int((dur + 0.03) * SR); t = np.arange(n) / SR
    up = 1e-4 * (vol / 1e-4) ** np.clip(t / 0.012, 0, 1)                      # 0.012 秒で立ち上がる
    down = vol * (1e-4 / vol) ** np.clip((t - 0.012) / (dur - 0.012), 0, 1)   # そのあと dur までに消える
    env = np.where(t < 0.012, up, down)
    s = np.sin(2 * np.pi * 440 * 2 ** (semi / 12) * t) * env
    a = int(t0 * SR); b = min(len(buf), a + n)
    if b > a: buf[a:b] += s[:b - a]

def bell(semi, t0, long=False):
    d = 1.3 if long else 0.6
    note(semi, t0, d, .2); note(semi + 12, t0, d * .5, .07); note(semi + 19, t0, d * .3, .03)

taps = ev['taps']
for k, t in enumerate(taps[:-1]): bell(SONG[k % len(SONG)], t)
played = len(taps) - 1
rest = SONG[played % len(SONG):]
if not rest or len(rest) > 12: rest = [G, G, F, D, C]
for j, s in enumerate(rest): bell(s, taps[-1] + .12 + j * .21, j == len(rest) - 1)
print('タップ', len(taps), '／さいごに自動で鳴る音', len(rest), '／音の山', round(float(np.abs(buf).max()), 3))
buf = buf / np.abs(buf).max() * 0.82
os.makedirs(os.path.dirname(OUT), exist_ok=True)
wav = os.path.join(HERE, 'out', 'bells.wav')
os.makedirs(os.path.dirname(wav), exist_ok=True)
with wave.open(wav, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    pcm = (buf * 32767).astype('<i2'); w.writeframes(np.column_stack([pcm, pcm]).tobytes())
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(ev['fps']), '-i', os.path.join(HERE, 'frames', 'f_%04d.jpg'), '-i', wav,
       '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(ev['fps']),
       '-c:a', 'aac', '-b:a', '192k', '-t', str(ev['secs']), '-movflags', '+faststart', OUT]
subprocess.run(cmd, check=True)
print('ok', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB', ev['secs'], '秒')
