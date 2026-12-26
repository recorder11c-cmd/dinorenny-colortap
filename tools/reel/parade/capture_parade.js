// TAP PARADE（charamarl.com/meguri/）を、スマホの縦長の画面でタップして撮る（X の PR 動画用・1080×1920・30コマ/秒）。
//   node capture_parade.js [出力dir=frames] [1拍の秒=0.32]
// ・本番のページを ?internal=1（GA に数えない）で開く。書き込みの通信（/api/out・/api/n・GET 以外）は止める。止めた数は最後に出す。
// ・1人目は DinoRenny（?s=dinorenny）。ほかの作家さんの絵が長く映り続けないようにするため。
// ・1コマずつ進めて撮る（60コマ/秒で進め、2コマに1枚を保存）。タイマー・紙ふぶき・CSS の動きも、コマに合わせて進める。
// ・タップはジングルベルのリズム（44回）＋さいごの1回。タップした時刻は events.json に書く（音は compose_parade.py が同じ時刻で作る）。
// ・絵は切らない・加工しない（画面をそのまま撮るだけ）。
const { chromium } = require('/Users/KCL/dinorenny-colortap/tools/reel/node_modules/playwright');
const fs = require('fs'), path = require('path');
const OUT = path.resolve(process.argv[2] || path.join(__dirname, 'frames')), Q = +(process.argv[3] || 0.32);
const W = 432, H = 768, DSF = 2.5, LEAD = 2.25, TAIL = 2.75, DT = 1000 / 60;
// 1タップ1音。数字は拍の長さ（ミミミー ミミミー ミソドレミー／ファファファファ ファミミミ ミレレミ レーソー）。2回めは「ミ」まで
const HALF_A = [1,1,2, 1,1,2, 1,1,1.5,.5, 4, 1,1,1.5,.5, 1,1,1,1, 1,1,1,1, 2,2];
const HALF_B = [1,1,2, 1,1,2, 1,1,1.5,.5, 4, 1,1,1.5,.5, 1,1,1,1];

function install(){
  const RI = window.setInterval.bind(window), RC = window.clearInterval.bind(window);
  let frozen = false; try{ frozen = sessionStorage.getItem('__frz') === '1'; }catch(_){}
  const T = window.__T = { now: 0, q: [], raf: [], id: 1, frozen };
  window.__taps = [];
  if (frozen){
    performance.now = () => T.now;
    window.requestAnimationFrame = fn => { const id = T.id++; T.raf.push({ id, fn }); return id; };
    window.cancelAnimationFrame = id => { T.raf = T.raf.filter(x => x.id !== id); };
    window.setTimeout = (fn, ms) => { const id = T.id++; T.q.push({ id, at: T.now + (ms || 0), fn }); return id; };
    window.clearTimeout = id => { T.q = T.q.filter(x => x.id !== id); };
    try{ navigator.vibrate = () => false; }catch(_){}
  }
  document.addEventListener('pointerdown', () => window.__taps.push(T.now), true);
  const iv = RI(() => { const t = document.getElementById('title'); if (t && t.classList.contains('go')){ window.__ready = 1; RC(iv); } }, 4);
  const anim = new WeakMap();
  window.__step = dt => {
    T.now += dt;
    const due = T.q.filter(x => x.at <= T.now); T.q = T.q.filter(x => x.at > T.now); due.forEach(x => { try{ x.fn(); }catch(e){ console.log('timer', e.message); } });
    const r = T.raf; T.raf = []; r.forEach(x => { try{ x.fn(T.now); }catch(e){ console.log('raf', e.message); } });
    document.getAnimations().forEach(a => { if (!anim.has(a)){ anim.set(a, 0); a.pause(); } const t = anim.get(a) + dt; anim.set(a, t); try{ a.currentTime = t; }catch(_){} });
    return T.now;
  };
}

