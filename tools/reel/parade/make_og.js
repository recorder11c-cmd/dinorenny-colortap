// TAP PARADE のリンクの見出し画像（1200×630）を作る → charamarl/img/og/tap_parade.jpg
//   node make_og.js
// ページと同じ色・字の形で、題字とロゴだけ。作家さんの絵は入れない（1点だけが主役にならないように）。
const { chromium } = require('/Users/KCL/dinorenny-colortap/tools/reel/node_modules/playwright');
const OUT = '/Users/KCL/charamarl/img/og/tap_parade.jpg';
const COL = ['#ff8a00', '#e0355b', '#a855f7', '#ffe14a', '#22c1ee', '#35d07f', '#ffffff'];
let seed = 20261217; const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
let bits = '';
for (let k = 0; k < 150; k++){
  const x = rnd() * 1200, y = rnd() * 630, w = 9 + rnd() * 13, h = 6 + rnd() * 9;
  if (x > 170 && x < 1030 && y > 170 && y < 470) continue;                    // 題字のまわりは空ける
  bits += `<i style="left:${x.toFixed(0)}px;top:${y.toFixed(0)}px;width:${w.toFixed(0)}px;height:${h.toFixed(0)}px;background:${COL[k % COL.length]};transform:rotate(${(rnd() * 180).toFixed(0)}deg)"></i>`;
}
const html = `<!DOCTYPE html><html lang="ja"><head><meta charset="UTF-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
body{width:1200px;height:630px;overflow:hidden;position:relative;font-family:'Hiragino Sans','Hiragino Kaku Gothic ProN',sans-serif;
  background:radial-gradient(circle at 50% 46%,hsl(28 100% 66%),hsl(322 92% 50%));}
#rays{position:absolute;left:50%;top:50%;width:2400px;height:2400px;margin:-1200px 0 0 -1200px;background:repeating-conic-gradient(from 4deg,rgba(255,255,255,.14) 0 9deg,transparent 9deg 18deg);}
i{position:absolute;display:block;border-radius:2px;}
.logo{position:absolute;left:50%;top:54px;transform:translateX(-50%);font-weight:900;font-size:34px;letter-spacing:.02em;background:#fff;border-radius:999px;padding:12px 28px;box-shadow:0 6px 0 rgba(0,0,0,.18);white-space:nowrap;}
.logo b{color:#ff8a00}.logo em{color:#a855f7;font-style:normal}
h1{position:absolute;left:0;right:0;top:214px;text-align:center;font-weight:900;font-size:132px;line-height:1;letter-spacing:.01em;color:#ffe14a;-webkit-text-stroke:7px #111;text-shadow:0 13px 0 #111;paint-order:stroke fill;white-space:nowrap;transform:rotate(-3deg);}
p{position:absolute;left:0;right:0;top:396px;text-align:center;font-weight:900;font-size:50px;letter-spacing:.04em;color:#fff;-webkit-text-stroke:2.5px #111;text-shadow:0 6px 0 #111;paint-order:stroke fill;transform:rotate(-3deg);}
.tap{position:absolute;left:50%;bottom:44px;transform:translateX(-50%);font-weight:900;font-size:30px;color:#111;background:#ffe14a;border:4px solid #111;border-radius:999px;padding:9px 30px;box-shadow:0 6px 0 #111;white-space:nowrap;}
</style></head><body><div id="rays"></div>${bits}
<div class="logo">🎪 <b>CHARA</b><em>MARL</em></div>
<h1>TAP PARADE</h1>
<p>タップするたび、作家さんがつぎつぎ登場！</p>
<div class="tap">1タップで、1人。</div>
</body></html>`;
(async () => {
  const browser = await chromium.launch({ channel: 'chrome' });
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  await page.setContent(html, { waitUntil: 'load' }); await page.waitForTimeout(300);
  const over = await page.evaluate(() => [...document.querySelectorAll('h1,p,.logo,.tap')].map(e => { const b = e.getBoundingClientRect(); return [e.tagName, Math.round(b.left), Math.round(b.right)]; }).filter(x => x[1] < 20 || x[2] > 1180));
  await page.screenshot({ path: OUT, type: 'jpeg', quality: 90 });
  console.log('ok', OUT, 'はみ出し', JSON.stringify(over));
  await browser.close();
})();
