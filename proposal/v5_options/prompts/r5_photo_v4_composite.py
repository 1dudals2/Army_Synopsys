# 크기 기준(실측 축척): 남군 사진 1.33px/mm, 여군 1.05px/mm (933px 폭 원본 기준). 소매 띠 24mm · 소매 정근장 27mm(띠의 27/24배) · 가슴 정근장 20mm · 띠 아랫단 = 소매 끝에서 70mm
# 실측 축척으로 크기를 맞춘 합성: 소매 띠 24mm · 소매 정근장 27mm · 가슴 정근장 20mm · 띠 아랫단은 소매 끝에서 70mm
import sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
exec(open('r5_photo_v3_composite.py').read().split("S=2\n")[0])   # medals/MED15/BAND/band_bbox/erase 재사용
S=2
SPEC=dict(band=24.0, sleeve=float(sys.argv[1]) if len(sys.argv)>1 else 27.0, chest=20.0, above_end=70.0)
CFG={'photo_1A_male':dict(pxmm=1.33,end=1114,old=(290,488,20),chest_xy=(258,448),
        bands=[(40,330,990,1060),(603,900,990,1060)]),
     'photo_W1_female':dict(pxmm=1.05,end=768,old=(352,320,15),chest_xy=(330,306),
        bands=[(150,300,670,712),(630,780,670,712)])}
def fill_fabric(a,x0,y0,x1,y1):
    """old band area <- fabric block copied from just above, feathered top/bottom"""
    h=y1-y0; src=a[y1+4:y1+4+h,x0:x1].astype(float)   # 소매 끝 쪽(아래) 천을 복사: 소매가 아래로 갈수록 넓어 바깥 배경이 섞이지 않음; dst=a[y0:y1,x0:x1].astype(float)
    f=np.ones(h); k=min(3,h//4)
    out=src
    a[y0:y1,x0:x1]=out.astype(np.uint8)
    # soften the seams
    for yy in (y0,y1):
        r=a[yy-2:yy+2,x0:x1].astype(float); a[yy-2:yy+2,x0:x1]=np.asarray(Image.fromarray(r.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)))
def edge_bridge(a,x0,x1,ty,by):
    T=a[ty,x0-12:x1+12].astype(float); B=a[by,x0-12:x1+12].astype(float); n=len(T); xs=np.arange(n)
    best=None
    for d in range(-8,9):
        i=np.arange(12,n-12); e=np.abs(T[i-d]-B[i]).mean()
        if best is None or e<best[0]: best=(e,d)
    d=best[1]
    def samp(R,pos):
        pos=np.clip(pos,0,n-1); p0=np.floor(pos).astype(int); p1=np.minimum(p0+1,n-1); f=(pos-p0)[:,None]
        return R[p0]*(1-f)+R[p1]*f
    for r in range(ty+1,by):
        t=(r-ty)/(by-ty); i=np.arange(12,12+(x1-x0)).astype(float)
        row=(1-t)*samp(T,i-t*d)+t*samp(B,i+(1-t)*d)
        a[r,x0:x1]=row.astype(np.uint8)
def sleeve_span(dark,y,xlo,xhi,near):
    xs=np.where(dark[y,xlo:xhi])[0]+xlo
    segs=[];s=p=xs[0]
    for x in xs[1:]:
        if x-p>2: segs.append((s,p)); s=x
        p=x
    segs.append((s,p))
    return min(segs,key=lambda t:0 if t[0]<=near<=t[1] else min(abs(t[0]-near),abs(t[1]-near)))
def put_band2(im,x0,y0,x1,y1):
    w,h=x1-x0,y1-y0
    a=np.asarray(im).astype(float)
    lum=a[y0:y1,x0:x1].mean(axis=(0,2)); shade=np.clip(lum/np.percentile(lum,90),0.55,1.0)
    bw=int(BAND.height*w/h); c=BAND.width//2
    src=BAND.crop((c-bw//2,0,c-bw//2+bw,BAND.height))          # 가운데를 잘라 쓰고 눌러 찌그러뜨리지 않음
    b=np.asarray(src.resize((w,h),Image.LANCZOS)).astype(float)*shade[None,:,None]
    im.paste(Image.fromarray(b.astype(np.uint8)),(x0,y0))
def put_medal(im,cx,cy,d):
    d=int(round(d)); cx=int(round(cx)); cy=int(round(cy))
    mk=Image.new('L',(d*4,d*4),0); ImageDraw.Draw(mk).ellipse((4,4,d*4-4,d*4-4),fill=255); mk=mk.resize((d,d),Image.LANCZOS)
    pad=max(3,d//10)
    sh=Image.new('L',(d+2*pad,d+2*pad),0); ImageDraw.Draw(sh).ellipse((pad,pad+2,d+pad,d+pad+2),fill=110); sh=sh.filter(ImageFilter.GaussianBlur(pad/2))
    im.paste(Image.new('RGB',sh.size,(0,0,0)),(cx-d//2-pad,cy-d//2-pad),sh)
    im.paste(MED15.resize((d,d),Image.LANCZOS),(cx-d//2,cy-d//2),mk)
report={}
for n,c in CFG.items():
    k=c['pxmm']
    im=erase(Image.open(f'{n}_clean.png').convert('RGB'),*c['old'])
    a=np.array(im)
    olds=[band_bbox(a,*b) for b in c['bands']]
    dark0=np.asarray(im.convert('L'))<110
    spans=[]
    for (x0,y0,x1,y1) in olds:
        sx0,sx1=sleeve_span(dark0,y0-6,x0-30,x1+30,(x0+x1)//2)      # 띠 바로 위 줄의 소매 폭 전체를 메움
        fill_fabric(a,sx0+1,y0-3,sx1,y1+3); spans.append((sx0,sx1))
        for wx0,wx1 in ((sx0-10,sx0+8),(sx1-8,sx1+11)):    # 소매 가장자리: 위·아래 원본 줄 사이를 기울기 따라 이어 그림
            edge_bridge(a,wx0,wx1,y0-6,y1+6)
    im=Image.fromarray(a)
    bot=c['end']-SPEC['above_end']*k; top=bot-SPEC['band']*k; mid=int((top+bot)/2)
    im=im.resize((im.width*S,im.height*S),Image.LANCZOS)
    rep=[]
    for (sx0,sx1) in spans:
        X0,X1=(sx0+1)*S,(sx1)*S; Y0,Y1=int(round(top*S)),int(round(bot*S))
        put_band2(im,X0,Y0,X1,Y1)
        put_medal(im,(X0+X1)/2,(Y0+Y1)/2,SPEC['sleeve']*k*S)
        rep.append(dict(sleeve_px=sx1-sx0,sleeve_mm=round((sx1-sx0)/k),band_px=round(SPEC['band']*k,1),medal_px=round(SPEC['sleeve']*k,1)))
    cx,bottom=c['chest_xy']; d=SPEC['chest']*k
    put_medal(im,cx*S,(bottom-d/2)*S,d*S)
    im.save(f'{n}_v4.png'); report[n]=dict(rep=rep,chest_px=round(d,1),band_y=(round(top),round(bot)))
print(SPEC); print(report)
