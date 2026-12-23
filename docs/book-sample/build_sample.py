"""Six sample spreads for the print book (Kalin approved the style, 2026-12-23).

All the words come from data/events; the layouts are placed by hand, in inches, on a
16.5 x 11 in spread (two facing 8.25 x 11 in pages). See README.md in this folder.

Run fetch_images.py first, then this. Everything is written to the gitignored
build/book-sample/: the pictures, the HTML, the PDF and a preview JPEG per spread.
Needs PyYAML, Pillow, numpy, opencv-python, qrcode, playwright and Google Chrome.
"""
import yaml,glob,re,os,html,base64,io,sys
import numpy as np, cv2, qrcode, qrcode.image.svg
from PIL import Image,ImageDraw,ImageFilter
Image.MAX_IMAGE_PIXELS=None
DPI=240  # pictures are scaled down to this at their printed size
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]
WORK=REPO/'build'/'book-sample'; (WORK/'web').mkdir(parents=True,exist_ok=True); os.chdir(WORK)
E={}
for f in glob.glob(str(REPO/'data/events/*.yaml')):
    d=yaml.safe_load(open(f)); d=d if isinstance(d,list) else d.get('events',d)
    for e in d: E[e['id']]=e
esc=lambda s: html.escape(str(s),quote=False).replace("'", "’")
def curly(s):
    s=esc(s); s=re.sub(r'(^|[\s(\[—])"',r'\1“',s); return s.replace('"','”')
def sents(t): return re.split(r'(?<=[.!?])\s+',t)
def pic(src,w,h,fx=.5,fy=.5,zoom=1,box=None,cls='',style='',x=0,y=0,q=88):
    """Crop to w x h inches around a focal point, at most DPI."""
    im=Image.open(f'img/{src}.jpg').convert('RGB'); W,H=im.size
    if box is None:
        s=min(W/w,H/h)/zoom; cw,ch=w*s,h*s
        l=min(max(fx*W-cw/2,0),W-cw); t=min(max(fy*H-ch/2,0),H-ch); box=(l,t,l+cw,t+ch)
    dpi=(box[2]-box[0])/w; r=min(dpi,DPI)
    im=im.crop([round(v) for v in box]).resize((round(w*r),round(h*r)),Image.LANCZOS)
    n=f'web/{src}-{round(w*100)}x{round(h*100)}.jpg'; im.save(n,quality=q); print(f'{src:16} {w:.2f}x{h:.2f} in  {dpi:.0f} dpi')
    return f'<img class="p {cls}" src="{n}" style="left:{x}in;top:{y}in;width:{w}in;height:{h}in;{style}">'
def box(x,y,w,inner,cls='',style=''): return f'<div class="b {cls}" style="left:{x}in;top:{y}in;width:{w}in;{style}">{inner}</div>'
MON='January February March April May June July August September October November December'.split()
def when(e,x=.6,cls=''):
    y,m,d=str(e['date']).split('-'); return box(x,.52,3,f'<b>{y}</b><span>{int(d)} {MON[int(m)-1]}</span>','when '+cls)
def qr(e,x=15.32):
    u=f"https://www.kalinflash.com/spaceflight/{e['id']}/"
    q=qrcode.QRCode(border=2,error_correction=qrcode.constants.ERROR_CORRECT_L); q.add_data(u); m=q.get_matrix(); n=len(m)
    p=''.join(f'M{c} {r}h1v1h-1z' for r,row in enumerate(m) for c,v in enumerate(row) if v)
    return f'<svg class="b qr" style="left:{x}in;top:.5in;width:.62in;height:.62in" viewBox="0 0 {n} {n}"><rect width="{n}" height="{n}" fill="#fff"/><path d="{p}" fill="#141821"/></svg>'
