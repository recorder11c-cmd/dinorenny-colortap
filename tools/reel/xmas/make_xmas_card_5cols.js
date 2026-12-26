// 「市場のクリスマス」の1枚。クリスマスの絵を並べて、まわりを飾る。公式X用＝1600×900／Instagram用＝1080×1350
//   node make_xmas_card.js <出力.jpg> [題] [幅x高さ]
// 並べる絵は works.json（[{ "id": "g…" }, …]）。題と作家名・絵は、サイトの公開一覧（/api/gallery）から取る。
// 絵そのものには手を入れない（縮めて白い台紙に置くだけ。切らない・回さない・色を変えない・上に飾りを重ねない）。
const { chromium } = require('../node_modules/playwright');
const fs = require('fs'), path = require('path');
const OUT = process.argv[2] || path.join(__dirname, 'out', 'xmas.jpg');
const HEAD = process.argv[3] || '市場のクリスマス';
const [W, H] = (process.argv[4] || '1600x900').split('x').map(Number);
const TALL = H > W, SX = W / 1600, SY = H / 900;
const FONT = fs.readFileSync(path.join(__dirname, '..', 'mplus700.ttf')).toString('base64');
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
// いつも同じ並びになる乱数（作り直しても雪の位置が変わらない）
let seed = 20261225; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;

