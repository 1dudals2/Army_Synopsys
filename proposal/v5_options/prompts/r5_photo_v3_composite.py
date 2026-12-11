from PIL import Image, ImageDraw, ImageFilter
import numpy as np
P='/tmp/claude-0/s/989344684159/scratchpad/prog/'
def medals(t):
    im=Image.open(P+t+'.png').convert('RGB'); a=np.asarray(im.convert('L')).astype(int); m=a>70
    cols=np.where(m.sum(0)>8)[0]; groups=[];s=p=cols[0]
    for c in cols[1:]:
        if c-p>20: groups.append((s,p)); s=c
        p=c
    groups.append((s,p)); out=[]
    for x0,x1 in groups:
        rows=np.where(m[:,x0:x1+1].sum(1)>4)[0]; y0,y1=rows.min(),rows.max()
        cx,cy=(x0+x1)/2,(y0+y1)/2; r=max(x1-x0,y1-y0)/2+2
        out.append(im.crop((int(cx-r),int(cy-r),int(cx+r),int(cy+r))))
    return out
MED15=medals('t2')[1]           # 15년: 금색 테·흑색 바탕·송이 2개
BAND=Image.open(P+'t0.png').convert('RGB').crop((130,392,1410,606))
def band_bbox(a,x0,x1,y0,y1):
    R,G,B=[a[y0:y1,x0:x1,i].astype(int) for i in range(3)]
    green=(G>R+8)&(G>45)&(G<140); gold=(R>110)&(R-B>40)
    rows=np.where(green.sum(1)>10)[0]; ry0,ry1=rows.min(),rows.max()
    gr=np.where(gold[max(0,ry0-8):ry1+9].sum(1)>8)[0]+max(0,ry0-8)
    ry0,ry1=min(ry0,gr.min()),max(ry1,gr.max())
    cols=np.where((green|gold)[ry0:ry1+1].sum(0)>2)[0]
    return x0+cols.min(),y0+ry0,x0+cols.max()+1,y0+ry1+1
def put_band(im,box):
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0
    a=np.asarray(im).astype(float)
    lum=a[y0:y1,x0:x1].mean(axis=(0,2)); shade=np.clip(lum/np.percentile(lum,90),0.55,1.0)
    b=np.asarray(BAND.resize((w,h),Image.LANCZOS)).astype(float)*shade[None,:,None]
    band=Image.fromarray(b.astype(np.uint8))
    d=int(h*1.35); cx=x0+w//2; cy=y0+h//2
    mk=Image.new('L',(d*4,d*4),0); ImageDraw.Draw(mk).ellipse((4,4,d*4-4,d*4-4),fill=255); mk=mk.resize((d,d),Image.LANCZOS)
    im.paste(band,(x0,y0))
    # soft shadow then medal
    sh=Image.new('L',(d+6,d+6),0); ImageDraw.Draw(sh).ellipse((3,5,d+3,d+5),fill=110); sh=sh.filter(ImageFilter.GaussianBlur(2))
    im.paste(Image.new('RGB',sh.size,(0,0,0)),(cx-d//2-3,cy-d//2-3),sh)
    im.paste(MED15.resize((d,d),Image.LANCZOS),(cx-d//2,cy-d//2),mk)
def erase(im,cx,cy,r):
    a=np.array(im); box=a[cy-r:cy+r,cx-r:cx+r].astype(int)
    R,G,B=box[...,0],box[...,1],box[...,2]
    gold=(R>55)&(R-B>12)
    fab=np.median(box[~gold],axis=0)
    mm=np.asarray(Image.fromarray((gold*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1))).astype(float)[...,None]/255
    noise=np.random.default_rng(1).normal(0,2.0,box.shape)
    a[cy-r:cy+r,cx-r:cx+r]=(box*(1-mm)+(fab+noise)*mm).astype(np.uint8); return Image.fromarray(a)
# chest badge cutout from photo_medals (아랫줄 20mm 휘장)
pm=Image.open('/home/user/Army_Synopsys/proposal/v5_options/img/photo_medals.jpg').convert('RGB')
W,H=pm.size; cb=pm.crop((int(0.60*W),int(0.55*H),int(0.86*W),int(0.88*H)))
ca=np.asarray(cb).astype(int); gm=(ca[...,0]>90)&(ca[...,0]-ca[...,2]>35)
rows=np.where(gm.sum(1)>4)[0]; cols=np.where(gm.sum(0)>4)[0]
# keep the largest contiguous run (the badge), drop stray bits from neighbours
def run(ix):
    best=(0,0);s0=ix[0];p=ix[0]
    for v in list(ix[1:])+[10**9]:
        if v-p>3:
            if p-s0>best[1]-best[0]: best=(s0,p)
            s0=v
        p=v
    return best
r0,r1=run(rows); c0,c1=run(cols)
cb=cb.crop((c0-3,r0-3,c1+4,r1+4))
ca=np.asarray(cb).astype(int); alpha=np.clip((ca[...,0]-ca[...,2]-20)*6,0,255).astype(np.uint8)
CHEST=cb; CHEST_A=Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.4))
def put_chest(im,cx,cy,h):
    w=int(CHEST.width*h/CHEST.height)
    im.paste(CHEST.resize((w,h),Image.LANCZOS),(cx-w//2,cy-h//2),CHEST_A.resize((w,h),Image.LANCZOS))
S=2
CFG={'photo_1A_male':dict(bands=[(40,330,990,1060),(603,900,990,1060)],old=(290,488,20),chest=(258,428,40)),
     'photo_W1_female':dict(bands=[(150,300,670,712),(630,780,670,712)],old=(352,320,15),chest=(330,290,32))}
def put_medal(im,cx,cy,d):
    mk=Image.new('L',(d*4,d*4),0); ImageDraw.Draw(mk).ellipse((4,4,d*4-4,d*4-4),fill=255); mk=mk.resize((d,d),Image.LANCZOS)
    sh=Image.new('L',(d+8,d+8),0); ImageDraw.Draw(sh).ellipse((4,6,d+4,d+6),fill=120); sh=sh.filter(ImageFilter.GaussianBlur(3))
    im.paste(Image.new('RGB',sh.size,(0,0,0)),(cx-d//2-4,cy-d//2-4),sh)
    im.paste(MED15.resize((d,d),Image.LANCZOS),(cx-d//2,cy-d//2),mk)
for n,c in CFG.items():
    im=Image.open(f'{n}_clean.png').convert('RGB')
    im=erase(im,*c['old'])
    boxes=[band_bbox(np.asarray(im),*b) for b in c['bands']]
    im=im.resize((im.width*S,im.height*S),Image.LANCZOS)
    for bb in boxes: put_band(im,tuple(v*S for v in bb))
    x,y,d=c['chest']; put_medal(im,x*S,y*S,d*S)
    im.save(f'{n}_v3.png')
