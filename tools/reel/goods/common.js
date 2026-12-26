// グッズPRリール3本(アクキー・ピンズ・代行販売)の共通部品。draw(t) は状態を持たず t秒の絵を描く
// 縛り(../STILLS_REVIEW.md): 差し色1色・グロー/粒子なし・ばねは行き過ぎ5%以内・四隅に置かない・文字は x120〜960 / y250〜1500
const W = 1080, H = 1920, cv = document.getElementById('cv'), g = cv.getContext('2d');
const BG = '#F2EDE2', INK = '#1B1B1F', SUB = '#6B6660', OR = '#F97316', PU = '#8B5CF6';
const F = '"M PLUS Rounded 1c", sans-serif', FL = '"Helvetica Neue", Helvetica, Arial, sans-serif';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
// ばね(減衰比0.72・約0.35秒で収まる・行き過ぎ3.8%)
function spring(t){ if (t <= 0) return 0; const Z = .72, WN = 4 / (Z * .35), WD = WN * Math.sqrt(1 - Z * Z); return 1 - Math.exp(-Z * WN * t) * (Math.cos(WD * t) + Z * WN / WD * Math.sin(WD * t)); }
const easeIn = x => { x = clamp(x); return x * x * x; };
function rr(x, y, w, h, r){ g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function fitText(txt, x, y, size, weight, col, maxW = 800, font = F){ let s = size; g.font = `${weight} ${s}px ${font}`; while (g.measureText(txt).width > maxW && s > 24){ s -= 2; g.font = `${weight} ${s}px ${font}`; } g.fillStyle = col; g.fillText(txt, x, y); }
// 入場: 下から寄ってばねで止まる。退場(t1): 上へ速く抜ける
function enter(t0, t1, fn){ return (t) => { const a = spring(t - t0), b = t1 == null ? 0 : easeIn((t - t1) / .28); if (a <= 0 || b >= 1) return; g.save(); g.globalAlpha = clamp(a * 1.6) * (1 - b); g.translate(0, (1 - a) * 46 - b * 70); fn(t, a); g.restore(); }; }
// 見出し2行。[[t0, t1, '1行目', '2行目'], ...] を順に入れ替える
function headlines(list, size = 88, y0 = 470, gap = 104){ return list.flatMap(([t0, t1, a, b]) => [a, b].map((s, i) => enter(t0 + i * .14, t1, () => { g.textAlign = 'center'; fitText(s, 540, y0 + i * gap, size, 900, INK); }))); }
function labelPill(text, col, t1){ return (t) => { const a = spring(t + .25), b = t1 && t > t1 ? easeIn((t - t1) / .28) : 0; if (b >= 1) return; g.save(); g.globalAlpha = clamp(a * 1.6) * (1 - b); g.textAlign = 'center'; g.font = `900 40px ${F}`; const w = g.measureText(text).width + 64; g.fillStyle = col; rr(540 - w/2, 286, w, 68, 34); g.fill(); g.fillStyle = '#fff'; g.fillText(text, 540, 334); g.restore(); }; }
function background(){ g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = BG; g.fillRect(0, 0, W, H); g.fillStyle = 'rgba(27,27,31,.05)'; for (let y = 40; y < H; y += 80) for (let x = 40; x < W; x += 80){ g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); } }
// 最後の板: lines = [[文字, 大きさ, 太さ, 色, フォント], ...] を上から。url は橙の帯。ばねで出てゆっくり寄る
function endBoard(t, t0, lines, url, boardH = 700){
  const lt = t - t0; if (lt <= 0) return; const sc = .97 * spring(lt) * (1 + .012 * Math.max(0, lt - .45));
  g.save(); g.fillStyle = `rgba(242,237,226,${.6 * clamp(lt / .3)})`; g.fillRect(0, 0, W, H); g.restore();
  g.save(); g.translate(540, 900); g.scale(sc, sc); const top = -boardH / 2;
  g.fillStyle = 'rgba(27,27,31,.14)'; rr(-410 + 10, top + 16, 820, boardH, 44); g.fill(); g.fillStyle = '#fff'; rr(-410, top, 820, boardH, 44); g.fill(); g.lineWidth = 6; g.strokeStyle = INK; g.stroke();
  g.textBaseline = 'middle'; g.textAlign = 'left'; g.font = `800 60px ${FL}`; const sp = .10 * 60, wA = g.measureText('CHARA').width + sp * 5, wB = g.measureText('MARL').width + sp * 3;
  const spaced = (txt, x, col) => { g.fillStyle = col; for (const ch of txt){ g.fillText(ch, x, top + 80); x += g.measureText(ch).width + sp; } return x; };
  spaced('MARL', spaced('CHARA', -(wA + wB) / 2, OR), PU);
  g.textAlign = 'center'; let y = top + 150;
  for (const [s, size, wt, col, font] of lines){ y += size * .62; fitText(s, 0, y, size, wt, col, 720, font || F); y += size * .62 + 14; }
  g.fillStyle = OR; rr(-320, top + boardH - 130, 640, 96, 48); g.fill(); g.textAlign = 'center'; fitText(url, 0, top + boardH - 82, 46, 800, '#fff', 600, FL);
  g.textBaseline = 'alphabetic'; g.restore();
}
// 画像の読み込み(goods.json と assets/*.png)
const IM = {}; let GOODS = { keyrings: [], pins: [] };
async function loadGoods(extra = []){
  GOODS = await (await fetch('assets/goods.json')).json();
  const files = [...GOODS.keyrings, ...GOODS.pins].map(x => x.img).concat(extra);
  await Promise.all(files.map(f => new Promise(res => { const im = new Image(); im.onload = () => { IM[f] = im; res(); }; im.onerror = res; im.src = f.startsWith('/') ? f : 'assets/' + f; })));
  await document.fonts.load('900 88px "M PLUS Rounded 1c"'); await document.fonts.load('800 40px "M PLUS Rounded 1c"');
}
// 吊るしたアクキー1本: (x, railY) の丸カンから、高さ h で描く。落ちてきて掛かり、振り子で揺れる
function hangKey(item, x, railY, h, t0, t, kicks = []){
  const im = IM[item.img]; const drop = spring(t - t0); if (!im || drop <= 0) return;
  const land = t - (t0 + .3), dir = (Math.round(x) % 2 ? -1 : 1);
  let ang = land > 0 ? .22 * dir * Math.exp(-2.4 * land) * Math.sin(5.6 * land) : 0;
  for (const k of kicks){ const d = t - k; if (d > 0) ang += .09 * dir * Math.exp(-3 * d) * Math.sin(8 * d); }
  ang += .016 * Math.sin(1.3 * t + x * .01);   // 止めない
  const s = h / im.height, w = im.width * s;
  g.save(); g.translate(x, railY - (1 - drop) * 900); g.rotate(ang);
  g.drawImage(im, -w / 2, -6, w, h); g.restore();
}
function railBar(y, x0, x1, t0, t){ const a = spring(t - t0); if (a <= 0) return; g.save(); g.globalAlpha = clamp(a * 1.6); g.fillStyle = INK; rr(x0, y - 7, (x1 - x0) * a, 14, 7); g.fill(); g.restore(); }
// スマホ: (cx, cy) に w×h で描く。screen(t, w, h) で画面の中身を描く(原点は画面の中心)
function phoneAt(cx, cy, w, h, ang, screen, t){
  g.save(); g.translate(cx, cy); g.rotate(ang);
  g.fillStyle = 'rgba(27,27,31,.18)'; rr(-w/2 + 8, -h/2 + 12, w, h, 42); g.fill();
  g.fillStyle = INK; rr(-w/2, -h/2, w, h, 42); g.fill();
  g.fillStyle = BG; rr(-w/2 + 14, -h/2 + 14, w - 28, h - 28, 30); g.fill();
  g.save(); rr(-w/2 + 14, -h/2 + 14, w - 28, h - 28, 30); g.clip(); if (screen) screen(t, w, h); g.restore();
  g.restore();
}
// かざしたときの電波 ))) (橙の線だけ)
function nfcWaves(x, y, t, t0){ const wt = t - t0; if (wt <= 0 || wt > .8) return; for (let j = 0; j < 3; j++){ const u = clamp((wt - j * .13) / .45); if (u <= 0 || u >= 1) continue; g.save(); g.globalAlpha = 1 - u; g.strokeStyle = OR; g.lineWidth = 8; g.lineCap = 'round'; g.beginPath(); g.arc(x, y, 40 + 80 * u, Math.PI * 1.15, Math.PI * 1.85); g.stroke(); g.restore(); } }
// タップの輪
function tapRing(x, y, t, t0){ const u = (t - t0) / .45; if (u <= 0 || u >= 1) return; g.save(); g.globalAlpha = 1 - u; g.strokeStyle = OR; g.lineWidth = 8 * (1 - u) + 2; g.beginPath(); g.arc(x, y, 22 + 70 * u, 0, 7); g.stroke(); g.restore(); }
