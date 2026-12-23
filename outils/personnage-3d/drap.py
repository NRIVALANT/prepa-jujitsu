"""Vêtements simulés : le tissu tombe et plisse sur le corps en mouvement (Blender, module Cloth)."""
import struct,os
from scene import *
def pc2(path,X):
    with open(path,'wb') as f:
        f.write(b'POINTCACHE2\0'+struct.pack('<iiffi',1,X.shape[1],0.,1.,X.shape[0]));X.astype('<f4').tofile(f)
def subd(p):
    """une subdivision simple (milieux), poids compris"""
    P_,W_,F_,U_=p['P'],p['W'],p['F'],p['UV'];n=len(P_);e={};PP=[P_];WW=[W_];nf=[];nu=[];aP=[];aW=[]
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in e:e[k]=n+len(aP);aP.append((P_[a]+P_[b])/2);aW.append((W_[a]+W_[b])/2)
        return e[k]
    for q,u in zip(F_,U_):
        i=[k for k in range(4) if q[k]!=q[k-1]];q=[q[k] for k in i];u=[u[k] for k in i];m=len(q)
        c=n+len(aP);aP.append(P_[q].mean(0));aW.append(W_[q].mean(0));uc_=np.mean(u,0)
        for a in range(m):nf.append([q[a],mid(q[a],q[(a+1)%m]),c,mid(q[a-1],q[a])]);nu.append([u[a],(u[a]+u[(a+1)%m])/2,uc_,(u[a-1]+u[a])/2])
    return dict(P=np.concatenate([P_,aP]),W=np.concatenate([W_,aW]),F=np.array(nf),UV=np.array(nu),hide=p.get('hide'))
def prepare_drap(S,T_list,tmp,fps,amorce=24,pose=14,sous_pas=2,tenue=(.12,.08)):
    """T_list : poses finales, une par image. Renvoie la fonction image -> numéro d'image Blender."""
    os.makedirs(tmp,exist_ok=True);S.sc.render.fps=int(round(fps*sous_pas));S.sc.gravity=(0,0,-9.81)
    # trajectoire : repos, mise en place, puis mouvement
    M0=np.tile(np.eye(3),(len(names),1,1));o0=np.zeros((len(names),3));o0[:,2]=T_list[0][1][idx['root'],2]*0+.95
    def mel(A1,A2,u):
        M=[];
        for a,b in zip(A1[0],A2[0]):
            U,_,Vt=np.linalg.svd(a*(1-u)+b*u);D=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]);M.append(U@D@Vt)
        return M
    def suite(P_,W_,k):
        X=[]
        xa=deforme(P_,W_,(M0,o0));xb=deforme(P_,W_,T_list[0])
        for i in range(amorce):
            X.append(deforme(P_,W_,amor[i]))
        X+=[xb]*pose
        prev=xb
        for T in T_list[1:]:
            c=deforme(P_,W_,T)
            for j in range(sous_pas):X.append(prev+(c-prev)*(j+1)/sous_pas)
            prev=c
        return np.array(X)
    # mise en place articulaire (on compose rotations puis chaînes pour rester un vrai corps)
    M1,o1=T_list[0];amor=[]
    hr=H;Rl=[]
    for i in range(amorce):
        u=i/(amorce-1);u=u*u*(3-2*u);M=mel((M0,o0),(M1,o1),u);off=np.zeros((len(names),3))
        J=np.zeros((len(names),3))
        for n_,k in enumerate(names):
            pa=PAR[n_]
            if pa<0:J[n_]=(H[n_]+o0[n_])*(1-u)+(M1[n_]@H[n_]+o1[n_])*u
            else:J[n_]=J[pa]+M[pa]@(H[n_]-H[pa])
            off[n_]=J[n_]-M[n_]@H[n_]
        amor.append((np.array(M),off))
    def cache(o,P_,W_,n_):
        X=suite(P_,W_,n_);pc2(f'{tmp}/{n_}.pc2',X);m=o.modifiers.new('c','MESH_CACHE');m.cache_format='PC2';m.filepath=f'{tmp}/{n_}.pc2';m.frame_start=1;m.interpolation='NONE'
        while o.modifiers.find('c')>0:o.modifiers.move(o.modifiers.find('c'),o.modifiers.find('c')-1)
        return X
    for k,(o,p) in S.ob.items():cache(o,p['P'],p['W'],k)
    me=bpy.data.meshes.new('corps');me.from_pydata([tuple(map(float,x)) for x in CORPS['P']],[],[list(map(int,q)) for q in CORPS['F']]);oc=bpy.data.objects.new('corps',me);S.sc.collection.objects.link(oc);oc.hide_render=True
    cache(oc,CORPS['P'],CORPS['W'],'corps');cm=oc.modifiers.new('col','COLLISION');oc.collision.thickness_outer=.004;oc.collision.thickness_inner=.02;oc.collision.cloth_friction=8
    S.cloth=[]
    ob=S.ob['bas'][0]
    for k in ('bas',):
        o,p=S.ob[k];P_=p['P'];g=o.vertex_groups.new(name='pin');z=P_[:,2]
        if k=='bas':w=np.maximum(np.clip((z-.12)/.06,0,1),tenue[0])
        else:w=np.maximum(np.clip((z-.585)/.05,0,1),tenue[1]);w=np.where((np.abs(P_[:,1])>.12)&(z>.28)&(z<.6),w*np.clip((.17-np.abs(P_[:,1]))/.05,0,1)*np.clip((.36-z)/.08,0,1)+0*w,w) if not tenue[1]>.3 else w
        for i,x in enumerate(w):g.add([i],float(x),'REPLACE')
        c=o.modifiers.new('drap','CLOTH');s=c.settings;s.quality=6;s.mass=.18;s.tension_stiffness=s.compression_stiffness=18;s.shear_stiffness=6;s.bending_stiffness=.15 if k=='haut' else .35;s.air_damping=1.5;s.tension_damping=s.compression_damping=6;s.shear_damping=5;s.bending_damping=.3
        s.vertex_group_mass='pin';s.pin_stiffness=1.;s.shrink_min=-.035 if k=='haut' else -.02
        cs=c.collision_settings;cs.collision_quality=3;cs.distance_min=.004;cs.use_self_collision=False
        i=o.modifiers.find('drap');o.modifiers.move(i,1)
        nb=amorce+pose+(len(T_list)-1)*sous_pas;c.point_cache.frame_start=1;c.point_cache.frame_end=nb+1
        if k=='bas':
            m=o.modifiers.new('col','COLLISION');o.modifiers.move(o.modifiers.find('col'),2);o.collision.thickness_outer=.005;o.collision.thickness_inner=.01;o.collision.cloth_friction=4
        L_=o.modifiers.new('li','SMOOTH');L_.factor=.5;L_.iterations=3;o.modifiers.move(o.modifiers.find('li'),3 if k=='bas' else 2)
        S.cloth.append(o)
    S.sc.frame_start=1;S.sc.frame_end=nb+1
    S.f0=amorce+pose
    return lambda i:S.f0+i*sous_pas
def avance(S,f):
    while S.sc.frame_current<f:S.sc.frame_set(S.sc.frame_current+1)
