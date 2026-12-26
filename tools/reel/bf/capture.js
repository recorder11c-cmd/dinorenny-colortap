// reel.html の draw(t) を 30fps で呼んで JPG に書き出す。使い方: node recruit/capture.js <出力dir>
// 静止画だけ先に出す: node recruit/capture.js <出力dir> --stills 0,0.5,3.5,7.6,12.4 → still_<秒>.png と contact_sheet.png(講評は ../STILLS_REVIEW.md)
// 別のリール: --page goods/reel.html (draw(t) と REEL.total を持つページなら何でも撮れる)
const path = require('path');
const { chromium } = require(path.join(__dirname, '../node_modules/playwright'));
const fs = require('fs'); const http = require('http');
(async () => {
  const out = process.argv[2] || 'frames'; fs.mkdirSync(out, { recursive:true });
  const si = process.argv.indexOf('--stills'), stills = si > 0 ? process.argv[si + 1].split(',').map(Number) : null;
  const pi = process.argv.indexOf('--page'), pageRel = pi > 0 ? process.argv[pi + 1] : 'bf/reel.html';
  const browser = await chromium.launch(process.env.REEL_CHANNEL ? { channel: process.env.REEL_CHANNEL } : {}); const page = await browser.newPage({ viewport:{ width:1080, height:1920 }, deviceScaleFactor:1 });
  page.on('pageerror', e => console.log('pageerror', e.message));
  // 簡易静的サーバー(file:// の画像を canvas に描くと書き出せないため)。リポジトリを根にして /art/colors や ../gallery/img を読めるようにする
  const root = path.join(__dirname, '../../..'), mime = { '.html':'text/html', '.json':'application/json', '.jpg':'image/jpeg', '.png':'image/png' };
  const srv = http.createServer((req, res) => { const p = path.join(root, decodeURIComponent(req.url.split('?')[0])); if (!p.startsWith(root)){ res.writeHead(403); return res.end(); } fs.readFile(p, (e, d) => { if (e){ res.writeHead(404); return res.end(); } res.writeHead(200, { 'Content-Type': mime[path.extname(p)] || 'application/octet-stream' }); res.end(d); }); }).listen(0);
  await page.goto(`http://127.0.0.1:${srv.address().port}/tools/reel/${pageRel}`, { waitUntil:'networkidle' });
  await page.waitForFunction(() => window.REEL_READY === true, null, { timeout:60000 });
  const shot = async (t, type) => Buffer.from((await page.evaluate(([t, type]) => { window.REEL.draw(t); return document.getElementById('cv').toDataURL(type, .93); }, [t, type])).split(',')[1], 'base64');
  if (stills){
    const files = [];
    for (const t of stills){ const f = `still_${t.toFixed(2)}s.png`; fs.writeFileSync(path.join(out, f), await shot(t, 'image/png')); files.push(path.resolve(out, f)); }
    // コンタクトシート: 1枚 360×640。上250px・下420px・右120px はIGのUIと重なる目安
    const sheet = await page.evaluate(async ({ imgs, stills }) => {
      const w = 360, h = 640, k = w / 1080, c = document.createElement('canvas'); c.width = w * imgs.length; c.height = h + 56; const x = c.getContext('2d');
      x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height);
      for (let i = 0; i < imgs.length; i++){
        const im = new Image(); im.src = imgs[i]; await im.decode(); x.drawImage(im, i * w, 0, w, h);
        x.fillStyle = 'rgba(255,0,80,.22)'; x.fillRect(i * w, 0, w, 250 * k); x.fillRect(i * w, h - 420 * k, w, 420 * k); x.fillRect(i * w + w - 120 * k, 0, 120 * k, h);
        x.strokeStyle = '#fff'; x.lineWidth = 2; x.strokeRect(i * w, 0, w, h);
        x.fillStyle = '#1B1B1F'; x.font = '700 28px sans-serif'; x.textAlign = 'center'; x.fillText(`${stills[i].toFixed(2)}s`, i * w + w / 2, h + 38);
      }
      return c.toDataURL('image/png');
    }, { imgs: files.map(f => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64')), stills });
    fs.writeFileSync(path.join(out, 'contact_sheet.png'), Buffer.from(sheet.split(',')[1], 'base64'));
    console.log('stills', files.length, '→', out); await browser.close(); srv.close(); return;
  }
  const total = await page.evaluate(() => window.REEL.total); let n = 0;
  for (let f = 0; f < Math.round(total * 30); f++){ fs.writeFileSync(path.join(out, `f_${String(n).padStart(4, '0')}.jpg`), await shot(f / 30, 'image/jpeg')); n++; }
  console.log('saved', n, 'sec', n / 30); await browser.close(); srv.close();
})();
