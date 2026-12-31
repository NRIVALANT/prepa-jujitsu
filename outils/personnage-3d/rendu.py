import sys,os,time,json
from scene import *
from mouv import *
def props(S,X,O,R,pr,i,n,p,ela=None):
    import nouveaux as nv;nv.props(S,O,R,pr,i,n,p)
    if ela is not None:
        import elastique as el
        for k in range(9):
            if f'X{k}' in ela:S.tmp.append(el.ruban(S,ela[f'X{k}'][i].astype(float),ela[f'N{k}'][i].astype(float),float(ela[f'l{k}']),bool(ela[f'f{k}'])))
        pr=[q for q in pr if q not in('ancre','mains','pied','bande','bande2','boucle')]
    main=lambda s:O['wrist.'+s]+R['wrist.'+s]@REST['hand'+s]@A(.075,.02,0)
    t=S.tmp
    if 'pied' in pr:
        for s in 'LR':
            m=main(s);f=O['foot.'+s];g=R['wrist.'+s]
            k_=O['lowerleg01.'+s];q=A(f[0]+.10,f[1]+S1[s]*.065,.012);u=np.clip((k_[2]-q[2])/(m[2]-q[2]),.2,.8);mi=q+(m-q)*u;mi[1]=k_[1]+S1[s]*.095
            t.append(S.tube([(f[0]+.10,f[1]-S1[s]*.05,.008),q],.006));t.append(S.tube([q,mi,m],.006));t.append(S.tube([m,m+A(-.01,0,.03)],.006))
    if 'bande' in pr:
        l=O['lowerleg01.L'];r_=O['lowerleg01.R'];hl=O['upperleg01.L'];hr=O['upperleg01.R'];c=(l*.78+hl*.22+r_*.78+hr*.22)/2;d=nrm(l-hl);u=nrm(np.cross(Y,d));w=np.linalg.norm(l-r_)/2+.075
        q=[]
        for z in np.linspace(0,2*np.pi,33):
            co,si=np.cos(z),np.sin(z);q.append(c+Y*w*np.sign(co)*abs(co)**.45+u*.088*np.sign(si)*abs(si)**.6)
        for o in (-.014,0,.014):t.append(S.tube([v+d*o for v in q],.009))
    if 'boucle' in pr:
        g=lambda s,*v:O['foot.'+s]+R['foot.'+s]@A(*v)
        t.append(S.tube([g('L',.10,-.045,-.05),g('L',.10,-.05,-.035),g('R',.10,.055,-.03),g('R',.10,.045,.012),g('R',.10,0,.032),g('R',.10,-.045,.012),g('R',.10,-.055,-.03),g('L',.10,.05,-.04),g('L',.10,.045,-.055)],.0065))
    if 'bande2' in pr:
        q_={s:O['lowerleg01.'+s]*.78+O['upperleg01.'+s]*.22 for s in 'LR'};c=(q_['L']+q_['R'])/2;e=nrm(q_['R']-q_['L']);w=np.linalg.norm(q_['R']-q_['L'])/2+.07
        d=O['lowerleg01.L']+O['lowerleg01.R']-O['upperleg01.L']-O['upperleg01.R'];d=nrm(d-e*(d@e));u=nrm(np.cross(e,d));ra=.082;w-=.07
        q=[c+e*w+(e*np.cos(z)+u*np.sin(z))*ra for z in np.linspace(-np.pi/2,np.pi/2,17)]+[c-e*w+(-e*np.cos(z)-u*np.sin(z))*ra for z in np.linspace(-np.pi/2,np.pi/2,17)];q.append(q[0])
        for o in (-.014,0,.014):t.append(S.tube([v+d*o for v in q],.009))
    if 'ancre' in pr:
        k=A(1.12,0,1.28)
        for s in 'LR':
            m=main(s)
            if p['yaw']>60:
                sp=O['upperarm01.'+s]+A(.03,0,.085);t.append(S.tube([k,sp,sp+(m-sp)*.4+A(-.02,0,.03),m],.006,smooth=True))
            else:t.append(S.tube([k,m],.006))
    if 'mains' in pr:t.append(S.tube([main('L'),main('R')],.007))
    if 'corde' in pr:
        f=2*np.pi*(i/n)+np.pi;L,R_=main('L'),main('R');c=(L+R_)/2;q=[]
        for z in np.linspace(-1,1,41):
            rr=(1-abs(z)**3.2)*(c[2]-.012 if np.cos(f)>.3 else 1.02);q.append(c+Y*(-z*(abs(L[1]-c[1])+.16*(1-z*z)))+rr*A(np.sin(f),0,-np.cos(f)))
        for v in q:v[2]=max(v[2],.01)
        t.append(S.tube(q,.0055,'noir'))
def fixe(S,pr):
    pts=[]
    if 'chaise' in pr:
        x=-.65 if 'loin' in pr else -.44 # loin : le bord de l'assise passe sous la cheville
        S.box((x,0,.435),(.42,.42,.03));S.box((x-.20,0,.80),(.02,.40,.16))
        for i in (-1,1):
            for j in (-1,1):S.box((x+i*.19,j*.19,.21),(.03,.03,.42))
            S.box((x-.20,i*.19,.63),(.025,.03,.42))
        pts=[(x-.22,-.2,0),(x-.22,.2,.88)]
    if 'ancre' in pr:S.box((1.15,0,1.6),(.10,.10,3.2),'bois',.006);pts=[(1.17,-.05,0),(1.17,0,1.5)]
    if 'corde' in pr:pts=[(0,0,2.06)]
    if 'mur' in pr:S.box((.13,.64,1.1),(.10,.05,2.2),'bois');pts=[]
    if 'poteau' in pr:S.box((.54,-.08,1.1),(.05,.10,2.2),'bois');pts=[]
    if 'coussin' in pr:S.box((.02,-.11,.02),(.34,.26,.04),'mur',.018)
    return pts
