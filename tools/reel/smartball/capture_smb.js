// ピンズスマートボールを1コマずつ進めて撮る（60コマ/秒で進め、2コマに1枚を保存 → 30fps・等速）。
//   node capture_smb.js scan [種の数=40]           … 撮らずに回して、見どころの多い回をさがす（結果は scan.json）
//        1回ごとにページを開き直す（盤の状態が前の回から残ると、撮るときに同じ回にならないため）
//   node capture_smb.js rec <キャラ> <種> [最長秒=16] … frames/s_0000.jpg … と events.json を書き出す
// ・手元の charamarl フォルダをこの道具が自分で配る。本番のサイトは開かない。
// ・/api/ への通信は全部止める（ゾロ目のクーポンを本当に発行させないため）。止めた数は最後に出す。
// ・乱数は種で決める（同じ種なら同じ回になる）。タイマーとアニメーションも、コマに合わせて進める。
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = '/Users/KCL/charamarl';
const TYPES = { '.html':'text/html; charset=utf-8', '.js':'text/javascript', '.css':'text/css', '.png':'image/png', '.jpg':'image/jpeg', '.webp':'image/webp', '.json':'application/json', '.svg':'image/svg+xml' };
const CHARS = ['sue','mossun','putti','yurucrazy','danna','inkumo','mony','kg_kagechiyo','kg_kimi','kg_shigure','kg_promu','kg_muchiko'];

