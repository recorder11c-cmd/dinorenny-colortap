#!/usr/bin/env python3
"""ブラックフライデーのリール用の素材を用意する。
    python3 bf/prep_assets.py
charamarl リポジトリの characters/canvas.json（キャンバスの売り場の出どころ）から、絵を 360px に縮めて bf/img/ に置く。
縮小だけ（切らない・色を変えない）。見本の写真はスーさんのキャンバス（自社）。"""
import json, os
from PIL import Image
SITE = '/Users/KCL/charamarl/'
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(HERE + '/img', exist_ok=True)
works = json.load(open(SITE + 'characters/canvas.json', encoding='utf-8'))
out = []
for w in works:
    im = Image.open(SITE + w['img']).convert('RGB')
    assert im.width == im.height, w['key']
    resample = Image.NEAREST if w['key'] == 'blockma' else Image.LANCZOS
    im.resize((360, 360), resample).save(f"{HERE}/img/{w['key']}.jpg", quality=90)
    out.append({'key': w['key'], 'artist': w['artist']})
ph = Image.open(SITE + 'img/canvas/photo_osaka.jpg').convert('RGB')
ph.resize((1000, round(ph.height * 1000 / ph.width)), Image.LANCZOS).save(HERE + '/img/_photo.jpg', quality=90)
json.dump(out, open(HERE + '/works.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(out), '点・', len({w['artist'] for w in out}), '組')
