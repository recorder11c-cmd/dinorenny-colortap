// reel.html を1tickずつ進めて 30fps のJPGに書き出す。使い方: node capture_reel.js <秒> <出力dir>
// 静止画だけ先に出す: node capture_reel.js <秒> <出力dir> --stills 0.5,2,3.6,4.4,6.5
//   → <出力dir>/still_<秒>.png(原寸) と contact_sheet.png(IGの文字が隠れる帯つき)。講評は ../STILLS_REVIEW.md
// 文言・カードの大きさを変える: --cfg <json>（reel.html の CFG を上書き。文字の中の {N}=作品数 {A}=作家の組数 は cards.json から入る）
// 別の作り(作品で数字を作る mosaic.html)を撮る: --page mosaic.html
// 実行は tools/reel (playwright の node_modules があるところ) から: node /path/capture_reel.js 7 /path/frames
const path = require('path');
const { chromium } = require(path.join('/Users/KCL/dinorenny-colortap/tools/reel/node_modules/playwright'));
const fs = require('fs'); const http = require('http');
// mosaic.html だけが持っている確認(絵の無いカード・数字からあふれたぶん・終わりと始まりが同じ絵か)
async function extra(page){ const r = await page.evaluate(() => window.REEL.loopDiff ? { loop: window.REEL.loopDiff(), extra: window.REEL.extra, noImage: window.REEL.noImage, font: window.REEL.fontOK, tw: window.REEL.textWidths() } : null); if (r) console.log('フォント', JSON.stringify(r.font), '｜文字の幅', r.tw.map(Math.round).join(','), '｜','数字のますからあふれたカード', r.extra, '｜絵の無いカード', r.noImage.length, '｜終わりと始まりの差(画素の数・最大)', r.loop.pixels, r.loop.max); }
(async () => {
  const secs = +(process.argv[2] || 7), out = process.argv[3] || 'frames'; fs.mkdirSync(out, { recursive:true });
  const si = process.argv.indexOf('--stills');
  const stills = si > 0 ? process.argv[si + 1].split(',').map(Number).sort((a, b) => a - b) : null;
  const root = __dirname;
  // 簡易静的サーバー(fetch('cards.json') が file:// だと動かないため)
  const mime = { '.html':'text/html', '.json':'application/json', '.jpg':'image/jpeg', '.png':'image/png' };
  // /__out/<名前> は出力dirのファイル(コンタクトシート用)
  const srv = http.createServer((req, res) => { const u = decodeURIComponent(req.url.split('?')[0]); const p = u.startsWith('/__out/') ? path.join(out, path.basename(u)) : path.join(root, u); fs.readFile(p, (e, d) => { if (e){ res.writeHead(404); return res.end(); } res.writeHead(200, { 'Content-Type': mime[path.extname(p)] || 'application/octet-stream' }); res.end(d); }); }).listen(0);
  const port = srv.address().port;
  const browser = await chromium.launch({ channel:'chrome' }); const page = await browser.newPage({ viewport:{ width:1080, height:1920 }, deviceScaleFactor:1 });
  page.on('pageerror', e => console.log('pageerror', e.message));
  const ci = process.argv.indexOf('--cfg');
  if (ci > 0){
    const cards = JSON.parse(fs.readFileSync(path.join(root, 'cards.json'), 'utf8')), N = cards.length, A = new Set(cards.map(c => c.artist)).size;
    const cfg = JSON.parse(fs.readFileSync(process.argv[ci + 1], 'utf8'));
    for (const k of Object.keys(cfg)) if (typeof cfg[k] === 'string') cfg[k] = cfg[k].replace(/\{N\}/g, N).replace(/\{A\}/g, A);
    await page.addInitScript(c => { window.REEL_CFG = c; }, cfg); console.log('cfg', JSON.stringify(cfg), 'N', N, 'A', A);
  }
  const pi = process.argv.indexOf('--page'), pageName = pi > 0 ? process.argv[pi + 1] : 'reel.html';
  await page.goto(`http://127.0.0.1:${port}/${pageName}`, { waitUntil:'networkidle' });
  await page.waitForFunction(() => window.REEL_READY === true, null, { timeout:60000 });
  if (stills){
    // 物理演算は途中から始められないので、頭から進めて指定の秒で止まった絵を取る
    const last = Math.min(secs, stills[stills.length - 1]); let k = 0;
    for (let f = 1; f <= Math.round(last * 60) && k < stills.length; f++){
      await page.evaluate(() => { window.REEL.tick(); });
      while (k < stills.length && f >= Math.round(stills[k] * 60)){
        const b64 = await page.evaluate(() => { window.REEL.draw(); return document.getElementById('cv').toDataURL('image/png'); });
        fs.writeFileSync(`${out}/still_${stills[k].toFixed(2)}s.png`, Buffer.from(b64.split(',')[1], 'base64')); k++;
      }
    }
    // コンタクトシート: 1枚 360×640。上250px・下420px・右120px はIGのUI(アカウント名・キャプション・ボタン)と重なる目安
    const files = stills.map(s => `still_${s.toFixed(2)}s.png`);
    const sheet = await page.evaluate(async ({ files, stills }) => {
      const w = 360, h = 640, k = w / 1080, lab = 56, c = document.createElement('canvas'); c.width = w * files.length; c.height = h + lab; const x = c.getContext('2d');
      x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height);
      for (let i = 0; i < files.length; i++){
        const im = new Image(); im.src = `/__out/${files[i]}`; await im.decode(); x.drawImage(im, i * w, 0, w, h);
        x.fillStyle = 'rgba(255,0,80,.22)'; x.fillRect(i * w, 0, w, 250 * k); x.fillRect(i * w, h - 420 * k, w, 420 * k); x.fillRect(i * w + w - 120 * k, 0, 120 * k, h);
        x.strokeStyle = '#fff'; x.lineWidth = 2; x.strokeRect(i * w, 0, w, h);
        x.fillStyle = '#1B1B1F'; x.font = '700 28px sans-serif'; x.textAlign = 'center'; x.fillText(`${stills[i].toFixed(2)}s`, i * w + w / 2, h + 38);
      }
      return c.toDataURL('image/png');
    }, { files, stills });
    fs.writeFileSync(`${out}/contact_sheet.png`, Buffer.from(sheet.split(',')[1], 'base64'));
    const st = await page.evaluate(() => ({ n: window.REEL.n, total: window.REEL.total, unseen: window.REEL.unseen, tw: window.REEL.textWidths(), info: window.REEL.unseenInfo, cam: window.REEL.cam }));
    await extra(page);
    if (st.info.length) console.log('映らなかったカード(出た秒・画面での高さ・横)', JSON.stringify(st.info), 'cam', st.cam);
    console.log('stills', files.length, '→', out, '｜出たカード', st.n, '/', st.total, '｜一度も映らなかった', st.unseen.length, '｜文字の幅', st.tw.map(Math.round).join(','), '(板の幅 940)'); await browser.close(); srv.close(); return;
  }
  let saved = 0;
  for (let f = 0; f < secs * 60; f++){
    await page.evaluate(() => { window.REEL.tick(); window.REEL.draw(); });
    if (f % 2 === 0){ const b64 = await page.evaluate(() => document.getElementById('cv').toDataURL('image/jpeg', .93)); fs.writeFileSync(`${out}/f_${String(saved).padStart(4,'0')}.jpg`, Buffer.from(b64.split(',')[1], 'base64')); saved++; }
  }
  const st = await page.evaluate(() => ({ n: window.REEL.n, total: window.REEL.total, unseen: window.REEL.unseen }));
  await extra(page);
  console.log('saved', saved, '｜出たカード', st.n, '/', st.total, '｜一度も映らなかった', st.unseen.length, st.unseen.join(' ')); await browser.close(); srv.close();
})();
