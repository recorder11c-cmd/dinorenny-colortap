# キャンバスアートに同梱するカードの案（名刺サイズ 91×55mm・両面・全作品で共通の1種類）。
#   python3 make_card.py  → 出力先（iCloud の 04_企画/キャンバス_NFCカード案_20261214/）に
#   omote.png / ura.png（300dpi・仕上がり寸法 1075×650px）と、2面を並べた 見本.png を書き出す。
# 作家さんの絵は使わない（どの絵にも同じカードを入れるため）。QR は charamarl の js/qr.js で作る。
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = '/Users/KCL/Library/Mobile Documents/com~apple~CloudDocs/CHARAMARL/04_企画/キャンバス_NFCカード案_20261214'
QR_URL = 'https://charamarl.com/n/cvcard'
W, H = 1075, 650                      # 91×55mm @300dpi
ORANGE, PURPLE, INK, MUTED, PAPER = (255, 138, 0), (168, 85, 247), (17, 17, 17), (110, 110, 110), (255, 255, 255)
WOOD, CLOTH = (226, 196, 150), (246, 241, 230)
F = lambda w, s: ImageFont.truetype(os.path.join(HERE, '..', 'reel', f'mplus{w}.ttf'), s)

def logo(d, x, y, size):
    f = F(900, size); d.text((x, y), 'CHARA', font=f, fill=ORANGE); x2 = x + d.textlength('CHARA', font=f); d.text((x2, y), 'MARL', font=f, fill=PURPLE)
    return x2 + d.textlength('MARL', font=f)

def waves(d, cx, cy, r0, n, color, width=6, start=200, end=340):
    for i in range(n):
        r = r0 + i * 22; d.arc([cx - r, cy - r, cx + r, cy + r], start, end, fill=color, width=width)

def qr_matrix(text):
    js = "require('/Users/KCL/charamarl/js/qr.js'); const m = globalThis.cmQR.matrix(process.argv[1]); const rows = []; for (let y = 0; y < m.size; y++){ let r = ''; for (let x = 0; x < m.size; x++) r += m.dark(x, y) ? '1' : '0'; rows.push(r); } console.log(JSON.stringify(rows));"
    return json.loads(subprocess.check_output(['node', '-e', js, text]).decode())

def omote():
    im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 18], fill=ORANGE); d.rectangle([0, H - 18, W, H], fill=PURPLE)
    logo(d, 64, 58, 40)
    d.text((64, 150), 'うらのシールに、', font=F(900, 68), fill=INK)
    d.text((64, 238), 'スマホをかざしてね', font=F(900, 68), fill=INK)
    f = F(900, 38); pw = d.textlength('TAP PARADE', font=f) + 44           # 開くページの名前（黒い札に黄色の字）
    d.rounded_rectangle([64, 344, 64 + pw, 406], 31, fill=INK); d.text((86, 350), 'TAP PARADE', font=f, fill=(255, 225, 74))
    d.text((64 + pw + 14, 354), 'が、はじまります。', font=F(700, 34), fill=INK)
    d.text((64, 428), 'タップするたび、作家さんの絵がつぎつぎ出てきます。', font=F(700, 27), fill=INK)
    d.text((64, 520), 'アプリはいりません。カメラも使いません。', font=F(700, 26), fill=MUTED)
    # 右：キャンバスの裏（木枠）と、丸いシール、近づけるスマホ
    x0, y0, s = 760, 150, 250
    d.rounded_rectangle([x0, y0, x0 + s, y0 + s], 10, fill=WOOD, outline=(170, 140, 100), width=4)
    d.rectangle([x0 + 34, y0 + 34, x0 + s - 34, y0 + s - 34], fill=CLOTH, outline=(200, 185, 160), width=3)
    cx, cy = x0 + s - 20, y0 + s - 17
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=PAPER, outline=PURPLE, width=6)
    d.text((cx - d.textlength('N', font=F(900, 30)) / 2, cy - 21), 'N', font=F(900, 30), fill=PURPLE)
    d.text((x0 + (s - d.textlength('キャンバスの裏', font=F(700, 24))) / 2, y0 + s / 2 - 16), 'キャンバスの裏', font=F(700, 24), fill=(150, 125, 90))
    d.text((x0 - 6, y0 + s + 26), '木枠の、丸いシール', font=F(900, 28), fill=PURPLE)
    waves(d, cx, cy, 44, 3, ORANGE, 6, 180, 270)
    return im

def ura():
    im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 18], fill=PURPLE); d.rectangle([0, H - 18, W, H], fill=ORANGE)
    d.text((64, 52), 'かざしかた', font=F(900, 44), fill=INK)
    steps = [('1', 'キャンバスを裏返して、木枠の丸いシールを見つける'),
             ('2', 'スマホをシールに近づける'),
             ('3', '画面に出たお知らせをタップ')]
    y = 138
    for n, t in steps:
        d.ellipse([64, y, 64 + 48, y + 48], fill=ORANGE); d.text((64 + 24 - d.textlength(n, font=F(900, 30)) / 2, y + 3), n, font=F(900, 30), fill=PAPER)
        d.text((130, y + 4), t, font=F(900, 30), fill=INK)
        if n == '2':
            d.text((130, y + 50), 'iPhone：上のはし　／　Android：背中のまん中あたり', font=F(700, 24), fill=MUTED)
            d.text((130, y + 82), '（Android は、設定で NFC をオンに）', font=F(700, 24), fill=MUTED); y += 70
        y += 70
    # 読めないとき：QR（かざす話と混ざらないように、線で分ける）
    d.line([64, 432, W - 64, 432], fill=(225, 225, 225), width=3)
    rows = qr_matrix(QR_URL); n = len(rows); cell = 6; q = n * cell; qx, qy = W - 64 - q, 446   # 1ます 0.5mm・全体 約15mm
    for yy, r in enumerate(rows):
        for xx, c in enumerate(r):
            if c == '1': d.rectangle([qx + xx * cell, qy + yy * cell, qx + (xx + 1) * cell - 1, qy + (yy + 1) * cell - 1], fill=INK)
    d.text((64, 462), 'うまくいかないときは', font=F(900, 28), fill=INK)
    d.text((64, 506), 'カメラでこの QR を読むと、アーティスト一覧が開きます。', font=F(700, 23), fill=MUTED)
    end = logo(d, 64, 562, 30); d.text((end + 14, 567), 'charamarl.com', font=F(700, 24), fill=MUTED)
    return im, q

os.makedirs(OUT, exist_ok=True)
a = omote(); b, q = ura()
a.save(os.path.join(OUT, 'omote.png'), dpi=(300, 300)); b.save(os.path.join(OUT, 'ura.png'), dpi=(300, 300))
sheet = Image.new('RGB', (W * 2 + 120, H + 150), (238, 238, 240)); sd = ImageDraw.Draw(sheet)
sheet.paste(a, (40, 40)); sheet.paste(b, (W + 80, 40))
sd.text((40, H + 62), 'おもて', font=F(900, 34), fill=INK); sd.text((W + 80, H + 62), 'うら', font=F(900, 34), fill=INK)
sd.text((240, H + 68), '名刺サイズ 91×55mm（よこ）', font=F(700, 26), fill=MUTED)
sheet.save(os.path.join(OUT, '見本.png'))
print('ok', OUT, 'QR', q, 'px =', round(q / 300 * 25.4, 1), 'mm')