function serve(){
  return new Promise(res => {
    const srv = http.createServer((req, rs) => {
      let p = decodeURIComponent(req.url.split('?')[0]); if (p.endsWith('/')) p += 'index.html';
      const f = path.join(ROOT, path.normalize(p));
      if (!f.startsWith(ROOT + path.sep) || p.startsWith('/api/') || !fs.existsSync(f) || !fs.statSync(f).isFile()){ rs.writeHead(404); return rs.end(); }
      rs.writeHead(200, { 'Content-Type': TYPES[path.extname(f).toLowerCase()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(rs);
    }).listen(0, '127.0.0.1', () => res(srv));
  });
}

// ページの中に入れる道具（読み込みが終わったあとに入れる）
function install(){
  const mulberry = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const T = window.__T = { now:0, q:[], id:1, blocked:0 };
  window.requestAnimationFrame = () => 0;                       // ゲームの自走を止める（こちらで1コマずつ進める）
  window.setTimeout = (fn, ms) => { const id = T.id++; T.q.push({ id, at: T.now + (ms || 0), fn }); return id; };
  window.clearTimeout = id => { T.q = T.q.filter(x => x.id !== id); };
  try{ navigator.vibrate = () => false; }catch(_){}
  const anim = new WeakMap();
  window.__begin = (char, seed) => {
    T.sim = mulberry(seed); T.drawR = mulberry(seed ^ 0x9E3779B9); T.bot = mulberry(seed * 7 + 13);
    Math.random = T.sim; T.now = 0; T.q = []; T.f = 0; T.idle = 0; T.charge = 0; T.wait = 0; T.done = 0; T.ev = []; T.lastToast = ''; T.launches = 0; T.target = 1;
    SMB.start(char);
  };
  // 1コマ進める。draw=true なら描く。返り値は、そのコマの様子
  window.__step = (draw) => {
    const S = SMB.S; Math.random = T.sim; T.f++;
    // ---- 打つ人のかわり：玉が来たら長押しして（パワーがたまる）、はなす ----
    if (S.state === 'play' && S.ball && !S.launched){
      if (!S.charging){ T.wait++; if (T.wait >= 5){ S.charging = true; S.power = 0; T.target = T.bot() < .7 ? 1 : .78 + T.bot() * .2; } }
      else if (S.power >= T.target - 1e-9){ S.charging = false; SMB.launch(); T.launches++; T.wait = 0; }
    }
    // ---- 入ったあと：「つぎの玉」を押す（はずれ・ボーナスは、ゲームが自分で次へ進む） ----
    if (S.state === 'play' && !S.ball){
      T.idle++;
      const ending = S.tray.length >= 4 || S.balls <= 0;
      const auto = T.q.some(x => x.fn && x.fn.name === 'nextBall');
      if (ending) T.done++;                                  // 最後の玉のあとは「つぎ」を押さず、払い出しが流れるのを見せる
      else if (!auto && T.idle >= 36) document.getElementById('btnNext').click();
    } else T.idle = 0;
    SMB.tick();
    T.now += 1000 / 60;
    const due = T.q.filter(x => x.at <= T.now); T.q = T.q.filter(x => x.at > T.now); due.forEach(x => { try{ x.fn(); }catch(e){ console.log('timer', e.message); } });
    if (S.state !== 'play') T.done++;
    const toast = document.getElementById('toast').textContent;
    if (toast !== T.lastToast){ T.lastToast = toast; if (toast) T.ev.push({ f:T.f, toast }); }
    if (draw){
      Math.random = T.drawR; SMB.draw();
      document.getAnimations().forEach(a => { if (!anim.has(a)){ anim.set(a, 0); a.pause(); } const t = anim.get(a) + 1000 / 60; anim.set(a, t); try{ a.currentTime = t; }catch(_){} });
      Math.random = T.sim;
    }
    return { f:T.f, state:S.state, done:T.done, score:S.score, fever:S.fever, combo:S.combo, tray:S.tray.slice(), balls:S.balls, extra:S.extra.length, got:S.got.length, coupon:S.couponBusy ? 1 : 0, launches:T.launches };
  };
  // 撮らずに1回ぶん回して、見どころを数える
  window.__scan = (char, seed, maxF) => {
    window.__begin(char, seed);
    let feverF = 0, multiF = 0, firstHit = 0, lastGot = 0, quiet = 0, maxQuiet = 0, lastScore = 0, endF = 0, s;
    for (let i = 0; i < maxF; i++){
      s = window.__step(false);
      if (s.fever > 0) feverF++; if (s.extra > 0) multiF++;
      if (s.got > lastGot){ lastGot = s.got; if (!firstHit) firstHit = s.f; }
      if (s.score > lastScore){ lastScore = s.score; quiet = 0; } else { quiet++; if (quiet > maxQuiet) maxQuiet = quiet; }
      if (s.done >= 1 && !endF) endF = s.f;
      if (s.done >= 150) break;
    }
    const toasts = T.ev.map(e => e.toast);
    return { char, seed, endF, frames:s.f, score:s.score, tray:s.tray, got:s.got, launches:s.launches, feverF, multiF, firstHit, maxQuiet, zorome:toasts.filter(t => /ゾロ目/.test(t)).length, miss:toasts.filter(t => /はずれ/.test(t)).length, retry:toasts.filter(t => /もう一回/.test(t)).length, bonus:toasts.filter(t => /BONUS/.test(t)).length, combo:toasts.filter(t => /COMBO/.test(t)).length, state:s.state };
  };
}

(async () => {
  const mode = process.argv[2] || 'scan';
  const srv = await serve(); const base = `http://127.0.0.1:${srv.address().port}`;
  const browser = await chromium.launch(process.env.PW_CHANNEL ? { channel: process.env.PW_CHANNEL } : {});
  let blocked = 0; const blockedUrls = new Set(); const cache = new Map();
  // quick=true（さがすとき）：文字のフォントは読まない（動きには関係ない）。物理の部品は1度読んだものを使い回す
  const makePage = async (quick) => {
    const page = await browser.newPage({ viewport:{ width:480, height:846 }, deviceScaleFactor:2 });
    await page.route('**/*', async route => {
      const u = route.request().url();
      if (u.startsWith(base + '/') && !u.startsWith(base + '/api/')) return route.continue();
      if (/^https:\/\/cdnjs\.cloudflare\.com\/ajax\/libs\/matter-js\//.test(u)){
        if (!cache.has(u)){ const r = await route.fetch(); cache.set(u, { status:r.status(), headers:r.headers(), body:await r.body() }); }
        return route.fulfill(cache.get(u));
      }
      if (!quick && /^https:\/\/(fonts\.googleapis\.com|fonts\.gstatic\.com)\//.test(u)) return route.continue();
      if (!/fonts\.(googleapis|gstatic)\.com/.test(u)){ blocked++; blockedUrls.add(u.split('?')[0]); }
      return route.abort();
    });
    page.on('pageerror', e => console.log('pageerror', e.message));
    page.open = async () => {
      await page.goto(`${base}/smartball/?internal=1`, { waitUntil: quick ? 'domcontentloaded' : 'networkidle' });
      await page.waitForFunction(q => window.SMB && window.SMB.pockets.length > 0 && (q || (document.fonts && document.fonts.status === 'loaded')), quick);
      if (!quick) await page.waitForTimeout(400);
      await page.addStyleTag({ content:'#ovHit,#ovOver,#ovTitle,#hint{display:none!important}' });
      await page.evaluate(install);
      await page.waitForTimeout(150);   // ゲーム自身の描画の予約が1回ぶん残っている。それが済んでから始める（途中に割り込むと、別の回になる）
    };
    return page;
  };

  if (mode === 'scan'){
    const n = +(process.argv[3] || 40); const jobs = [], out = [];
    const from = +(process.argv[4] || 0);   // 何番めの種から（前にさがした分の続きをさがすとき）
    for (const c of CHARS) for (let s = from + 1; s <= from + n; s++) jobs.push([c, s * 101 + 7]);
    const worker = async () => {
      const page = await makePage(true);
      while (jobs.length){ const job = jobs.shift(); await page.open(); out.push(await page.evaluate(([c, seed]) => window.__scan(c, seed, 60 * 20), job)); if (out.length % 60 === 0){ process.stdout.write(out.length + ' '); } }
    };
    await Promise.all([1, 2, 3, 4, 5, 6, 7, 8].map(worker));
    fs.writeFileSync(path.join(__dirname, from ? `scan_${from}.json` : 'scan.json'), JSON.stringify(out));
    console.log('\nscanned', out.length);
  } else {
    const char = process.argv[3], seed = +process.argv[4], maxS = +(process.argv[5] || 16);
    const dir = path.join(__dirname, 'frames'); fs.rmSync(dir, { recursive:true, force:true }); fs.mkdirSync(dir, { recursive:true });
    const page = await makePage(false); await page.open();
    await page.evaluate(([c, s]) => window.__begin(c, s), [char, seed]);
    const log = []; let saved = 0;
    for (let f = 0; f < maxS * 60; f++){
      const shoot = f % 2 === 1;
      const st = await page.evaluate(d => window.__step(d), shoot);
      if (shoot){ await page.screenshot({ path: path.join(dir, `s_${String(saved).padStart(4, '0')}.jpg`), type:'jpeg', quality:93 }); log.push(st); saved++; }
      if (st.done >= +(process.env.TAIL || 150)) break;   // 最後の玉のあと、払い出しを見せるコマ数（60で1秒）
    }
    const ev = await page.evaluate(() => window.__T.ev);
    fs.writeFileSync(path.join(__dirname, 'events.json'), JSON.stringify({ char, seed, frames:saved, toasts:ev, log }));
    console.log('saved', saved, 'sec', (saved / 30).toFixed(1), 'score', log[log.length - 1].score, 'tray', log[log.length - 1].tray.join(','), 'toasts', ev.map(e => `${(e.f / 60).toFixed(1)}s:${e.toast}`).join(' | '));
  }
  console.log('止めた通信', blocked, [...blockedUrls].join(' '));
  await browser.close(); srv.close();
})();
