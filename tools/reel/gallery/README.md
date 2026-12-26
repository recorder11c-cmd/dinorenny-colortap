# ギャラリー降らせリール（IG用・7秒・1080×1920）

参考: WEGO×GRAPE BRAIN のリール（無地の地に切り抜きが降って積み上がり、白く抜けてロゴ）。構成だけ借りた。

手順（scratchpad が消えても作り直せる）
1. 作品カードの取得: `python3 fetch_cards.py <出力dir>`（api/gallery の approved・INTERVIEW以外を 320px 正方形に全体を収めて保存(切り抜かない)。cards.json も作る）
2. 静止画で講評: `node capture_reel.js 7 <dir> --stills 0.0,0.5,2,3.6,4.6,6.9` → ワースト3を直す（観点は ../STILLS_REVIEW.md）
3. 書き出し: `node capture_reel.js 7 <frames dir>`（reel.html と同じフォルダで。playwright は ../node_modules を使う）
4. 結合: `ffmpeg -framerate 30 -i frames/f_%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 20 -movflags +faststart out.mp4`

文言・色は reel.html の CFG。🔴 作家の作品を公式IGに出す前に作家の了承（10/2のルール）。

## 年末の版（2026-12-21）
作品が増えると、山が画面より高くなって、あとから降る作品が画面に入らない（185点・7秒で 84点）。`follow:true` で、画面が山についていく。
```
python3 fetch_cards.py                                   # いまの作品で cards.json と img/ を作り直す
node capture_reel.js 8 <dir> --stills 0,0.5,1.5,3,4.2,4.95,5.6,7.9 --cfg cfg_yearend_2026.json   # 「一度も映らなかった 0」を確かめる
node capture_reel.js 8 frames --cfg cfg_yearend_2026.json
ffmpeg -y -framerate 30 -i frames/f_%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart out/gallery_yearend_2026.mp4
```
- `--cfg` の文字の中の `{N}`（作品数）`{A}`（作家の組数）は cards.json から入る。数を手で書かない
- ブラウザは入っている Chrome を使う（`channel:'chrome'`）
- `--cfg` なしなら、前と同じ7秒の作り（ついていかない）

## 作品で数字を作る版（mosaic.html・2026-12-21）
カードが降ってますにはまり、引くと「2026」になる → ロゴの板 → カードが落ちて最初に戻る（10秒・終わりと始まりが同じコマ）。物理演算なし。
```
python3 fetch_cards.py
node capture_reel.js 10 <dir> --stills 0,0.5,1.5,2.5,3.5,4.5,5.6,6.0,7.6,9.5 --page mosaic.html --cfg cfg_mosaic_2026.json
node capture_reel.js 10 frames --page mosaic.html --cfg cfg_mosaic_2026.json
ffmpeg -y -framerate 30 -i frames/f_%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart out/mosaic_2026.mp4
```
- 見る行：「一度も映らなかった 0」「絵の無いカード 0」「終わりと始まりの差 0 0」
- 数字は 6×10 ますの7セグメント。'2026' は 184ます。作品がそれより多いぶんは、上下の数字のあいだに1列（13枚まで）で並ぶ。少ないと止まる
- `word` を変えれば別の年も作れる（ますの数は数字で変わる。作品数より多いと止まる）

### 年賀の版（theme:'nenga'・2026-12-21）
`node capture_reel.js 10 frames --page mosaic.html --cfg cfg_nenga_2027.json` → `out/nenga_2027.mp4`。
朱の地に青海波・「謹賀新年」の太いテロップ（Dela Gothic One）・干支のはんこ・黄色い札＋ロゴの板。文字は cfg の header／eto／banner1／banner2／bannerKey／sub／sub2。
見る行に「フォント [true,true]」が足される（false なら、書体が届く前に描いている）。
