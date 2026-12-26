# frames/g_*.jpg を縦1080x1920に組む。使い方: python3 compose.py cfg.json
# 静止画だけ先に出す: python3 compose.py cfg.json --stills 0,0.5,4,9,12.5 → out/still_<秒>.png と out/contact_sheet.png(講評は STILLS_REVIEW.md)
import sys, json, glob
from PIL import Image, ImageDraw, ImageFont
cfg=json.load(open(sys.argv[1],encoding='utf-8'))
W,H=1080,1920; INK=(27,27,31); FPS=30
# タイトルは x=425〜950 に収まる大きさまで縮める(右端120pxはIGのボタンと重なる)
TX,TMAX=425,950; _ts=cfg.get('titleSize',94)
while _ts>60 and max(ImageFont.truetype('mplus900.ttf',_ts).getlength(t) for t in (cfg['title1'],cfg['title2']))+11>TMAX-TX: _ts-=2
F1=ImageFont.truetype('mplus900.ttf', _ts); F3=ImageFont.truetype('mplus900.ttf', 48); F4=ImageFont.truetype('mplus700.ttf', 40)
hero=Image.open(cfg['hero']).convert('RGBA')
if cfg.get('flip'): hero=hero.transpose(Image.FLIP_LEFT_RIGHT)
hero=hero.resize((360,360), Image.NEAREST if cfg.get('pixel') else Image.LANCZOS)
c0=tuple(cfg.get('bg0',[255,224,241])); c1=tuple(cfg.get('bg1',[255,110,185])); dot=tuple(cfg.get('dot',[255,180,220]))
BG=Image.new('RGB',(W,H)); _d=ImageDraw.Draw(BG)
for y in range(H):
    t=y/H; _d.line([(0,y),(W,y)], fill=tuple(int(c0[i]+(c1[i]-c0[i])*t) for i in range(3)))
for x in range(30,W,72):
    for y in range(30,H,72): _d.ellipse([x-4,y-4,x+4,y+4], fill=dot)
def base():
    im=BG.copy(); return im,ImageDraw.Draw(im)
def outlined(d,txt,x,y,font,fill,stroke=10,shadow=(6,6)):
    d.text((x+shadow[0],y+shadow[1]), txt, font=font, fill=INK, stroke_width=stroke, stroke_fill=INK); d.text((x,y), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=INK)
def center(d,txt,y,font,fill,stroke=10,shadow=(6,6)):
    w=d.textlength(txt,font=font); outlined(d,txt,(W-w)/2,y,font,fill,stroke,shadow)
def pill(d,txt,y,size=62):
    # 長い文言は字を小さくして幅840(左右120)に収める: 右端120pxはIGのボタンと重なる
    while d.textlength(txt,font=ImageFont.truetype('mplus900.ttf',size))+80>840 and size>36: size-=2
    font=ImageFont.truetype('mplus900.ttf',size); w=d.textlength(txt,font=font)+80; x=(W-w)/2
    d.rounded_rectangle([x,y,x+w,y+font.size+44], 46, fill='white', outline=INK, width=7); d.text((x+40,y+20), txt, font=font, fill=INK)
GW=1040; GX=(W-GW)//2; GY=670
def frame(game_img, caption, sub=None, dim=False):
    im,d=base(); im.paste(hero,(50,190),hero)
    tx=TX; outlined(d,cfg['title1'],tx,275,F1,'white',11,(6,6)); outlined(d,cfg['title2'],tx,385,F1,(255,224,0),11,(6,6))
    center(d,cfg['subtitle'],575,F3,'white',7,(4,4))
    g=Image.open(game_img).convert('RGB'); gh=int(g.height*GW/g.width); g=g.resize((GW,gh), Image.LANCZOS)
    d.rounded_rectangle([GX-10,GY-10,GX+GW+10,GY+gh+10], 40, fill=INK)
    mask=Image.new('L',(GW,gh),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,GW,gh],30,fill=255); im.paste(g,(GX,GY),mask)
    if dim:
        ov=Image.new('RGBA',(W,H),(27,27,31,150)); im=Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB'); d=ImageDraw.Draw(im)
    if caption: pill(d,caption,GY+gh+60)
    if sub: center(d,sub,GY+gh+200,F3,'white',7,(4,4))
    # 文字は下420px(IGのキャプション・アカウント名が重なる)より上に置く
    center(d,cfg['url'],GY+gh+275,F4,'white',6,(3,3)); center(d,cfg.get('cta','プロフのリンクから走れる'),GY+gh+330,F4,(255,224,0),6,(3,3))
    return im
games=sorted(glob.glob('frames/g_*.jpg'))
timeline=[tuple(x) for x in cfg.get('timeline',[(0,3.0,'ログイン不要・タップで走るだけ'),(3.0,5.5,'タップでジャンプ ↓でしゃがむ'),(5.5,7.2,'100点ごとに世界の色がかわる'),(7.2,11,'★を取ると15秒 空を飛べる')])]
# 出力の1コマごとに (ゲーム画像, キャプション, 下の行, 暗くするか) を並べる: ゲーム → 終わり2.5秒(頭の静止は置かない: 1秒目から動かす)
jobs=[]
for k,gpath in enumerate(games):
    t=k/FPS; jobs.append((gpath,next((c for a,b,c in timeline if a<=t<b), timeline[-1][2]),None,False))
jobs+=[(games[-1],cfg.get('endCap','ランキングに名前をのこそう'),cfg['endSub'],True)]*int(2.5*FPS)
if '--stills' in sys.argv:
    secs=[float(x) for x in sys.argv[sys.argv.index('--stills')+1].split(',')]; ims=[]
    for sec in secs:
        im=frame(*jobs[min(len(jobs)-1,int(round(sec*FPS)))]); im.save(f'out/still_{sec:.1f}s.png'); ims.append(im)
    # 1枚360x640。上250px・下420px・右120px はIGのUI(アカウント名・キャプション・ボタン)と重なる目安
    w,h,k=360,640,1/3; sheet=Image.new('RGB',(w*len(ims),h+56),'white')
    for j,im in enumerate(ims):
        tile=im.resize((w,h),Image.LANCZOS).convert('RGBA'); ov=Image.new('RGBA',(w,h),(0,0,0,0)); od=ImageDraw.Draw(ov)
        for box in [(0,0,w,int(250*k)),(0,h-int(420*k),w,h),(w-int(120*k),0,w,h)]: od.rectangle(box,fill=(255,0,80,56))
        sheet.paste(Image.alpha_composite(tile,ov).convert('RGB'),(j*w,0))
        sd=ImageDraw.Draw(sheet); lab=f'{secs[j]:.1f}s'; sd.text((j*w+(w-sd.textlength(lab,font=F4))/2,h+6),lab,font=F4,fill=INK)
    sheet.save('out/contact_sheet.png'); print('stills',len(ims),'total sec',len(jobs)/FPS); sys.exit()
for idx,job in enumerate(jobs): frame(*job).save(f'out/f_{idx:04d}.jpg',quality=92)
idx=len(jobs)
print('frames',idx,'sec',idx/FPS)
picks=[0,int(4*FPS),int(11*FPS),idx-1]; sheet=Image.new('RGB',(4*270,480),(255,255,255))
for j,p in enumerate(picks): sheet.paste(Image.open(f'out/f_{p:04d}.jpg').resize((270,480)),(j*270,0))
sheet.save('sheet.png')
