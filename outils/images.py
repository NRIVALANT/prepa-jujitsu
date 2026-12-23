"""Prépare les images de l'appli : planches de mouvements, positions fixes, photos."""
import glob,os,math,json,sys
sys.path.insert(0,'/home/user/r3d')
import numpy as np
from post import net
from PIL import Image
R='/home/user/r3d/out/';FX={'uchikomi':(0,17),'saut':(0,7),'combo':(18,41),'pompeVite':(0,8),'shadow':(0,6),'corde':(0,8),'kickLent':(8,16)}
ATT=dict(squatChaise=16,lever=15,squatLent=16,fente=16,pont=13,pontNu=13,pompe=14,pompeVite=23,tirage=15,gainage=7,lateral=15,corde=17,shadow=27,uchikomi=18,saut=21,combo=42,montees=17,hanches=19,epaules=17,genouElas=15,jambeCote=15,kickLent=17,fenteBasse=13,papillon=13)
meta0=json.load(open('img/meta.json')) if os.path.exists('img/meta.json') else {}
def teinter(im):
    # fond ramené au blanc (il prend la teinte de la page), tenue sombre virée au bleu indigo
    a=np.asarray(im,'f')/np.array([239,238,236],'f');l=a.mean(2,keepdims=True);s=a.max(2,keepdims=True)-a.min(2,keepdims=True)
    w=np.clip((.6-l)/.35,0,1)*np.clip(1.6-s/.1,0,1);a=a*(1-w)+w*l*np.array([.80,1.02,1.46],'f')
    return Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8'))
bg=(255,255,255);meta={}
for k in sorted(os.listdir(R)):
    fs=sorted(glob.glob(R+k+'/[0-9]*.png'));n=len(fs)
    if os.path.exists(f'img/fx-{k}-1.webp') and meta0.get(k,{}).get('n')==n:meta[k]=meta0[k];continue
    if not ATT.get(k)==n:print('attend',k,n);continue
    w,h=(720,540) if n<=27 else (560,420);c=math.ceil(math.sqrt(n));l=math.ceil(n/c)
    S=Image.new('RGB',(c*w,l*h),bg);ims=[]
    for i,f in enumerate(fs):
        b=teinter(net(f,R+k+'/fond.png'));ims.append(b);S.paste(b.resize((w,h),3) if b.size!=(w,h) else b,(i%c*w,i//c*h))
    S.save(f'img/pl-{k}.webp',quality=82,method=4)
    for j,i in enumerate(FX.get(k,(0,n-1))):ims[i].resize((480,360),3).save(f'img/fx-{k}-{j}.webp',quality=80,method=5)
    meta[k]=dict(c=c,l=l,n=n)
for f in glob.glob('/home/user/ph/f/*.webp'):Image.open(f).convert('RGB').resize((640,480),3).save('img/ph-'+os.path.basename(f),quality=72,method=5)
json.dump(meta,open('img/meta.json','w'));print(len(meta),sum(os.path.getsize(f) for f in glob.glob('img/*'))/1e6,'Mo')
