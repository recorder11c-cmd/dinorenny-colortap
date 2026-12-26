# お買い上げのお礼のカードの案（名刺サイズ 91×55mm・両面・どの商品にも入れられる共通の1種類）。
#   python3 make_thanks.py → iCloud の 04_企画/サンクスカード案_20261214/ に
#   thanks_omote.png / thanks_ura.png（300dpi・1075×650px）と 見本.png を書き出す。
# 作家さんの絵は使わない。うらは手書きでひとこと書けるように罫線だけ。QR は /n/thanks（行き先はあとから変えられる）。
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = '/Users/KCL/Library/Mobile Documents/com~apple~CloudDocs/CHARAMARL/04_企画/サンクスカード案_20261214'
QR_URL = 'https://charamarl.com/n/thanks'
W, H = 1075, 650
ORANGE, PINK, PURPLE, INK, MUTED, PAPER, CREAM = (255, 138, 0), (224, 53, 91), (168, 85, 247), (17, 17, 17), (110, 110, 110), (255, 255, 255), (255, 246, 236)
F = lambda w, s: ImageFont.truetype(os.path.join(HERE, '..', 'reel', f'mplus{w}.ttf'), s)

def logo(d, x, y, size):
    f = F(900, size); d.text((x, y), 'CHARA', font=f, fill=ORANGE); x2 = x + d.textlength('CHARA', font=f); d.text((x2, y), 'MARL', font=f, fill=PURPLE)
    return x2 + d.textlength('MARL', font=f)
def center(d, txt, y, font, fill):
    d.text(((W - d.textlength(txt, font=font)) / 2, y), txt, font=font, fill=fill)
def dots(d, cx, y, r=11, gap=40):
    for i, c in enumerate((ORANGE, PINK, PURPLE)):
        x = cx + (i - 1) * gap; d.ellipse([x - r, y - r, x + r, y + r], fill=c)
def qr_matrix(text):
    js = "require('/Users/KCL/charamarl/js/qr.js'); const m = globalThis.cmQR.matrix(process.argv[1]); const rows = []; for (let y = 0; y < m.size; y++){ let r = ''; for (let x = 0; x < m.size; x++) r += m.dark(x, y) ? '1' : '0'; rows.push(r); } console.log(JSON.stringify(rows));"
    return json.loads(subprocess.check_output(['node', '-e', js, text]).decode())

def omote():
    im = Image.new('RGB', (W, H), CREAM); d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 30, W - 30, H - 30], 36, fill=PAPER)
    dots(d, W / 2, 104)
    center(d, 'ありがとうございます', 150, F(900, 84), INK)
    center(d, 'お迎えいただいた1点が、', 300, F(700, 38), INK)
    center(d, '作家さんの次の作品の力になります。', 354, F(700, 38), INK)
    lw = d.textlength('CHARA', font=F(900, 44)) + d.textlength('MARL', font=F(900, 44))
    logo(d, (W - lw) / 2, 470, 44)
    center(d, 'キャラクターとアートの市場', 536, F(700, 26), MUTED)
    return im

def ura():
    im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 18], fill=ORANGE); d.rectangle([0, H - 18, W, H], fill=PURPLE)
    d.text((64, 58), 'ひとこと', font=F(900, 34), fill=MUTED)
    for y in (190, 270, 350):                                   # 手書き用の罫線
        d.line([64, y, W - 64, y], fill=(215, 215, 215), width=3)
    d.line([64, 432, W - 64, 432], fill=(235, 235, 235), width=3)
    rows = qr_matrix(QR_URL); n = len(rows); cell = 6; q = n * cell; qx, qy = W - 64 - q, 446
    for yy, r in enumerate(rows):
        for xx, c in enumerate(r):
            if c == '1': d.rectangle([qx + xx * cell, qy + yy * cell, qx + (xx + 1) * cell - 1, qy + (yy + 1) * cell - 1], fill=INK)
    d.text((64, 462), 'ほかの作家さんの作品も、のぞいてみてください', font=F(900, 27), fill=INK)
    d.text((64, 506), '届いた作品を #CHARAMARL で見せてもらえたら、うれしいです。', font=F(700, 23), fill=MUTED)
    end = logo(d, 64, 562, 30); d.text((end + 14, 567), 'charamarl.com', font=F(700, 24), fill=MUTED)
    return im, q

os.makedirs(OUT, exist_ok=True)
a = omote(); b, q = ura()
a.save(os.path.join(OUT, 'thanks_omote.png'), dpi=(300, 300)); b.save(os.path.join(OUT, 'thanks_ura.png'), dpi=(300, 300))
sheet = Image.new('RGB', (W * 2 + 120, H + 150), (238, 238, 240)); sd = ImageDraw.Draw(sheet)
sheet.paste(a, (40, 40)); sheet.paste(b, (W + 80, 40))
sd.text((40, H + 62), 'おもて', font=F(900, 34), fill=INK); sd.text((W + 80, H + 62), 'うら（上は手書き用）', font=F(900, 34), fill=INK)
sd.text((240, H + 68), '名刺サイズ 91×55mm（よこ）', font=F(700, 26), fill=MUTED)
sheet.save(os.path.join(OUT, '見本.png'))
print('ok', OUT, 'QR', round(q / 300 * 25.4, 1), 'mm')
