# ブラックフライデーのリール（IG・12.6秒・1080×1920）

太い文字を次々に切り替える構成（参考：ユーザーが 11/27 に示したフォントの広告。構成だけ借りた。書体・絵柄は別物）。
ユーザー指示は「派手に」。`../STILLS_REVIEW.md` の「色は差し色1色・大きく弾ませない」は、このリールでは外している。

場面：BLACK FRIDAY → ¥500 OFF → 合計¥3,000以上で → 11/27▶11/30 4日間だけ → キャンバスアートはじめました → 見本の写真（自社のスーさん） → 作家の絵（11/27 10時台から30点。全点を同じ大きさで・1点を主役にしない） → コード BLACK500 → 11/30（月）まで → ロゴ

1. 素材: `python3 bf/prep_assets.py`（charamarl リポジトリの `characters/canvas.json` から。絵は縮小だけ）
2. 静止画で講評: `REEL_CHANNEL=chrome node bf/capture.js <dir> --stills 0.25,0.7,1.6,2.8,3.4,4.6,5.9,8.5,9.6,10.6,12.5`
3. 書き出し: `REEL_CHANNEL=chrome node bf/capture.js <frames dir>`
4. 結合: `ffmpeg -framerate 30 -i <frames dir>/f_%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart out.mp4`

- `REEL_CHANNEL=chrome` は、Playwright 付属のブラウザが入っていないときに、入っている Chrome で撮るため（付けなければ従来どおり）
- 文言・日付・金額は `reel.html` の CFG。draw(t) は状態を持たないので、どの秒でも静止画が取れる
- 作家の絵は 30点まで 6列×5段、31〜35点は 7列×5段（12/2・絵を少し小さく。36点からは並べ方を直す）。札（作家◯組・◯点／¥3,300）が絵に重ならないよう、3段目と4段目のあいだを空けてある。全点が IG の表示に隠れない範囲（y 250〜1500）に入る
- 音は入れていない（IGアプリ側で付ける）

- X用（11/27）：終わりの札を差し替えて撮る。`REEL_CHANNEL=chrome node bf/capture.js <frames dir> --page 'bf/reel.html?cta=charamarl.com'`（Xではプロフィールのリンクに誘導しない）
- セール後の版（11/27）：`--page 'bf/reel.html?mode=canvas'`（X用は `&cta=charamarl.com` を足す）。10.7秒。ブラックフライデーの場面・日付・コードを抜き、「作家◯組・◯点」の数も入れない（投稿した動画は直せないため）
