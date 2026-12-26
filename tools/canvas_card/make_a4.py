# カードを A4 の紙に2枚ずつ並べた、家で刷る用の PDF を作る（名刺用紙が無いとき用）。
#   python3 make_a4.py → iCloud の 04_企画/カード_A4印刷用_20261214/ に
#     A4_キャンバス用_お礼とNFC.pdf … 上＝お礼／下＝NFC のかざしかた（1ページ目＝おもて・2ページ目＝うら）
#     A4_お礼だけ_2枚.pdf          … 上下ともお礼（アクキー・ピンズ用）
#   両面印刷は「長辺とじ」・倍率は 100%（用紙に合わせる、にしない）。まん中の点線で1回切ると、A5 よこが2枚できる。
# 文字がぼやけないように、拡大ではなく、はじめから 300dpi の大きさで描いている。
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = '/Users/KCL/Library/Mobile Documents/com~apple~CloudDocs/CHARAMARL/04_企画/カード_A4印刷用_20261214'
MM = 300 / 25.4
A4W, A4H = round(210 * MM), round(297 * MM)          # 2480 × 3508
MARGIN = 6 * MM                                       # 紙のふちと切る線から 6mm あける（家のプリンターは、ふちまで刷れない）
CW, CH = round(A4W - 2 * MARGIN), round(A4H / 2 - 2 * MARGIN)   # カード1枚の絵の大きさ（約 198×136.5mm）
BW, BH = 1075, 650                                    # もとの案の寸法（名刺 91×55mm @300dpi）。この数字で置き場所を決めている
S = CW / BW; OY = (CH / S - BH) / 2                   # 拡大率と、たてに伸びたぶんの上の余白（もとの単位）
ORANGE, PINK, PURPLE, INK, MUTED, PAPER, CREAM = (255, 138, 0), (224, 53, 91), (168, 85, 247), (17, 17, 17), (110, 110, 110), (255, 255, 255), (255, 246, 236)
WOOD, CLOTH = (226, 196, 150), (246, 241, 230)

class D:
    """もとの寸法（1075×650）の数字で描くと、300dpi の大きさに直して描く。たてはまん中に寄せる。"""
    def __init__(s, im): s.im = im; s.d = ImageDraw.Draw(im)
    def X(s, v): return round(v * S)
    def Y(s, v): return round((v + OY) * S)
    def F(s, w, size): return ImageFont.truetype(os.path.join(HERE, '..', 'reel', f'mplus{w}.ttf'), round(size * S))
    def tw(s, t, w, size): return s.d.textlength(t, font=s.F(w, size)) / S
    def text(s, x, y, t, w, size, fill): s.d.text((s.X(x), s.Y(y)), t, font=s.F(w, size), fill=fill)
    def ctext(s, y, t, w, size, fill): s.text((BW - s.tw(t, w, size)) / 2, y, t, w, size, fill)
    def rect(s, x0, y0, x1, y1, **k): s.d.rectangle([s.X(x0), s.Y(y0), s.X(x1), s.Y(y1)], **s.k(k))
    def rrect(s, x0, y0, x1, y1, r, **k): s.d.rounded_rectangle([s.X(x0), s.Y(y0), s.X(x1), s.Y(y1)], s.X(r), **s.k(k))
    def oval(s, x0, y0, x1, y1, **k): s.d.ellipse([s.X(x0), s.Y(y0), s.X(x1), s.Y(y1)], **s.k(k))
    def line(s, x0, y0, x1, y1, fill, width): s.d.line([s.X(x0), s.Y(y0), s.X(x1), s.Y(y1)], fill=fill, width=s.X(width))
    def arc(s, cx, cy, r, a0, a1, fill, width): s.d.arc([s.X(cx - r), s.Y(cy - r), s.X(cx + r), s.Y(cy + r)], a0, a1, fill=fill, width=s.X(width))
    def k(s, k):
        if 'width' in k: k['width'] = s.X(k['width'])
        return k
    def bands(s, top, bottom, h=18):                 # 上下の色の帯は、カードのふちに付ける（まん中に寄せない）
        s.d.rectangle([0, 0, CW, s.X(h)], fill=top); s.d.rectangle([0, CH - s.X(h), CW, CH], fill=bottom)
    def logo(s, x, y, size):
        s.text(x, y, 'CHARA', 900, size, ORANGE); x2 = x + s.tw('CHARA', 900, size); s.text(x2, y, 'MARL', 900, size, PURPLE)
        return x2 + s.tw('MARL', 900, size)
    def qr(s, url, right, y, cell=6):
        js = "require('/Users/KCL/charamarl/js/qr.js'); const m = globalThis.cmQR.matrix(process.argv[1]); const rows = []; for (let y = 0; y < m.size; y++){ let r = ''; for (let x = 0; x < m.size; x++) r += m.dark(x, y) ? '1' : '0'; rows.push(r); } console.log(JSON.stringify(rows));"
        rows = json.loads(subprocess.check_output(['node', '-e', js, url]).decode()); n = len(rows); qx = right - n * cell
        for yy, r in enumerate(rows):
            for xx, c in enumerate(r):
                if c == '1': s.d.rectangle([s.X(qx + xx * cell), s.Y(y + yy * cell), s.X(qx + (xx + 1) * cell) - 1, s.Y(y + (yy + 1) * cell) - 1], fill=INK)

