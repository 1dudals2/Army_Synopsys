# 소매 확대 사진(photo_3S_sleeve)의 AI 정근장을 진행표의 15년 정근장 원본으로 바꾸고 크기를 띠 높이의 27/24배로 맞춤
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
exec(open('r5_photo_v3_composite.py').read().split("BAND=")[0])          # medals(), MED15
SRC='/home/user/Army_Synopsys/proposal/v5_options/img/photo_3S_sleeve.jpg'
a=np.asarray(Image.open(SRC).convert('RGB')).astype(float); H,W=a.shape[:2]
CX,CY=699,446.5                # 기존 정근장 중심(지름 252px)
BAND_T,BAND_B=353,547          # 띠 위·아래 금 테 바깥선(194px = 24mm)
Y,X=np.mgrid[0:H,0:W]
rep=a.copy()
# 1) 띠 줄: 원 경계에서 거울처럼 접어 옆 띠(줄기·금 테)를 이어 붙임
R=142
for y in range(BAND_T-2,BAND_B+3):
    dy=y-CY
    if abs(dy)>=R: continue
    half=np.sqrt(R*R-dy*dy); xl,xr=CX-half,CX+half
    for x in range(int(xl),int(xr)+1):
        xs=int(round(2*xl-x)) if x<CX else int(round(2*xr-x))
        rep[y,x]=a[y,min(max(xs,0),W-1)]
# 2) 띠 위 천: 같은 세로줄의 70px 위 천으로
up=(Y<BAND_T-1)&(((X-CX)**2+(Y-CY)**2)<150**2)
rep[up]=a[np.clip(Y[up]-70,0,H-1),X[up]]
# 3) 띠 아래 천(옛 그림자 포함): 같은 세로줄의 130px 아래 천으로
dn=(Y>BAND_B+1)&(((X-CX-10)/205.0)**2+((Y-CY-20)/200.0)**2<1)
rep[dn]=a[np.clip(Y[dn]+130,0,H-1),X[dn]]
mask=np.zeros((H,W)); mask[((X-CX)**2+(Y-CY)**2)<R**2]=1; mask[up]=1; mask[dn]=1
m=np.asarray(Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(float)[...,None]/255
b=(a*(1-m)+rep*m).astype(np.uint8)
im=Image.fromarray(b)
d=int(round((BAND_B-BAND_T)*27/24)); cx=CX; cy=int(round((BAND_T+BAND_B)/2))
mk=Image.new('L',(d*4,d*4),0); ImageDraw.Draw(mk).ellipse((4,4,d*4-4,d*4-4),fill=255); mk=mk.resize((d,d),Image.LANCZOS)
pad=12
sh=Image.new('L',(d+2*pad,d+2*pad),0); ImageDraw.Draw(sh).ellipse((pad,pad+4,d+pad,d+pad+4),fill=120); sh=sh.filter(ImageFilter.GaussianBlur(6))
im.paste(Image.new('RGB',sh.size,(0,0,0)),(cx-d//2-pad,cy-d//2-pad),sh)
im.paste(MED15.resize((d,d),Image.LANCZOS),(cx-d//2,cy-d//2),mk)
im.save('photo_3S_sleeve_v2.png'); print('medal d',d,'band',BAND_B-BAND_T,'ratio',round(d/(BAND_B-BAND_T),3))
W2,H2=im.size; im.crop((int(.04*W2),int(.3*H2),int(.96*W2),int(.68*H2))).save('s3_crop_v2.png')
Image.fromarray(b).crop((540,300,860,600)).save('s3_hole.png')
