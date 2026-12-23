"""Prépare les images de l'appli : planches de mouvements, positions fixes, photos."""
import glob,os,math,json
import numpy as np
from PIL import Image,ImageFilter
R='/home/user/r3d2/out/'
# les deux positions montrées en fixe (par défaut : première et dernière image)
FX={'uchikomi':(0,20),'saut':(10,21),'combo':(22,43),'pompeVite':(0,11),'shadow':(8,22),'corde':(0,9),'kickLent':(18,35),'montees':(0,16)}
PAS=int(os.environ.get('PAS',4)) # finesse des ombres (compression)
RAPIDES=('shadow','combo','uchikomi','saut','corde','montees','pompeVite') # joués en boucle, à leur vrai rythme
def fondu(im):
    # les ombres s'effacent avant le bord de l'image ; le bruit de calcul presque invisible est retiré
    a=np.asarray(im).copy();h,w=a.shape[:2];s=lambda n,m:(lambda v:v*v*(3-2*v))(np.clip(np.minimum(np.arange(n),np.arange(n)[::-1])/n/m,0,1))
    al=a[...,3].astype('f');noir=a[...,:3].max(2)<40;m=np.minimum.outer(s(h,.12),s(w,.12));
    # ombre adoucie : elle reste lisse et se compresse bien, sans toucher au contour du personnage
    om=noir&(al<200);fl=np.asarray(Image.fromarray(np.where(om,al,np.clip(al,0,60)).astype('uint8')).filter(ImageFilter.GaussianBlur(2)),'f');corps=np.asarray(Image.fromarray((~om).astype('uint8')*255).filter(ImageFilter.MaxFilter(5)))>0
    al=np.where(om,np.clip(np.where(corps,al,fl)-4,0,255)*1.02*m,al)
    al=np.where(om,np.round(al/PAS)*PAS,al);a[...,3]=al.clip(0,255);a[al<1]=0
    return Image.fromarray(a)
meta0=json.load(open('img/meta.json')) if os.path.exists('img/meta.json') else {};meta={}
for k in sorted(os.listdir(R)):
    if not os.path.exists(R+k+'/temps.json'):print('attend',k);continue
    t=json.load(open(R+k+'/temps.json'));n=t['n'];fs=sorted(glob.glob(R+k+'/[0-9]*.png'));assert len(fs)==n,k
    if os.path.exists(f'img/fx-{k}-1.webp') and meta0.get(k,{}).get('n')==n:meta[k]=meta0[k];continue
    ims=[fondu(Image.open(f).convert('RGBA')) for f in fs];w,h=ims[0].size;c=math.ceil(math.sqrt(n));l=math.ceil(n/c);S=Image.new('RGBA',(c*w,l*h))
    for i,b in enumerate(ims):S.paste(b,(i%c*w,i//c*h))
    S.save(f'img/pl-{k}.webp',quality=78,alpha_quality=int(os.environ.get('AQ',100)),method=4)
    for j,i in enumerate(FX.get(k,(0,n-1))):ims[i].resize((480,360),3).save(f'img/fx-{k}-{j}.webp',quality=82,alpha_quality=100,method=5)
    meta[k]=dict(c=c,l=l,n=n,**({'t':t['ms']} if k in RAPIDES else {}))
for f in glob.glob('/home/user/ph/f/*.webp'):
    o='img/ph-'+os.path.basename(f)
    if not os.path.exists(o):Image.open(f).convert('RGB').resize((640,480),3).save(o,quality=72,method=5)
json.dump(meta,open('img/meta.json','w'));print(len(meta),sum(os.path.getsize(f) for f in glob.glob('img/*'))/1e6,'Mo')
