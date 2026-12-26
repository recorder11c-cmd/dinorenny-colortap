# グッズPRリール（IG・3部作）

プロフィールの一覧の1行用。左から「アクキー・ピンズ・代行販売」と並ぶよう、投稿は 代行販売 → ピンズ → アクキー の順。

| ファイル | 中身 | 尺 |
|---|---|---|
| akey.html | 販売中のアクキー全11種が3本のレールに掛かる → スマホをSUEにかざす→ページ→画面タップで色が変わる → 台紙AR → 商品の板 | 12秒 |
| pins.html | トートバッグに全12種のピンズが留まる（ドームがキラッと光る）→ 4個セット（作家をまたいで混ぜられる）→ 商品の板 | 10秒 |
| dako.html | 作家さん向け。あなたの絵 → アクキーとピンズに → やることは絵を選ぶだけ（4枚）→ 商品の輪＋承認済みの一文 → 応募の板 | 12.5秒 |
| reel.html | 旧版（自社キャラ3本の色替え）。3部作に置き換え済み | 10秒 |

共通部品は common.js。文言は charamarl.com の characters/keyrings.html・characters/pins.html・apply.html の記載だけ。台紙ARは10/24解禁。

1. 商品画像: `python3 goods/prep_assets.py`（charamarl/js/products.js の一覧から assets/ に作る。assets/ は git に入れない）
2. 静止画で講評: `node recruit/capture.js <dir> --page goods/akey.html --stills 0,1.5,3.6,5.0,6.6,9.9`（観点は ../STILLS_REVIEW.md）
3. 書き出し: `node recruit/capture.js <frames dir> --page goods/akey.html`
4. 結合: `ffmpeg -framerate 30 -i <frames dir>/f_%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 20 -movflags +faststart out.mp4`