(async () => {
  const ids = JSON.parse(fs.readFileSync(path.join(__dirname, 'works.json'), 'utf8')).map(w => w.id);
  const list = (await (await fetch('https://charamarl.com/api/gallery', { headers: { 'User-Agent': 'Mozilla/5.0' } })).json()).list;
  const works = ids.map(id => { const w = list.find(x => x.id === id); if (!w) throw new Error('公開一覧にありません: ' + id); return w; });
  const n = works.length, cols = TALL ? (n <= 6 ? Math.min(n, 2) : 3) : (n <= 4 ? n : Math.ceil(n / 2))   /* 縦長で7点より多いときは3列(2列だと絵が小さくなる) */, rows = Math.ceil(n / cols);
  const gap = TALL ? 28 : (cols >= 4 ? 30 : 45), rgap = TALL ? 28 : 22, areaW = W - (TALL ? 64 : 100), areaH = H - 188 - 72;
  const cw = Math.floor((areaW - (cols - 1) * gap) / cols), chh = Math.floor((areaH - (rows - 1) * rgap) / rows);
  const big = TALL ? rows <= 2 : rows === 1;
  const capH = big ? 92 : 62, pad = big ? 18 : 12, fs1 = big ? (cols >= 4 ? 25 : 30) : (cols >= 5 ? 17 : 21), fs2 = big ? 21 : 15;
  // 雪（絵の台紙より後ろ）
  let snow = '';
  for (let i = 0; i < 150; i++) { const r = 1.5 + rnd() * 4.5; snow += `<circle cx="${(rnd() * W).toFixed(1)}" cy="${(rnd() * H).toFixed(1)}" r="${r.toFixed(1)}" fill="#fff" opacity="${(0.18 + rnd() * 0.5).toFixed(2)}"/>`; }
  // きらめき（四つ角の星）
  const star = (x, y, s, c) => `<path d="M${x} ${y - s} Q${x} ${y} ${x + s} ${y} Q${x} ${y} ${x} ${y + s} Q${x} ${y} ${x - s} ${y} Q${x} ${y} ${x} ${y - s}Z" fill="${c}"/>`;
  const stars = [[92, 150, 20], [1512, 142, 24], [398, 118, 12], [1214, 112, 13], [36, 520, 13], [1568, 470, 14]].map(([x, y, s]) => star(Math.round(x * SX), TALL && y < 200 ? y + 60 : Math.round(y * SY), s, '#ffd76a')).join('');
  // 電球のひも（上のふち）
  const COL = ['#ff4d4d', '#ffd23f', '#ff8a00', '#ffffff', '#a855f7', '#39d98a'];
  let wire = 'M-20 18', bulbs = '', k = 0;
  for (let x0 = -20; x0 < W; x0 += 200) {
    wire += ` Q${x0 + 100} 58 ${x0 + 200} 18`;
    for (const t of [0.2, 0.4, 0.6, 0.8]) { const x = x0 + 200 * t, y = 18 + 2 * t * (1 - t) * 40, c = COL[k++ % COL.length];
      bulbs += `<circle cx="${x}" cy="${y + 15}" r="22" fill="${c}" opacity=".22"/><rect x="${x - 5}" y="${y - 2}" width="10" height="9" rx="2" fill="#123"/><ellipse cx="${x}" cy="${y + 17}" rx="9.5" ry="13" fill="${c}"/><ellipse cx="${x - 3}" cy="${y + 12}" rx="2.6" ry="4" fill="#fff" opacity=".7"/>`; }
  }
  // 雪の地面（下のふち）
  const gx = v => Math.round(v * SX), gy = v => H - (900 - v);
  const ground = `<path d="M0 ${H} L0 ${gy(862)} Q${gx(200)} ${gy(826)} ${gx(420)} ${gy(856)} T${gx(860)} ${gy(850)} T${gx(1260)} ${gy(858)} T${W} ${gy(838)} L${W} ${H}Z" fill="#fff"/><path d="M0 ${H} L0 ${gy(880)} Q${gx(260)} ${gy(852)} ${gx(560)} ${gy(876)} T${gx(1100)} ${gy(872)} T${W} ${gy(866)} L${W} ${H}Z" fill="#eaf4ff"/>`;
  const cards = works.map(w => `<div class="card"><div class="art"><img src="${esc(w.img.startsWith('http') ? w.img : 'https://charamarl.com/' + w.img.replace(/^\//, ''))}"></div><div class="cap"><b>${esc(w.title)}</b><span>${esc(w.artist)}</span></div></div>`).join('');
  const html = `<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:MP;src:url(data:font/ttf;base64,${FONT});font-weight:700}
*{box-sizing:border-box;margin:0;padding:0}
body{width:${W}px;height:${H}px;overflow:hidden;font-family:MP,sans-serif;font-weight:700;background:radial-gradient(ellipse at 50% 38%,#1c7a52 0%,#0f5a3c 48%,#0a3f2b 100%);position:relative}
svg.bg,svg.fg{position:absolute;left:0;top:0}
.head{position:absolute;left:50%;top:80px;transform:translateX(-50%);background:#fff;border:5px solid #ffd76a;border-radius:999px;padding:6px 40px 10px;white-space:nowrap;box-shadow:0 8px 0 rgba(0,0,0,.22);display:flex;align-items:baseline;gap:20px}
${TALL ? '.head{padding:6px 30px 10px;gap:16px}.logo{font-size:44px!important}.head span{font-size:28px!important}' : ''}
.logo{font-size:50px;letter-spacing:.01em;line-height:1.1}.logo b{color:#ff8a00}.logo em{color:#a855f7;font-style:normal}
.head span{font-size:31px;color:#c62b33}
.grid{position:absolute;left:${(W - areaW) / 2}px;top:188px;width:${areaW}px;height:${areaH}px;display:flex;flex-wrap:wrap;justify-content:center;align-content:center;gap:${rgap}px ${gap}px}
.card{width:${cw}px;height:${chh}px}
.card{background:#fff;border-radius:22px;padding:${pad}px ${pad}px 0;box-shadow:0 12px 0 rgba(0,0,0,.25),0 0 0 5px #c62b33;display:flex;flex-direction:column}
.art{flex:1;min-height:0;display:flex;align-items:center;justify-content:center}
.art img{max-width:100%;max-height:100%;display:block}
.cap{height:${capH}px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;line-height:1.25}
.cap b{font-size:${fs1}px;color:#111;white-space:nowrap}.cap span{font-size:${fs2}px;color:#667}
</style><body>
<svg class="bg" width="${W}" height="${H}">${snow}${stars}${ground}</svg>
<div class="grid">${cards}</div>
<div class="head"><div class="logo"><b>CHARA</b><em>MARL</em></div><span>${esc(HEAD)}</span></div>
<svg class="fg" width="${W}" height="90"><path d="${wire}" fill="none" stroke="#0b2a1e" stroke-width="4"/>${bulbs}</svg>
</body>`;
  const browser = await chromium.launch({ channel: 'chrome' });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.setContent(html, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const info = await page.evaluate(() => [...document.querySelectorAll('.card')].map(c => { const i = c.querySelector('img'), r = i.getBoundingClientRect(), b = c.querySelector('b'); return { t: b.textContent, nat: i.naturalWidth + 'x' + i.naturalHeight, shown: Math.round(r.width) + 'x' + Math.round(r.height), ratioOk: Math.abs(r.width / r.height - i.naturalWidth / i.naturalHeight) < 0.01, capFits: b.scrollWidth <= c.clientWidth }; }));
  console.log(JSON.stringify(info));
  if (info.some(x => x.nat === '0x0' || !x.ratioOk || !x.capFits)) throw new Error('絵が出ていない／形が変わっている／題がはみ出している');
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  await page.screenshot({ path: OUT, type: 'jpeg', quality: 93 });
  await browser.close(); console.log('ok', OUT);
})().catch(e => { console.error(e); process.exit(1); });
