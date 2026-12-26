# A4 1枚に、お礼のカード6枚（上3段）＋ NFC のかざしかた6枚（下3段）を並べた、家で刷る用の PDF を作る。
#   python3 make_a4_12.py → iCloud の 04_企画/カード_A4印刷用_20261214/ に
#     A4_12枚_長辺とじ用.pdf     … ふつうはこちら。両面印刷で「長辺とじ」を選ぶ（コンビニのコピー機・手で左右に裏返して入れ直すとき）
#     A4_12枚_短辺とじ用.pdf     … 自動両面が「短辺とじ」しか選べないプリンター用（うらのページを 180° 回してある）
#   どちらも 1ページ目＝おもて・2ページ目＝うら。倍率は 100%。切る線は、おもてにだけ刷ってある。
# カード1枚は 99×47mm（切ったあとの大きさ）。絵は切る線から 3mm 内側（両面のずれ・切りずれで欠けないように）。
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = '/Users/KCL/Library/Mobile Documents/com~apple~CloudDocs/CHARAMARL/04_企画/カード_A4印刷用_20261214'
MM = 300 / 25.4
A4W, A4H = round(210 * MM), round(297 * MM)
COLS, ROWS = 2, 6
CELL_W, CELL_H, INSET = round(99 * MM), round(47 * MM), round(3 * MM)     # 切ったあとの1枚＝99×47mm
AW, AH = round(93 * MM), round(41 * MM)                                    # 1枚の絵＝93×41mm
BH = 500; S = AH / BH; BW = AW / S                                         # 置き場所を決める単位（たて 500）。BW は約 1134
R = BW - 56                                                                # 右のはし
ORANGE, PINK, PURPLE, INK, MUTED, PAPER, CREAM = (255, 138, 0), (224, 53, 91), (168, 85, 247), (17, 17, 17), (110, 110, 110), (255, 255, 255), (255, 246, 236)
WOOD, CLOTH = (226, 196, 150), (246, 241, 230)
def font(w, px): return ImageFont.truetype(os.path.join(HERE, '..', 'reel', f'mplus{w}.ttf'), px)

class D:
    def __init__(s, im): s.im = im; s.d = ImageDraw.Draw(im)
    def P(s, v): return round(v * S)
    def tw(s, t, w, size): return s.d.textlength(t, font=font(w, s.P(size))) / S
    def text(s, x, y, t, w, size, fill, maxx=None):
        assert x + s.tw(t, w, size) <= (maxx or R) + 1, ('はみ出し', t, x + s.tw(t, w, size))
        s.d.text((s.P(x), s.P(y)), t, font=font(w, s.P(size)), fill=fill)
    def ctext(s, y, t, w, size, fill): s.text((BW - s.tw(t, w, size)) / 2, y, t, w, size, fill)
    def rect(s, x0, y0, x1, y1, **k): s.d.rectangle([s.P(x0), s.P(y0), s.P(x1), s.P(y1)], **s.k(k))
    def rrect(s, x0, y0, x1, y1, r, **k): s.d.rounded_rectangle([s.P(x0), s.P(y0), s.P(x1), s.P(y1)], s.P(r), **s.k(k))
    def oval(s, x0, y0, x1, y1, **k): s.d.ellipse([s.P(x0), s.P(y0), s.P(x1), s.P(y1)], **s.k(k))
    def line(s, x0, y0, x1, y1, fill, width): s.d.line([s.P(x0), s.P(y0), s.P(x1), s.P(y1)], fill=fill, width=s.P(width))
    def arc(s, cx, cy, r, a0, a1, fill, width): s.d.arc([s.P(cx - r), s.P(cy - r), s.P(cx + r), s.P(cy + r)], a0, a1, fill=fill, width=s.P(width))
    def k(s, k):
        if 'width' in k: k['width'] = s.P(k['width'])
        return k
    def bands(s, top, bottom, h=12): s.d.rectangle([0, 0, AW, s.P(h)], fill=top); s.d.rectangle([0, AH - s.P(h), AW, AH], fill=bottom)
    def logo(s, x, y, size):
        s.text(x, y, 'CHARA', 900, size, ORANGE); x2 = x + s.tw('CHARA', 900, size); s.text(x2, y, 'MARL', 900, size, PURPLE)
        return x2 + s.tw('MARL', 900, size)
    def qr(s, url, top, cell=6):                     # 1マス＝実寸 6px（0.51mm）。右のはしにそろえる。左のはしの位置を返す
        js = "require('/Users/KCL/charamarl/js/qr.js'); const m = globalThis.cmQR.matrix(process.argv[1]); const rows = []; for (let y = 0; y < m.size; y++){ let r = ''; for (let x = 0; x < m.size; x++) r += m.dark(x, y) ? '1' : '0'; rows.push(r); } console.log(JSON.stringify(rows));"
        rows = json.loads(subprocess.check_output(['node', '-e', js, url]).decode()); n = len(rows); qx = s.P(R) - n * cell; qy = s.P(top)
        for yy, r in enumerate(rows):
            for xx, c in enumerate(r):
                if c == '1': s.d.rectangle([qx + xx * cell, qy + yy * cell, qx + (xx + 1) * cell - 1, qy + (yy + 1) * cell - 1], fill=INK)
        return qx / S