cap=lambda e,i: curly(e['media'][i]['caption'])
def cutout():
    im=Image.open('img/gagarin61-2.jpg').convert('RGB'); W,H=im.size; k=W/945
    P=[(150,36),(243,38),(250,24),(290,13),(350,9),(415,14),(456,26),(463,40),(612,37),(785,39),(800,48),(824,128),(842,124),(853,140),(853,192),(842,206),(880,425),(931,628),(926,650),(905,662),(715,663),(690,650),(628,578),(598,561),(345,561),(315,574),(228,655),(205,666),(30,658),(8,645),(5,625),(40,490),(92,212),(74,200),(69,175),(69,124),(82,118),(118,122),(134,48)]
    S=2; m=Image.new('L',(W*S//1,H*S//1),0); ImageDraw.Draw(m).polygon([(a*k*S,b*k*S) for a,b in P],fill=255)
    m=m.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(k*1.6)).point(lambda v:0 if v<110 else 255 if v>190 else int((v-110)*255/80))
    im.putalpha(m); im=im.crop(im.getbbox()); im.thumbnail((1700,1700)); im.save('web/panel.png'); return im.height/im.width
def disc(src,cx,cy,r,px,name):
    im=Image.open(f'img/{src}.jpg').convert('RGB'); im=im.crop((int(cx-r),int(cy-r),int(cx+r),int(cy+r))); im=im.resize((min(px,im.width),)*2,Image.LANCZOS)
    m=Image.new('L',(im.width*3,)*2,0); ImageDraw.Draw(m).ellipse((2,2,im.width*3-3,im.width*3-3),fill=255); im.putalpha(m.resize(im.size,Image.LANCZOS)); im.save(f'web/{name}.png')
S=[]
# 1 Gagarin: full page and story, with the instrument panel cut out of its background
e=E['1961-04-12-gagarin-vostok-1']; q=e['quotes'][0]; r=cutout(); say,mean=re.match(r'(.*?) \((.*)\)',q['text']).groups()
S.append(('paper',pic('gagarin61-11',8.25,11,.47,.45)+when(e,cls='w')+qr(e)
 +box(8.8,1.12,7.4,curly(say),'shout')+box(8.95,2.72,6,f'{curly(mean)} <i>{curly(q["speaker"])}</i>','said')
 +box(8.95,3.3,6.6,curly(e['title']),'h')
 +box(8.95,4.3,3.3,curly(e['teaser']),'t')+box(12.6,4.33,3.3,curly(' '.join(sents(e['moments'][1])[:])),'s')
 +f'<img class="p" src="web/panel.png" style="left:9.75in;top:6.5in;width:7.3in;height:{7.3*r}in;transform:rotate(-4deg)">'
 +box(8.95,6.85,1.15,cap(e,2),'c')+box(.6,10.5,3.2,cap(e,11),'c w')))
# 2 Apollo 8: overlapping cluster
e=E['1968-12-24-apollo-8-earthrise']; q=e['quotes'][0]
S.append(('black',pic('apollo68-0',11,11)+when(e,cls='w')+qr(e)
 +box(.6,1.75,5.2,'“'+curly(q['text'])+'”','q')+box(.6,3.2,4,f'{q["speaker"]}, {q["context"]}','c')
 +box(.6,7.35,3,cap(e,0),'c')
 +box(12.05,1.55,3.9,curly(e['title']),'h')+box(12.05,3.05,3.85,curly(e['teaser']),'t')
 +pic('apollo68-4',6.2,4.05,x=10.3,y=6.95)+pic('apollo68-2',2.95,4.35,cls='k',x=8.7,y=3.5)
 +box(8.7,3.06,2.9,cap(e,2),'c')+box(12.05,6.45,3.9,cap(e,4),'c')))
# 3 Apollo 13: film strip, out along the top and home along the bottom
e=E['1970-04-13-apollo-13']; q=e['quotes'][0]; H=2.75; first=lambda i: curly(sents(e['media'][i]['caption'])[0])
y1,y2=1.4,7.2; o=when(e)+qr(e)
def strip(y,items):
    o='';x=0
    for w,src,i,fx,fy,z in items:
        o+= box(x,y,w,f'<p>“{curly(q["text"])}”</p><span>{q["speaker"]}</span>','frame',f'height:{H}in') if src=='quote' else pic(src,w,H,fx,fy,z,x=x,y=y)
        if i is not None: o+=box(x+(.6 if x==0 else .1),y+H+.09,w-(.65 if x==0 else .25),first(i),'c')
        x+=w
    return o
o+=strip(y1,[(2.75,'apollo70-3',3,.5,.4,1),(3.2,'apollo70-4',4,.42,.5,1),(2.3,'quote',None,0,0,1),(4.35,'apollo70-5',5,.5,.5,1),(3.9,'moon',9,.5,.5,1)])
o+=strip(y2,[(2.75,'apollo70-10',10,.5,.5,1.25),(2.75,'apollo70-0',0,.6,.6,1),(2.75,'apollo70-14',14,.45,.5,1.1),(2.0,'apollo70-16',16,.5,.5,1),(3.05,'apollo70-17',17,.45,.5,1),(3.2,'apollo70-18',18,.5,.5,1)])
o+=box(.6,5.3,6.9,curly(e['title']),'h')+box(8.75,5.32,3.5,curly(e['teaser']),'s')+box(12.7,5.27,3.2,curly(e['moments'][0]),'q small')
S.append(('paper',o))
# 4 Blue Marble: one picture, edge to edge
e=E['1972-12-07-blue-marble']; s=4579/15; X,Y=3.38,-2.13
im=Image.open('img/blue72-0.jpg').convert('RGB'); c=Image.new('RGB',(round(16.5*s),round(11*s))); c.paste(im,(round(X*s),round(Y*s))); c.resize((round(16.5*DPI),11*DPI),Image.LANCZOS).save('web/marble.jpg',quality=90); print('blue marble',round(s),'dpi')
S.append(('black','<img class="p" src="web/marble.jpg" style="left:0;top:0;width:16.5in;height:11in">'+when(e,cls='w')+qr(e)
 +box(.6,3.55,4.7,curly(e['title']),'h big')+box(.6,5.65,4.5,curly(e['teaser']),'t')+box(.6,7.35,4.2,curly(e['moments'][0]),'s')+box(.6,10.1,3.6,cap(e,0),'c')))
# 5 Two events, facing
a=E['1974-03-29-mariner-10-mercury']; b=E['1975-07-17-apollo-soyuz-handshake']
disc('mariner74-1',545,545,436,700,'venus'); disc('apollo75-3',3533,3533,2985,900,'patch')
S.append(('paper','<div class="b" style="left:0;top:0;width:8.25in;height:11in;background:#000"></div>'+pic('mariner74-0',8.25,6.27,x=0,y=-.12)
 +'<div class="b" style="left:0;top:0;width:3.4in;height:2.4in;background:radial-gradient(ellipse at 0 0,#000 45%,transparent 72%)"></div>'+'<img class="p" src="web/venus.png" style="left:4.9in;top:4.95in;width:2.9in;height:2.9in">'+when(a,cls='w')+qr(a,7.07)
 +box(.6,7.3,3.9,curly(a['title']),'h w')+box(.6,8.85,4.2,curly(a['teaser']),'t w')+box(5.4,8.9,2.2,'<p>'+cap(a,1)+'</p><p>'+cap(a,0)+'</p>','c w')
 +pic('apollo75-0',8.25,7.75,.5,.55,x=8.25,y=0)+when(b,8.85)+qr(b)
 +'<img class="p" src="web/patch.png" style="left:13.55in;top:6.55in;width:2.5in;height:2.5in">'
 +box(8.85,8.05,4.5,curly(b['title']),'h')+box(8.85,9.0,4.4,curly(b['teaser']),'s')+box(13.7,9.25,2.2,'<p>'+cap(b,3)+'</p><p>'+cap(b,0)+'</p>','c')))
# 6 Challenger: quiet page
e=E['1986-01-28-challenger']; t=sents(e['teaser'])
S.append(('paper quiet',when(e)+qr(e)+box(3.4,5.9,4.2,''.join(f'<p>{esc(n)}</p>' for n in e['people']),'names')
 +pic('ice86',3.9,4.8,.5,.5,x=10.4,y=1.75)+box(10.4,6.65,3.9,cap(e,0),'c')
 +box(10.4,7.5,4.6,curly(e['title']),'h sm')+box(10.4,8.4,4.6,curly(t[-1])+'</p><p>'+curly(e['moments'][0]),'s')))
CSS='''@font-face{font-family:Jost;src:url(../../web/static/fonts/jost-latin-wght-normal.woff2);font-weight:100 900}
@font-face{font-family:Serif4;src:url(../../web/static/fonts/source-serif-4-latin-wght-normal.woff2);font-weight:200 900}
@font-face{font-family:Serif4;src:url(../../web/static/fonts/source-serif-4-latin-wght-italic.woff2);font-weight:200 900;font-style:italic}
@page{size:16.5in 11in;margin:0}*{box-sizing:border-box}body{margin:0;-webkit-print-color-adjust:exact}p{margin:0}
.sp{position:relative;width:16.5in;height:11in;overflow:hidden;break-after:page;color:#141821;font-family:Serif4}.sp:last-child{break-after:auto}
.paper{background:#f3f4f0}.black{background:#000;color:#fff}.p,.b{position:absolute;display:block}.w{color:#fff}
.when{font-family:Jost;line-height:1}.when b{display:block;font-size:30pt;font-weight:600;letter-spacing:-.01em}.when span{font-size:10.5pt;font-weight:500;display:block;margin-top:4pt}
.h{font:600 25pt/1.1 Jost;text-wrap:balance;letter-spacing:-.01em}.h.big{font-size:35pt}.h.sm{font-size:17pt;font-weight:500;line-height:1.2}
.t{font-size:14pt;line-height:1.45;text-wrap:pretty}.s{font-size:11.5pt;line-height:1.5;text-wrap:pretty}.s p+p,.s p{margin-top:8pt}
.c{font:400 8.5pt/1.32 Jost;text-wrap:pretty;opacity:.88}.c p+p{margin-top:7pt}.k{border:.035in solid #fff}
.q{font-size:25pt;line-height:1.22;font-style:italic;font-weight:350;text-wrap:balance}.q.small{font-size:16.5pt;line-height:1.3}
.shout{font:700 100pt/1 Jost;color:#e8471d;letter-spacing:-.035em;white-space:nowrap}.said{font:500 13pt/1.3 Jost}.said i{font-style:normal;opacity:.65;font-weight:400;margin-left:6pt}
.frame{background:#000;color:#fff;padding:.22in;display:flex;flex-direction:column;justify-content:space-between;font:italic 14.5pt/1.28 Serif4}.frame span{font:400 8.5pt Jost}
.names p{font:400 19pt/1.62 Jost;text-align:right}
'''
def build():
    open('sample.html','w').write(f'<meta charset="utf-8"><title>History of Spaceflight: book sample</title><style>{CSS}</style>'+''.join(f'<section class="sp {c}">{h}</section>' for c,h in S))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1584,'height':1056}); g.goto((WORK/'sample.html').as_uri()); g.evaluate('document.fonts.ready')
        g.pdf(path='sample.pdf',prefer_css_page_size=True,print_background=True)
        for i,s in enumerate(g.query_selector_all('.sp')): s.screenshot(path=f's{i+1}.jpg',type='jpeg',quality=85)
        b.close()
    print(os.path.getsize('sample.pdf')/1e6,'MB')
if __name__=='__main__': build()