def new(bg=PAPER): im = Image.new('RGB', (CW, CH), bg); return im, D(im)

def nfc_omote():
    im, d = new(); d.bands(ORANGE, PURPLE)
    d.logo(64, 58, 40)
    d.text(64, 150, 'うらのシールに、', 900, 68, INK); d.text(64, 238, 'スマホをかざしてね', 900, 68, INK)
    d.text(64, 356, 'この絵を描いた作家さんの', 700, 36, INK); d.text(64, 404, 'ページが開きます。', 700, 36, INK)
    d.text(64, 520, 'アプリはいりません。カメラも使いません。', 700, 26, MUTED)
    x0, y0, s = 760, 150, 250
    d.rrect(x0, y0, x0 + s, y0 + s, 10, fill=WOOD, outline=(170, 140, 100), width=4)
    d.rect(x0 + 34, y0 + 34, x0 + s - 34, y0 + s - 34, fill=CLOTH, outline=(200, 185, 160), width=3)
    cx, cy = x0 + s - 20, y0 + s - 17
    d.oval(cx - 30, cy - 30, cx + 30, cy + 30, fill=PAPER, outline=PURPLE, width=6)
    d.text(cx - d.tw('N', 900, 30) / 2, cy - 21, 'N', 900, 30, PURPLE)
    d.text(x0 + (s - d.tw('キャンバスの裏', 700, 24)) / 2, y0 + s / 2 - 16, 'キャンバスの裏', 700, 24, (150, 125, 90))
    d.text(x0 - 6, y0 + s + 26, '木枠の、丸いシール', 900, 28, PURPLE)
    for i in range(3): d.arc(cx, cy, 44 + i * 22, 180, 270, ORANGE, 6)
    return im

