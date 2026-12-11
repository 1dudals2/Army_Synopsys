from PIL import Image, ImageFilter
import numpy as np
def clean(a, cx, cy, hw, hh):
    y0,y1,x0,x1=cy-hh,cy+hh,cx-hw,cx+hw
    box=a[y0:y1,x0:x1].astype(int)
    R,G,B=box[...,0],box[...,1],box[...,2]
    green=(G>R+6)&(G<110)
    gold=(R>G-25)&(R>60)&(R-B>18)
    if green.sum()<20: print('no green',cx,cy); return 0
    col=np.median(box[green],axis=0)
    g=np.asarray(Image.fromarray((gold*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(1)))>0
    H,W=g.shape; seen=np.zeros_like(g); keep=np.zeros_like(g)
    for sy in range(H):
        for sx in range(W):
            if g[sy,sx] and not seen[sy,sx]:
                st=[(sy,sx)]; seen[sy,sx]=True; pts=[]
                while st:
                    y,x=st.pop(); pts.append((y,x))
                    for ny,nx in ((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
                        if 0<=ny<H and 0<=nx<W and g[ny,nx] and not seen[ny,nx]: seen[ny,nx]=True; st.append((ny,nx))
                ys=[p[0] for p in pts]; xs=[p[1] for p in pts]
                if min(ys)>0 and max(ys)<H-1 and min(xs)>0 and max(xs)<W-1:
                    for p in pts: keep[p]=True
    gold=gold&keep
    m=Image.fromarray((gold*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    mk=np.asarray(m)>0
    noise=np.random.default_rng(0).normal(0,3,box.shape)
    fill=np.clip(col+noise,0,255)
    soft=np.asarray(m.filter(ImageFilter.GaussianBlur(1.2))).astype(float)[...,None]/255
    out=box*(1-soft)+fill*soft
    a[y0:y1,x0:x1]=out.astype(np.uint8); return int(mk.sum())
jobs={'photo_1A_male':[(211,268,26,13),(719,268,26,13)],'photo_W1_female':[(302,165,17,8),(632,165,17,8)]}
for n,ps in jobs.items():
    a=np.array(Image.open(f'/home/user/Army_Synopsys/proposal/v5_options/img/{n}.jpg').convert('RGB'))
    for p in ps: print(n,p,clean(a,*p))
    im=Image.fromarray(a); im.save(f'{n}_clean.png')
    im.crop((100,100,833,420)).resize((1466,640)).save(f'{n}_clean_zoom.png')