if __name__=='__main__':
    VITE=bool(os.environ.get('VITE'));key=sys.argv[1];lar=int(sys.argv[2]) if len(sys.argv)>2 else (720 if len(images(key)[0])<=30 else 640);pas=int(sys.argv[3]) if len(sys.argv)>3 else 1
    import main as fm,rig
    import gestes as gl,nouveaux as nv
    if key in fm.MAIN or key in gl.LENTS or key in ('uchikomi','pompeVite','corde','combo','bulgare','souleve','pontUne','sautLongueur','tirageLourd','tirageUn','pompeElas','poingElas','gainageSac','kickElas','kickVite','ecart','accel','cercles','auSol'):rig.SOLIDE.append(1)
    ps,ms=images(key);qp=os.environ.get('POSE');ps=[ps[int(qp)]]*3 if qp else ps;ms=ms[:3] if qp else ms;pr=SEQ[key][1];S=Studio(lar,lar*3//4,int(os.environ.get('SPP',12)),drap=not VITE)
    if os.environ.get('DOJO'):
        import decor;decor.dojo(S)
    extra=fixe(S,pr);nv.prepare(S,key);extra=extra+nv.fixe(S,pr);sol=[solve(p) for p in ps]
    pts=np.concatenate([deforme(CORPS['P'][::9],CORPS['W'][::9],x[0]) for x in sol]+([np.array(extra,float)] if extra else [])+nv.points(pr,sol));S.fit(pts)
    if os.environ.get('DOJO'):
        c=pts.mean(0);S.fit(pts,el=5);decor.optique(S,c)
    out=os.environ.get('SORTIE','/home/user/r3d2/out')+'/'+key;os.makedirs(out,exist_ok=True)
    tour,nt=map(int,os.environ.get('TOUR','0/1').split('/')) # TOUR=1/4 : une image sur quatre, pour calculer à plusieurs
    tis=None if VITE else np.load(f'/home/user/r3d2/tis/{key}.npz')['Y'];assert VITE or len(tis)==len(ps) # forme du short, simulée avant par tissu.py
    fe=f'/home/user/r3d2/ela/{key}.npz';ela=dict(np.load(fe)) if os.path.exists(fe) else None
    if os.environ.get('ZONE'): # décor fixe calculé une fois (fond.png), puis seulement la zone du personnage et de ses ombres ; assembler.py réunit les deux
        from bpy_extras.object_utils import world_to_camera_view as wc
        from mathutils import Vector
        P_=[pts];
        if 'corde' in pr:P_.append(np.array([(x,y,z) for x in (-1.1,1.1) for y in (-.4,.4) for z in (.3,1.6)]))
        P_=np.concatenate(P_);G_=[P_]
        for l,ra in (((2.6,-2.6,3.0),1.05),((-2.8,2.4,2.6),.7)):
            l=np.array(l);q=pts[pts[:,2]<2.];t=l[2]/(l[2]-q[:,2]);q=l+(q-l)*t[:,None];G_.append(q[np.linalg.norm(q[:,:2],axis=1)<ra])
        S.sc.view_layers[0].update();uv=np.array([wc(S.sc,S.cam,Vector(q))[:2] for q in np.concatenate(G_)]);a,b=uv.min(0)-.05,uv.max(0)+.05;a=np.clip(a,0,1);b=np.clip(b,0,1)
        if tour==0:
            json.dump([*map(float,a),*map(float,b)],open(out+'/zone.json','w'))
            f0=int(os.environ.get('FONDPOSE',0));T,O,R=sol[f0];S.pose(T);VITE or S.tissu(tis[f0]);S.clear();props(S,None,O,R,pr,f0,len(ps),ps[f0],ela);n_=S.sc.cycles.samples;S.sc.cycles.samples=256;S.sc.cycles.adaptive_threshold=.015;os.path.exists(out+'/fond.png') or S.render(out+'/fond.png');S.sc.cycles.samples=n_;S.sc.cycles.adaptive_threshold=.04
        r_=S.sc.render;r_.use_border=True;r_.use_crop_to_border=False;r_.border_min_x,r_.border_min_y=a;r_.border_max_x,r_.border_max_y=b
    for i in range(0,min(len(ps),int(os.environ.get('MAXI',999))),pas):
        if (i//pas)%nt!=tour or (os.environ.get('ZONE') and os.path.exists(f'{out}/{i:03d}.png')):continue # reprise après une coupure
        T,O,R=sol[i];S.pose(T);VITE or S.tissu(tis[i]);S.clear();props(S,None,O,R,pr,i,len(ps),ps[i],ela);t0=time.time();S.render(f'{out}/{i:03d}.png')
    json.dump(dict(n=len(ps),ms=[round(x) for x in ms]),open(out+'/temps.json','w'))