def nfc_ura():
    im, d = new(); d.bands(PURPLE, ORANGE)
    d.text(64, 52, 'かざしかた', 900, 44, INK); y = 138
    for n, t in (('1', 'キャンバスを裏返して、木枠の丸いシールを見つける'), ('2', 'スマホをシールに近づける'), ('3', '画面に出たお知らせをタップ')):
        d.oval(64, y, 112, y + 48, fill=ORANGE); d.text(88 - d.tw(n, 900, 30) / 2, y + 3, n, 900, 30, PAPER); d.text(130, y + 4, t, 900, 30, INK)
        if n == '2':
            d.text(130, y + 50, 'iPhone：上のはし　／　Android：背中のまん中あたり', 700, 24, MUTED)
            d.text(130, y + 82, '（Android は、設定で NFC をオンに）', 700, 24, MUTED); y += 70
        y += 70
    d.line(64, 432, BW - 64, 432, (225, 225, 225), 3)
    d.qr('https://charamarl.com/n/cvcard', BW - 64, 446)
    d.text(64, 462, 'うまくいかないときは', 900, 28, INK)
    d.text(64, 506, 'カメラでこの QR を読むと、アーティスト一覧が開きます。', 700, 23, MUTED)
    end = d.logo(64, 562, 30); d.text(end + 14, 567, 'charamarl.com', 700, 24, MUTED)
    return im

def thanks_omote():
    im, d = new(CREAM)
    d.d.rounded_rectangle([d.X(30), d.X(30), CW - d.X(30), CH - d.X(30)], d.X(36), fill=PAPER)
    for i, c in enumerate((ORANGE, PINK, PURPLE)):
        x = BW / 2 + (i - 1) * 40; d.oval(x - 11, 93, x + 11, 115, fill=c)
    d.ctext(150, 'ありがとうございます', 900, 84, INK)
    d.ctext(300, 'お迎えいただいた1点が、', 700, 38, INK); d.ctext(354, '作家さんの次の作品の力になります。', 700, 38, INK)
    d.logo((BW - d.tw('CHARA', 900, 44) - d.tw('MARL', 900, 44)) / 2, 470, 44)
    d.ctext(536, 'キャラクターとアートの市場', 700, 26, MUTED)
    return im

def thanks_ura():
    im, d = new(); d.bands(ORANGE, PURPLE)
    d.text(64, 58, 'ひとこと', 900, 34, MUTED)
    for y in (190, 270, 350): d.line(64, y, BW - 64, y, (215, 215, 215), 3)
    d.line(64, 432, BW - 64, 432, (235, 235, 235), 3)
    d.qr('https://charamarl.com/n/thanks', BW - 64, 446)
    d.text(64, 462, 'ほかの作家さんの作品も、のぞいてみてください', 900, 27, INK)
    d.text(64, 506, '届いた作品を #CHARAMARL で見せてもらえたら、うれしいです。', 700, 23, MUTED)
    end = d.logo(64, 562, 30); d.text(end + 14, 567, 'charamarl.com', 700, 24, MUTED)
    return im

def page(top, bottom):
    p = Image.new('RGB', (A4W, A4H), PAPER); d = ImageDraw.Draw(p); m = round(MARGIN)
    p.paste(top, (m, m)); p.paste(bottom, (m, A4H // 2 + m))
    for x in range(0, A4W, 36): d.line([x, A4H // 2, x + 18, A4H // 2], fill=(170, 170, 170), width=2)   # 切る線
    return p

os.makedirs(OUT, exist_ok=True)
to, tu, no, nu = thanks_omote(), thanks_ura(), nfc_omote(), nfc_ura()
sets = {'A4_キャンバス用_お礼とNFC': (page(to, no), page(tu, nu)), 'A4_お礼だけ_2枚': (page(to, to), page(tu, tu))}
for name, (p1, p2) in sets.items():
    p1.save(os.path.join(OUT, name + '.pdf'), 'PDF', resolution=300, save_all=True, append_images=[p2])
    sheet = Image.new('RGB', (A4W * 2 + 180, A4H + 120), (238, 238, 240)); sheet.paste(p1, (60, 60)); sheet.paste(p2, (A4W + 120, 60))
    sheet.resize((sheet.width // 4, sheet.height // 4), Image.LANCZOS).save(os.path.join(OUT, name + '_見本.png'))
print('ok', OUT, 'カード1枚', round(CW / MM, 1), '×', round(CH / MM, 1), 'mm／QR', round(29 * 6 * S / MM, 1), 'mm')