def new(bg=PAPER): im = Image.new('RGB', (AW, AH), bg); return im, D(im)

def nfc_omote():
    im, d = new(); d.bands(ORANGE, PURPLE)
    x0, y0, s = R - 232, 66, 220
    d.logo(56, 34, 32)
    d.text(56, 92, 'うらのシールに、', 900, 60, INK, x0 - 30); d.text(56, 166, 'スマホをかざしてね', 900, 60, INK, x0 - 30)
    pw = d.tw('TAP PARADE', 900, 32) + 40                                   # 開くページの名前（黒い札に黄色の字）
    d.rrect(56, 258, 56 + pw, 312, 27, fill=INK); d.text(76, 264, 'TAP PARADE', 900, 32, (255, 225, 74))
    d.text(56 + pw + 14, 266, 'が、はじまります。', 700, 31, INK, x0 - 30)
    d.text(56, 334, 'タップするたび、作家さんの絵がつぎつぎ出てきます。', 700, 26, INK, x0 - 30)
    d.text(56, 420, 'アプリはいりません。カメラも使いません。', 700, 23, MUTED)
    d.rrect(x0, y0, x0 + s, y0 + s, 9, fill=WOOD, outline=(170, 140, 100), width=4)
    d.rect(x0 + 30, y0 + 30, x0 + s - 30, y0 + s - 30, fill=CLOTH, outline=(200, 185, 160), width=3)
    cx, cy = x0 + s - 18, y0 + s - 15
    d.oval(cx - 27, cy - 27, cx + 27, cy + 27, fill=PAPER, outline=PURPLE, width=5)
    d.text(cx - d.tw('N', 900, 27) / 2, cy - 19, 'N', 900, 27, PURPLE)
    d.text(x0 + (s - d.tw('キャンバスの裏', 700, 22)) / 2, y0 + s / 2 - 46, 'キャンバスの裏', 700, 22, (150, 125, 90))
    d.text(x0 - 4, y0 + s + 22, '木枠の、丸いシール', 900, 26, PURPLE, BW)
    for i in range(3): d.arc(cx, cy, 40 + i * 20, 180, 270, ORANGE, 5)
    return im

def foot(d, url, head, sub):                         # うらの下半分（QR・ひとこと・ロゴ）は2種類で同じ形
    left = d.qr(url, 282)
    d.line(56, 298, left - 34, 298, (225, 225, 225), 3)
    d.text(56, 314, head, 900, 26, INK, left - 30); d.text(56, 356, sub, 700, 22, MUTED, left - 30)
    end = d.logo(56, 414, 28); d.text(end + 14, 419, 'charamarl.com', 700, 22, MUTED)

def nfc_ura():
    im, d = new(); d.bands(PURPLE, ORANGE)
    d.text(56, 28, 'かざしかた', 900, 36, INK)
    for n, y, t in (('1', 86, 'キャンバスを裏返して、木枠の丸いシールを見つける'), ('2', 142, 'スマホをシールに近づける'), ('3', 232, '画面に出たお知らせをタップ')):
        d.oval(56, y, 100, y + 44, fill=ORANGE); d.text(78 - d.tw(n, 900, 27) / 2, y + 3, n, 900, 27, PAPER); d.text(116, y + 4, t, 900, 28, INK)
    d.text(116, 188, 'iPhone：上のはし　／　Android：背中のまん中あたり（設定で NFC をオンに）', 700, 22, MUTED)
    foot(d, 'https://charamarl.com/n/cvcard', 'うまくいかないときは', 'カメラでこの QR を読むと、アーティスト一覧が開きます。')
    return im

