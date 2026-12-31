"""Simule le short une seule fois par geste et garde la forme du tissu pour chaque image : python3 tissu.py <geste> [bas haut]
Le geste est rejoué un peu après la fin : les premières images reprennent ce second passage, pour que la boucle se referme sans à-coup."""
import sys,os,shutil
from scene import *
from mouv import *
from drap import prepare_drap,avance
TENUE={'auSol':(.6,.35),'lever':(.8,.5),'squatChaise':(.8,.5),'squatLent':(.8,.5),'papillon':(1.,.75),'hanches':(.3,.1),'kickLent':(.3,.1),'fenteBasse':(.25,.15)}
def ecart(X,T):
    """distance signée au corps (négative : dans le corps)"""
    from scipy.spatial import cKDTree
    C_=deforme(CORPS['P'],CORPS['W'],T);F_=np.array([q[:4] for q in CORPS['F']]);n=np.zeros_like(C_);a=np.cross(C_[F_[:,2]]-C_[F_[:,0]],C_[F_[:,3]]-C_[F_[:,1]])
    for k in range(4):np.add.at(n,F_[:,k],a)
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;d,i=cKDTree(C_).query(X);return ((X-C_[i])*n[i]).sum(1),C_[i],n[i]
def simuler(key,ten=None,sp=None):
    import main as fm,gestes as gl,rig
    if key in fm.MAIN or key in gl.LENTS or key in ('uchikomi','pompeVite','corde','combo','bulgare','souleve','pontUne','sautLongueur','tirageLourd','tirageUn','pompeElas','poingElas','gainageSac','kickElas','kickVite','ecart','accel','cercles','auSol'):rig.SOLIDE.append(1)
    ps,ms=images(key);sol=[solve(p)[0] for p in ps];n=len(sol);m=0 if key=='sautLongueur' else min(12,n//2);cor=3 if key=='corde' else 1
    S=Studio(64,48,1,drap=True);DR=f'/tmp/dr_{key}_{os.getpid()}';L=sol*cor+sol[:m]
    f=prepare_drap(S,L,DR,1000/np.median(ms),sous_pas=sp or (3 if key in RAP else 2),tenue=ten or TENUE.get(key,(.5,.14) if key in RAP else (.3,.12)))
    o,p=S.ob['bas'];
    for k in ('peau','haut','cuis','yeux','cheveux','cils','sourcils'):
        if k in S.ob:S.ob[k][0].hide_viewport=True
    for md in o.modifiers:
        if md.type in('SOLIDIFY','SUBSURF'):md.show_viewport=False
    S.sc.frame_set(1);X=[]
    for i in range(len(L)):
        avance(S,f(i));e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);X.append(v.reshape(-1,3));e.to_mesh_clear()
    shutil.rmtree(DR,ignore_errors=True);X=np.array(X)
    Y=X[(cor-1)*n:cor*n].copy() if cor>1 else X[:n].copy()
    for i in range(m):u=i/m;u=u*u*(3-2*u);Y[i]=X[cor*n+i]*(1-u)+Y[i]*u
    return p,sol,Y,ms
if __name__=='__main__':
    k=sys.argv[1];t=tuple(map(float,sys.argv[2:4])) or None;p,sol,Y,ms=simuler(k,t);os.makedirs('tis',exist_ok=True);np.savez_compressed(f'tis/{k}{"_"+"_".join(sys.argv[2:4]) if t else ""}.npz',Y=Y.astype('f'))
    dep=[];pr=[]
    for T,y in zip(sol,Y):
        s=deforme(p['P'],p['W'],T);dep.append(np.linalg.norm(y-s,axis=1));d,_,_=ecart(y,T);pr.append(d)
    dep=np.array(dep);pr=np.array(pr);print(k,t,'n',len(Y),'écart max/image (cm)',(dep.max(1)*100).round()[::max(1,len(Y)//10)],'moy',(dep.mean()*100).round(1),'| sommets dans le corps >1 cm (%)',((pr<-.01).mean(1)*100).round(1)[::max(1,len(Y)//10)],'| raccord cm',(np.linalg.norm(Y[0]-Y[-1],axis=1).max()*100).round(1))
