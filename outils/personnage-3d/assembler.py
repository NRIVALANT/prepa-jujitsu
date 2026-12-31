"""assembler.py <dossier source> <dossier final> geste... : pose la zone calculée sur le décor fixe, bord fondu"""
import sys,os,json,glob,shutil,numpy as np
from scipy.ndimage import uniform_filter
from PIL import Image,ImageFilter
a,b=sys.argv[1:3]
for k in sys.argv[3:]:
    s,d=f'{a}/{k}',f'{b}/{k}';os.makedirs(d,exist_ok=True);F=np.asarray(Image.open(s+'/fond.png').convert('RGB'),'f');h,w=F.shape[:2]
    if os.path.exists(s+'/fond2.png'): # personnage qui se déplace : la moitié gauche vient d'un second décor, où il est à droite
        u=np.clip((np.arange(w)/w-.53)/.04,0,1)[None,:,None];F=np.asarray(Image.open(s+'/fond2.png').convert('RGB'),'f')*(1-u)+F*u
    x0,y0,x1,y1=json.load(open(s+'/zone.json'))
    X0,X1,Y0,Y1=round(x0*w),round(x1*w),round((1-y1)*h),round((1-y0)*h);r=16
    def rampe(n,u,v):
        i=np.arange(n);m=np.ones(n,'f')
        if u>0:m=np.minimum(m,(i-u-1)/r)
        if v<n:m=np.minimum(m,(v-2-i)/r)
        m=np.clip(m,0,1);return m*m*(3-2*m)
    M=np.minimum.outer(rampe(h,Y0,Y1),rampe(w,X0,X1))[...,None]
    fs=sorted(glob.glob(s+'/[0-9]*.png'));V=np.stack([(np.asarray(Image.open(f).convert('RGB'),'f')*M+F*(1-M)+.5).astype('uint8') for f in fs])
    # ce qui ne bouge pas vient de l'image médiane du geste : le grain du décor ne scintille pas
    B=np.concatenate([np.median(V[:,y:y+40],0) for y in range(0,h,40)]).astype('f');proche=abs(uniform_filter(F-B,(9,9,0))).max(2)<9;proche=np.asarray(Image.fromarray(proche.astype('uint8')*255).filter(ImageFilter.MinFilter(21)).filter(ImageFilter.GaussianBlur(3)),'f')[...,None]/255;B=F*proche+B*(1-proche)
    for f,I in zip(fs,V):
        D=abs(uniform_filter(I-B,(7,7,0))).max(2) # le grain s'annule en moyenne, un vrai changement reste
        D=np.asarray(Image.fromarray(np.clip((D-3.5)/5*255,0,255).astype('uint8')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2)),'f')[...,None]/255
        Image.fromarray((I*D+B*(1-D)+.5).astype('uint8')).save(d+'/'+os.path.basename(f),compress_level=2)
    shutil.copy(s+'/temps.json',d);print(k,'zone',round((x1-x0)*(y1-y0)*100),'%')
