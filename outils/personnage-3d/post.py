import os,numpy as np
from PIL import Image,ImageFilter
BG=np.array([239,238,236])/255
L=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);G=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-6)**(1/2.4)-.055)
_c={}
def net(f,fond):
    if fond not in _c:
        p=L(np.asarray(Image.open(fond).convert('RGB').filter(ImageFilter.GaussianBlur(6)),'f')/255);h,w=p.shape[:2]
        x=np.minimum(np.arange(w),np.arange(w)[::-1])/w;y=np.minimum(np.arange(h),np.arange(h)[::-1])/h
        s=lambda v:np.clip(v/.09,0,1)**2*(3-2*np.clip(v/.09,0,1));_c[fond]=(p,(s(x)[None]*s(y)[:,None])[...,None])
    p,m=_c[fond];a=L(np.asarray(Image.open(f).convert('RGB'),'f')/255);d,b=os.path.split(f);al=(np.asarray(Image.open(d+'/m'+b).split()[3],'f')/255)[...,None];h=p.shape[0];k=p[int(h*.72):int(h*.9)].mean((0,1));o=G(np.clip(a*(al/k*1.02+(1-al)/p)*L(BG),0,1));o=np.minimum(o,1)
    o=BG+(o-BG)*m
    return Image.fromarray((o*255+.5).astype('uint8'))