def thanks_omote():
    im, d = new(CREAM)
    d.d.rounded_rectangle([d.P(20), d.P(20), AW - d.P(20), AH - d.P(20)], d.P(30), fill=PAPER)
    for i, c in enumerate((ORANGE, PINK, PURPLE)):
        x = BW / 2 + (i - 1) * 36; d.oval(x - 10, 62, x + 10, 82, fill=c)
    d.ctext(100, 'ありがとうございます', 900, 76, INK)
    d.ctext(218, 'お迎えいただいた1点が、', 700, 32, INK); d.ctext(264, '作家さんの次の作品の力になります。', 700, 32, INK)
    d.logo((BW - d.tw('CHARA', 900, 38) - d.tw('MARL', 900, 38)) / 2, 346, 38)
    d.ctext(404, 'キャラクターとアートの市場', 700, 23, MUTED)
    return im

def thanks_ura():
    im, d = new(); d.bands(ORANGE, PURPLE)
    d.text(56, 34, 'ひとこと', 900, 30, MUTED)
    for y in (124, 190, 256): d.line(56, y, R, y, (215, 215, 215), 3)
    foot(d, 'https://charamarl.com/n/thanks', 'ほかの作家さんの作品も、のぞいてみてください', '届いた作品を #CHARAMARL で見せてもらえたら、うれしいです。')
    return im

X0, Y0 = (A4W - COLS * CELL_W) // 2, (A4H - ROWS * CELL_H) // 2
def page(top, bottom, cut, mark):
    p = Image.new('RGB', (A4W, A4H), PAPER); d = ImageDraw.Draw(p)
    for r in range(ROWS):
        for c in range(COLS): p.paste(top if r < ROWS // 2 else bottom, (X0 + c * CELL_W + INSET, Y0 + r * CELL_H + INSET))
    if cut:                                           # 切る線は、おもてにだけ（うらにも刷ると、両面のずれで二重に見える）
        for c in range(COLS + 1): d.line([X0 + c * CELL_W, Y0 - 30, X0 + c * CELL_W, Y0 + ROWS * CELL_H + 30], fill=(185, 185, 185), width=2)
        for r in range(ROWS + 1): d.line([X0 - 30, Y0 + r * CELL_H, X0 + COLS * CELL_W + 30, Y0 + r * CELL_H], fill=(185, 185, 185), width=2)
    f = font(700, 26); d.text(((A4W - d.textlength(mark, font=f)) / 2, 44), mark, font=f, fill=(150, 150, 150))   # 上の余白の目じるし（切り落とす）
    return p

os.makedirs(OUT, exist_ok=True)
p1 = page(thanks_omote(), nfc_omote(), True, 'おもて・こちらが上')
p2 = page(thanks_ura(), nfc_ura(), False, 'うら・こちらが上')
for name, back in (('A4_12枚_短辺とじ用', p2.rotate(180)), ('A4_12枚_長辺とじ用', p2)):
    p1.save(os.path.join(OUT, name + '.pdf'), 'PDF', resolution=300, save_all=True, append_images=[back])
sheet = Image.new('RGB', (A4W * 2 + 180, A4H + 120), (238, 238, 240)); sheet.paste(p1, (60, 60)); sheet.paste(p2, (A4W + 120, 60))
sheet.resize((sheet.width // 3, sheet.height // 3), Image.LANCZOS).save(os.path.join(OUT, 'A4_12枚_見本.png'))
if os.environ.get('CHECK'):                            # 確かめ用に、原寸のページを書き出す
    p1.save(os.path.join(os.environ['CHECK'], 'p1.png')); p2.save(os.path.join(os.environ['CHECK'], 'p2.png'))
print('ok', OUT, '／1枚', round(CELL_W / MM, 1), '×', round(CELL_H / MM, 1), 'mm／余白 左右', round(X0 / MM, 1), 'mm 上下', round(Y0 / MM, 1), 'mm／QR', round(29 * 6 / MM, 1), 'mm／いちばん小さい字', round(22 * S / MM, 2), 'mm')
