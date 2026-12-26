# 販売中のアクキー・ピンズの画像を charamarl リポジトリから取り、余白を切って縮めて assets/ に置く(assets/ は git に入れない)
# 一覧は charamarl/js/products.js (CM_PRODUCTS) が唯一の出どころ。使い方: python3 prep_assets.py
import json, os, subprocess
from PIL import Image
SRC = '/Users/KCL/charamarl'; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets'); os.makedirs(OUT, exist_ok=True)
js = "global.window=global; require(process.argv[1]); console.log(JSON.stringify(window.CM_PRODUCTS))"
items = json.loads(subprocess.check_output(['node', '-e', js, os.path.join(SRC, 'js/products.js')]))
out = {'keyrings': [], 'pins': []}
for p in items:
    kind = 'keyrings' if p['kind'] == 'アクリルキーホルダー' else 'pins' if p['kind'].startswith('ピンズ') else None
    if not kind: continue
    im = Image.open(os.path.join(SRC, p['img'].lstrip('./'))).convert('RGBA'); im = im.crop(im.getbbox())
    im.thumbnail((420, 420) if kind == 'pins' else (360, 640), Image.LANCZOS)
    f = f"{kind}_{p['id']}.png"; im.save(os.path.join(OUT, f))
    out[kind].append({'id': p['id'], 'name': p['name'].replace('ピンズ ', ''), 'creator': p['creator'], 'price': p['price'], 'img': f, 'w': im.width, 'h': im.height})
json.dump(out, open(os.path.join(OUT, 'goods.json'), 'w'), ensure_ascii=False)
print({k: len(v) for k, v in out.items()})