(async () => {
  fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ channel: 'chrome' });
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: DSF, hasTouch: true, isMobile: true, locale: 'ja-JP' });
  const stopped = [];
  await ctx.route('**/api/**', route => { const rq = route.request(); if (rq.method() !== 'GET' || /\/api\/(out|n)\b/.test(rq.url())){ stopped.push(rq.method() + ' ' + rq.url()); return route.abort(); } return route.continue(); });
  await ctx.addInitScript(install);
  const page = await ctx.newPage(); const errs = []; page.on('pageerror', e => errs.push(String(e))); page.on('console', m => { if (/^(timer|raf) /.test(m.text())) errs.push(m.text()); });
  const URL = 'https://charamarl.com/meguri/?s=dinorenny&internal=1';
  await page.goto(URL, { waitUntil: 'networkidle' });
  // 1回目（ふつうに開く）：並びを読んで、絵をぜんぶ先に読みこんでおく（撮るときに絵が遅れて出ないように）
  const pre = await page.evaluate(async () => {
    const st = JSON.parse(sessionStorage.getItem('cm_meguri_v1') || 'null'); if (!st) return { n: 0 };
    const g = await (await fetch('/api/gallery')).json(); const by = {}; g.list.forEach(w => { by[w.id] = w; });
    let ok = 0, ng = 0; const names = [];
    await Promise.all(st.ids.map(id => new Promise(res => { const w = by[id]; names.push(w.artist); const im = new Image(); im.onload = () => { ok++; res(); }; im.onerror = () => { ng++; res(); }; im.src = '/_vercel/image?url=' + encodeURIComponent(w.img) + '&w=640&q=75'; })));
    sessionStorage.setItem('__frz', '1');
    return { n: st.ids.length, ok, ng, names, ids: st.ids };
  });
  console.log('作家', pre.n, '／先読み できた', pre.ok, '失敗', pre.ng);
  if (!pre.n || pre.ng){ console.log('⚠️ 先読みに失敗。やめます'); await browser.close(); process.exit(1); }
  // 2回目：開き直す（並びは同じ・1人目から）。時計を止めて、1コマずつ進める
  await page.reload({ waitUntil: 'domcontentloaded' });
  for (let w = 0; ; w++){ if (await page.evaluate(() => window.__ready === 1).catch(() => false)) break; if (w > 200){ console.log('⚠️ 題字が出ない。やめます', errs); await browser.close(); process.exit(1); } await new Promise(r => setTimeout(r, 100)); }   // ページの中の時計は止めてあるので、こちら側で待つ
  const first = await page.evaluate(() => ({ frozen: window.__T.frozen, n: document.getElementById('n').textContent, total: +document.getElementById('total').textContent, by: document.querySelector('.card:last-child .by').textContent }));
  console.log('はじまり', JSON.stringify(first));
  const beats = HALF_A.concat(HALF_B), times = []; let t = LEAD * 1000;
  for (let k = 0; k < first.total - 1; k++){ times.push(t); t += beats[k % beats.length] * Q * 1000; }
  times.push(t);                                                            // さいごの1回（コンプリート）
  const endAt = t + TAIL * 1000, steps = Math.round(endAt / DT);
  let seed = 7; const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
  let k = 0, saved = 0, now = 0; const t0 = Date.now();
  for (let f = 0; f < steps; f++){
    while (k < times.length && times[k] <= now + DT / 2){ await page.touchscreen.tap(Math.round(W / 2 + (rnd() - .5) * 230), Math.round(H * .56 + (rnd() - .5) * 200)); k++; }
    now = await page.evaluate(dt => window.__step(dt), DT);
    if (f % 2 === 1){ await page.screenshot({ path: path.join(OUT, 'f_' + String(saved).padStart(4, '0') + '.jpg'), type: 'jpeg', quality: 94 }); saved++; }
    if (f % 240 === 0) console.log('  ', (now / 1000).toFixed(1), '秒 /', (endAt / 1000).toFixed(1), '（', Math.round((Date.now() - t0) / 1000), '秒かかった）');
  }
  const fin = await page.evaluate(() => ({ fin: !document.getElementById('fin').hidden, n: document.getElementById('n').textContent, taps: window.__taps.slice(), finText: document.getElementById('fin').innerText.replace(/\s+/g, ' ') }));
  await browser.close();
  const ev = { fps: 30, q: Q, frames: saved, secs: +(saved / 30).toFixed(2), taps: fin.taps.map(x => +(x / 1000).toFixed(3)), artists: pre.names, ids: pre.ids, url: URL };
  fs.writeFileSync(path.join(OUT, '..', 'events.json'), JSON.stringify(ev, null, 1));
  console.log('書き出し', saved, 'コマ', ev.secs, '秒');
  console.log('タップ', fin.taps.length, '／さいごの数', fin.n, '／コンプリートの板', fin.fin, fin.finText, '／エラー', errs.length, errs.slice(0, 3), '／止めた書き込み', stopped.length, stopped.slice(0, 3));
})();
