# frames/s_*.jpg（ゲームの画面 960x1692）を、縦1080x1920のリールに組む。
#   python3 compose_smb.py cfg.json            → out/f_0000.jpg …
#   python3 compose_smb.py cfg.json --stills 0.5,3,6,9,12,14   → out/still_<秒>.png と out/contact_sheet.png
# 置き方：上250px・下420px・右120px は Instagram の表示（アカウント名・説明文・ボタン）と重なる目安。
#   上は説明の札だけ（y=158〜）。題名は置かない（ゲームの中に PINZ SMART BALL と出ている）。
#   ゲームは幅740で中央（右端は x=910・下端は y=1566。玉がたまる受け皿が、下の説明文にできるだけ隠れないように。発射レーンとボタンが、右のボタン列に隠れないように）。
import sys, json, glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(sys.argv[1], encoding='utf-8'))
W, H, FPS = 1080, 1920, 30
INK = (11, 10, 26); PINK = (255, 47, 168); CYAN = (25, 230, 255); YEL = (255, 228, 77)
F = lambda w, s: ImageFont.truetype(os.path.join(HERE, '..', f'mplus{w}.ttf'), s)
GW = 740; GH = round(1692 * GW / 960); GX = (W - GW) // 2; GY = 262

# ---- 地（1回だけ作る）：紺のグラデーション＋ネオンの点＋ゲームの枠 ----
BG = Image.new('RGB', (W, H)); d = ImageDraw.Draw(BG)
for y in range(H):
    t = y / H; d.line([(0, y), (W, y)], fill=(int(34 - 22 * t), int(20 - 10 * t), int(84 - 54 * t)))
for i, x in enumerate(range(36, W, 72)):
    for j, y in enumerate(range(36, H, 72)):
        c = (PINK, CYAN, YEL)[(i + j) % 3]; d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=tuple(int(v * .38) for v in c))
glow = Image.new('RGB', (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
gd.rounded_rectangle([GX - 14, GY - 14, GX + GW + 14, GY + GH + 14], 44, outline=CYAN, width=10)
glow = glow.filter(ImageFilter.GaussianBlur(16))
from PIL import ImageChops
BG = ImageChops.screen(BG, glow); d = ImageDraw.Draw(BG)
d.rounded_rectangle([GX - 10, GY - 10, GX + GW + 10, GY + GH + 10], 40, fill=INK, outline=CYAN, width=4)
MASK = Image.new('L', (GW, GH), 0); ImageDraw.Draw(MASK).rounded_rectangle([0, 0, GW, GH], 30, fill=255)

def neon(d, txt, y, font, fill, stroke, sw=8, x=None):
    w = d.textlength(txt, font=font); x = (W - w) / 2 if x is None else x
    d.text((x + 4, y + 5), txt, font=font, fill=INK, stroke_width=sw, stroke_fill=INK)
    d.text((x, y), txt, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke)
def pill(d, txt, y, size=50, fill=YEL):
    while d.textlength(txt, font=F(900, size)) + 72 > 800 and size > 34: size -= 2
    f = F(900, size); w = d.textlength(txt, font=f) + 72; x = (W - w) / 2
    d.rounded_rectangle([x, y, x + w, y + size + 36], (size + 36) // 2, fill=fill, outline=INK, width=6)
    d.text((x + 36, y + 14), txt, font=f, fill=INK)

games = sorted(glob.glob(os.path.join(HERE, 'frames', 's_*.jpg')))
n_game = min(len(games), int(cfg.get('cut', 99) * FPS))
end_from = cfg['endFrom']            # ここから、終わりの板を重ねる（秒）
timeline = [tuple(x) for x in cfg['timeline']]

def frame(k):
    t = k / FPS
    im = BG.copy(); d = ImageDraw.Draw(im)
    g = Image.open(games[min(k, len(games) - 1)]).convert('RGB').resize((GW, GH), Image.LANCZOS)
    im.paste(g, (GX, GY), MASK)
    if t < end_from:
        cap = next((c for a, b, c in timeline if a <= t < b), None)
        if cap: pill(d, cap, 158, 50)
        return im
    # 終わりの板：ゲームは動かしたまま暗くして、まん中に文字
    a = min(1, (t - end_from) / .3)
    ov = Image.new('RGBA', (W, H), (11, 10, 26, int(200 * a))); im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'); d = ImageDraw.Draw(im)
    e = cfg['end']
    neon(d, e['l1'], 640, F(900, 104), 'white', PINK, 9)
    neon(d, e['l2'], 770, F(900, 104), 'white', CYAN, 9)
    y = 930
    for s in e['body']: neon(d, s, y, F(900, 44), 'white', INK, 6); y += 66
    pill(d, e['pill'], y + 30, 58)
    neon(d, e['url'], y + 190, F(700, 44), 'white', INK, 6)
    neon(d, e['cta'], y + 252, F(900, 44), YEL, INK, 6)
    return im

total = n_game
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
if '--stills' in sys.argv:
    secs = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]; ims = []
    for sec in secs:
        im = frame(min(total - 1, int(round(sec * FPS)))); im.save(os.path.join(HERE, 'out', f'still_{sec:.1f}s.png')); ims.append(im)
    w, h, k = 360, 640, 1 / 3; sheet = Image.new('RGB', (w * len(ims), h + 56), 'white')
    for j, im in enumerate(ims):
        tile = im.resize((w, h), Image.LANCZOS).convert('RGBA'); ov = Image.new('RGBA', (w, h), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for box in [(0, 0, w, int(250 * k)), (0, h - int(420 * k), w, h), (w - int(120 * k), 0, w, h)]: od.rectangle(box, fill=(255, 0, 80, 46))
        sheet.paste(Image.alpha_composite(tile, ov).convert('RGB'), (j * w, 0))
        sd = ImageDraw.Draw(sheet); lab = f'{secs[j]:.1f}s'; sd.text((j * w + (w - sd.textlength(lab, font=F(700, 40))) / 2, h + 6), lab, font=F(700, 40), fill=INK)
    sheet.save(os.path.join(HERE, 'out', 'contact_sheet.png')); print('stills', len(ims), 'total sec', total / FPS); sys.exit()
for f in glob.glob(os.path.join(HERE, 'out', 'f_*.jpg')): os.remove(f)
for k in range(total): frame(k).save(os.path.join(HERE, 'out', f'f_{k:04d}.jpg'), quality=92)
print('frames', total, 'sec', total / FPS)
