import io, json, os
from PIL import Image, PngImagePlugin
import numpy as np, cairosvg
PngImagePlugin.MAX_TEXT_CHUNK = 100*1024*1024
R='/home/claude/endix-coverage/summary-2026/raw/logos/'; OUT='/home/claude/endix-coverage/summary-2026/img/logos/'
L=[ # id, name, kind, file, mode, crop
('505-games','505 Games','studio','505-games/img0.png','alpha',None),
('aesir','Aesir Interactive','studio','aesir/og.svg','alpha',None),
('amazon-games','Amazon Games','studio','amazon-games/img0.png','alpha',None),
('aniplex','Aniplex','studio','aniplex/igdb-orig.png','alpha',None),
('bohemia','Bohemia Interactive','studio','bohemia/igdb-orig.png','alpha',None),
('bonfire','Bonfire Studios','studio','bonfire/igdb-orig.png','alpha',None),
('daybreak','Daybreak Games','studio','daybreak/img0.png','alpha',None),
('dlala','Dlala Studios','studio','dlala/igdb-orig.png','ink',None),
('ea','Electronic Arts','studio','ea/igdb-orig.png','alpha',None),
('epic','Epic Games','studio','epic/igdb-orig.png','ink',None),
('funcom','Funcom','studio','funcom/igdb-orig.png','alpha',None),
('gsc','GSC Game World','studio','gsc/igdb-orig.png','alpha',None),
('ioi','IO Interactive','studio','ioi/igdb-orig.png','alpha',None),
('kakao','Kakao Games','studio','kakao/img1.png','alpha',None),
('keen','Keen Games','studio','keen/img0.svg','alpha',None),
('kwalee','Kwalee','studio','kwalee/inline0.svg','alpha',None),
('netease','NetEase Games','studio','netease/igdb-orig.png','alpha',None),
('next-genium','Next Genium','studio','next-genium/img2.png','alpha',None),
('north-beach','North Beach Games','studio','north-beach/igdb-orig.png','alpha',None),
('owlcat','Owlcat Games','studio','owlcat/igdb-orig.png','ink',None),
('pearl-abyss','Pearl Abyss','studio','pearl-abyss/igdb-orig.png','alpha',None),
('resolution','Resolution Games','studio','resolution/img0.webp','alpha',None),
('sega','SEGA','studio','sega/igdb-orig.png','alpha',None),
('santa-barbara','Santa Barbara Games','studio','santa-barbara/igdb-orig.png','alpha',None),
('skystone','Skystone Games','studio','skystone/igdb-orig.png','alpha',None),
('squanch','Squanch Games','studio','squanch/igdb-orig.png','ink',None),
('square-enix','Square Enix','studio','square-enix/igdb-orig.png','ink',None),
('techland','Techland','studio','techland/igdb-orig.png','ink',None),
('thq','THQ Nordic','studio','thq/igdb-orig.png','alpha',None),
('ubisoft','Ubisoft','studio','ubisoft/igdb-orig.png','alpha',None),
('vertigo','Vertigo Games','studio','vertigo/igdb-orig.png','alpha',None),
('jmg','JMG Brands & Talents','partner','jmg/og.png','light',(85,170,615,300)),
('player4','Player-4','partner','player4/inline0.svg','alpha',None),
('wehype','Wehype','partner','wehype/icon-iconbd60.svg','white',None),
('lurkit','Lurkit','partner','lurkit/img0.png','alpha',None),
('loaded','Loaded','partner','loaded/logo.svg','ink',None),
('gamesight','Gamesight','partner','gamesight/icon-icon3b8f.svg','alpha',None),
('bump','BUMP','partner','bump2/icon-icon00e4.svg','ink',None),
('black-soup','Black Soup','partner','black-soup/img0.png','ink',None),
('cross-realm','Cross Realm','partner','cross-realm/img0.png','alpha',None),
('fourth-floor','Fourth Floor Creative','partner','fourth-floor/img0.png','alpha',None),
('gameinfluencer','GameInfluencer','partner','gameinfluencer/img0.svg','alpha',None),
('mi-five','Mi5 Communications','partner','mi-five/img0.png','alpha',None),
('the-path','The Path','partner','the-path/img0.png','alpha',None),
('1minus1','1minus1','partner','1minus1/icon-icond803.png','ink',None),
]
def load(p):
    if p.endswith('.svg'):
        return Image.open(io.BytesIO(cairosvg.svg2png(url=p, output_height=600))).convert('RGBA')
    im=Image.open(p); im.load()
    if im.mode=='P' and 'transparency' in im.info: im=im.convert('RGBA')
    return im.convert('RGBA')
meta={}
for i,name,kind,f,mode,crop in L:
    im=load(R+f)
    if crop: im=im.crop(crop)
    a=np.asarray(im).astype(np.float32)/255.
    rgb,al=a[...,:3],a[...,3]
    lum=rgb@np.array([.2126,.7152,.0722]); v=rgb.max(-1)
    if mode=='alpha': out=al
    elif mode=='ink': out=al*np.clip((0.85-lum)/0.45,0,1)
    elif mode=='light': out=al*np.clip((v-0.35)/0.4,0,1)
    elif mode=='white': out=al*np.clip((lum-0.6)/0.3,0,1)
    o=np.zeros(a.shape,np.uint8); o[...,:3]=255; o[...,3]=(out*255).astype(np.uint8)
    img=Image.fromarray(o,'RGBA')
    bb=Image.fromarray((out>0.08).astype(np.uint8)*255).getbbox()
    img=img.crop(bb)
    # cap size
    s=min(1.0, 220/img.height, 700/img.width); img=img.resize((max(1,int(img.width*s)),max(1,int(img.height*s))),Image.LANCZOS)
    img.save(OUT+i+'.png')
    meta[i]=dict(name=name,kind=kind,w=img.width,h=img.height)
json.dump(meta,open('/home/claude/summary/logometa.json','w'),indent=1)
# preview sheet on navy
W=5; cw,ch=300,120
sheet=Image.new('RGB',(W*cw,((len(L)+W-1)//W)*ch),(11,16,30))
from PIL import ImageDraw; d=ImageDraw.Draw(sheet)
for k,(i,*_) in enumerate(L):
    im=Image.open(OUT+i+'.png'); r=im.width/im.height
    hh=int(min(70, 56*r**-0.45 if r>1 else 64)); im=im.resize((max(1,int(hh*r)),hh)); 
    if im.width>240: im=im.resize((240,int(240/r)))
    x=(k%W)*cw; y=(k//W)*ch; sheet.paste(im,(x+(cw-im.width)//2,y+(ch-20-im.height)//2),im); d.text((x+8,y+ch-16),i,fill=(120,130,150))
sheet.save('/home/claude/summary/sheets/final_logos.png'); print('ok',len(L))
