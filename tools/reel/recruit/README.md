# 作家募集リール（IG・12.5秒・1080×1920）

最後の板の背景に、ギャラリーの作品60枚と空きカード12枚（点線の枠と＋）が降って埋まる。作品は背景として多数を見せるだけで、1点を主役にしない（10/23 ユーザー決定）。作品画像は `../gallery/img`（先に `python3 gallery/fetch_cards.py gallery` で取得。無ければ全部空きカードになる）。文言は charamarl.com/apply.html の記載だけで組む。条件が変わったら reel.html の CFG を直す。

1. 静止画で講評: `node recruit/capture.js <dir> --stills 0,0.5,1.5,4.3,8.8,12.4` → ワースト3を直す（観点は ../STILLS_REVIEW.md）
2. 書き出し: `node recruit/capture.js <frames dir>`（tools/reel から。playwright は ../node_modules）
3. 結合: `ffmpeg -framerate 30 -i <frames dir>/f_%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 20 -movflags +faststart out.mp4`

draw(t) は状態を持たないので、どの秒でも静止画が取れる（ギャラリーリールのように頭から進める必要がない）。音は入れていない（IGアプリ側で付ける）。
