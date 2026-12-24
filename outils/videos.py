"""Transforme les images calculées (personnage-3d/rendu.py) en vidéos pour l'appli, une par thème, et en positions fixes.
   python3 videos.py [gestes...]   DOSSIERS=a:b (où chercher les images)   WEBM=dossier (copie VP9 pour les tests)"""
import json,os,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image,ImageFilter
R=os.environ.get('DOSSIERS','/home/user/r3d2/out6:/home/user/r3d2/out4:/home/user/r3d2/out3:/home/user/r3d2/out2').split(':')
FONDS=dict(clair=((237,241,246),(185,197,212)),sombre=((179,191,207),(123,139,161))) # mêmes dégradés que --clair dans style.css
# position montrée dans les listes : instant du geste, en part de la durée
FIXE=dict(squatChaise=.55,leverVite=.03,squatLent=.45,fente=.45,pont=.45,pontVite=.25,pompe=.45,tirage=.42,tirageVite=.25,gainage=0,lateral=.5,hanches=.3,genouElas=.45,jambeCote=.45,kickLent=.45,fenteBasse=.5,papillon=.5,epaules=.45,shadow=.2,combo=.29,uchikomi=.45,saut=.2,corde=0,montees=.33,pompeVite=.28)
# variantes : mêmes images, autre rythme. (geste d'origine, [(jusqu'à l'instant en s, vitesse)])
VAR=dict(squatLent=('squatLent',[(2.35,.75),(99,.8)]),leverVite=('lever',[(1.4,1.9),(1.9,.8),(3.65,.85),(99,.6)]),pontVite=('pontNu',[(99,1.)]),tirageVite=('tirage',[(.95,2.4),(1.55,2.),(2.9,.9),(99,.6)]))
def fondu(im):
    """les ombres s'effacent avant le bord de l'image, et le bruit de calcul presque invisible est retiré"""
    a=np.asarray(im).copy();h,w=a.shape[:2];s=lambda n,m:(lambda v:v*v*(3-2*v))(np.clip(np.minimum(np.arange(n),np.arange(n)[::-1])/n/m,0,1).astype('f'))
    al=a[...,3];om=(a[...,:3].max(2)<40)&(al<200);m=np.minimum.outer(s(h,.12),s(w,.12))
    fl=np.asarray(Image.fromarray(np.where(om,al,np.minimum(al,60))).filter(ImageFilter.GaussianBlur(2)),'f')
    corps=np.asarray(Image.fromarray((~om).astype('uint8')*255).filter(ImageFilter.MaxFilter(5)))>0
    a[...,3]=np.where(om,np.clip(np.where(corps,al,fl)-4,0,255)*1.02*m,al).clip(0,255);a[a[...,3]<1]=0
    return Image.fromarray(a)
def fond(c,w,h):
    """linear-gradient(165deg, …) du style, avec un grain d'un demi-niveau contre les bandes"""
    t=np.radians(165);dx,dy=np.sin(t),-np.cos(t);y,x=np.mgrid[:h,:w].astype('f');L=abs(w*dx)+abs(h*dy);u=(((x+.5-w/2)*dx+(y+.5-h/2)*dy)/L+.5)[...,None]
    g=np.random.default_rng(1).random((h,w,1))-.5;a,b=(np.array(v,'f') for v in c);return Image.fromarray((a+(b-a)*u+g+.5).clip(0,255).astype('uint8'))
def encoder(fs,ms,sortie):
    """chaque image garde sa durée exacte"""
    with tempfile.NamedTemporaryFile('w',suffix='.txt',delete=False) as l:
        l.write('ffconcat version 1.0\n'+''.join(f"file '{f}'\noption framerate 1000\nduration {m/1000:.5f}\n" for f,m in zip(fs,ms))+f"file '{fs[0]}'\noption framerate 1000\n")
    # la première image, répétée à la fin, donne sa durée à la dernière et raccorde la boucle
    com=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',l.name,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-fps_mode','vfr','-frames:v',str(len(fs)+1),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-threads','2']
    com+=(['-c:v','libvpx-vp9','-crf','34','-b:v','0','-cpu-used','4'] if sortie.endswith('.webm') else ['-c:v','libx264','-profile:v','high','-preset','slow','-crf','21','-tune','animation','-aq-mode','3','-g','60','-movflags','+faststart','-video_track_timescale','30000'])
    subprocess.run(com+[sortie],check=True);os.unlink(l.name)
def faire(k):
    src,rythme=VAR.get(k,(k,[(9e9,1.)]));d=next((f'{r}/{src}' for r in R if os.path.exists(f'{r}/{src}/temps.json')),None)
    if not d:return k+' : pas encore calculé'
    t=json.load(open(d+'/temps.json'));n=t['n'];src_=[f'{d}/{i:03d}.png' for i in range(n)]
    if not all(map(os.path.exists,src_)):return k+' : images manquantes'
    ms=[];x=0
    for m in t['ms']:ms.append(m/next(v for j,v in rythme if x/1000<j-1e-3));x+=m
    ti=np.cumsum([0]+ms[:-1])/sum(ms);fixe=int(np.argmin(abs(ti-FIXE.get(k,.5))))
    with tempfile.TemporaryDirectory() as tmp:
        F={}
        for i,f in enumerate(src_):
            im=fondu(Image.open(f).convert('RGBA'))
            if i==0 or i==fixe:
                for j in [0]*(i==0)+[1]*(i==fixe):im.resize((640,480),3).save(f'img/fx-{k}-{j}.webp',quality=82,alpha_quality=100,method=5)
            for nom,c in FONDS.items():
                if nom not in F:F[nom]=fond(c,*im.size)
                o=F[nom].copy();o.paste(im,(0,0),im);o.save(f'{tmp}/{nom}{i:03d}.png',compress_level=1)
        r=1 if sum(ms)>2300 else round(6000/sum(ms));ms=ms*r # gestes courts répétés : certains téléphones marquent un temps à chaque reprise de la vidéo
        for nom in FONDS:
            fs=[f'{tmp}/{nom}{i:03d}.png' for i in range(n)]*r;encoder(fs,ms,f'videos/{k}-{nom}.mp4')
            if os.environ.get('WEBM'):encoder(fs,ms,f"{os.environ['WEBM']}/{k}-{nom}.webm")
    return f"{k} : {n} images, {sum(ms)/1000:.2f} s, {sum(os.path.getsize(f'videos/{k}-{c}.mp4') for c in FONDS)//1000} ko"
if __name__=='__main__':
    os.makedirs('videos',exist_ok=True)
    with ThreadPoolExecutor(int(os.environ.get('FILS',2))) as p:
        for r in p.map(faire,sys.argv[1:] or list(FIXE)):print(r,flush=True)
