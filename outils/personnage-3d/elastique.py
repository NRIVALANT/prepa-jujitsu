"""Élastiques : une bande plate, tendue, qui s'enroule sur le corps au lieu de le traverser, et qui le suit d'une image à l'autre.
python3 elastique.py <geste> écrit ela/<geste>.npz, lu par rendu.py. Le chemin le plus court est cherché sans jamais entrer dans le corps ;
là où la bande touche la peau ou le tissu, elle est entraînée par la surface (frottement)."""
import sys,os
import bpy
from mathutils.bvhtree import BVHTree
from scene import *
from mouv import *
EPS=.005
def main_(k):return k.startswith(('wrist','finger','metacarpal','lowerarm02'))
_M=np.array([main_(k) for k in names]);W_M=CORPS['W'][:,_M].sum(1)
MOLLET=np.zeros(200000,bool);MOLLET[:len(CORPS['W'])]=CORPS['W'][:,[k.startswith(('lowerleg','foot','toe')) for k in names]].sum(1)>.5
F_SANS=np.array([q for q in CORPS['F'] if W_M[q].max()<.25]) # le corps sans les mains, qui tiennent la bande
def tri(F):F=np.asarray(F);return np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
TC=tri(F_SANS);TH=tri(PIECES['haut']['F'])
class Corps:
    def __init__(s,T,bas=None,Fb=None):
        X=[deforme(CORPS['P'],CORPS['W'],T),deforme(PIECES['haut']['P'],PIECES['haut']['W'],T)];t=[TC,TH+len(X[0])]
        if bas is not None:t.append(Fb+len(X[0])+len(X[1]));X.append(bas)
        s.V=np.concatenate(X);s.t=np.concatenate(t);s.b=BVHTree.FromPolygons(s.V.tolist(),s.t.tolist())
    def sortir(s,X,ep=EPS):
        """repousse les points hors du corps ; renvoie aussi la normale et le triangle touché"""
        N=np.zeros_like(X);C=np.full(len(X),-1);Y=X.copy()
        for i,x in enumerate(X):
            l,n,j,d=s.b.find_nearest(x.tolist(),.14)
            if l is None:continue
            l=np.array(l);n=np.array(n);h=(x-l)@n
            if h<ep:
                Y[i]=l+n*ep if d<ep*3 or h<0 else x+n*(ep-h);C[i]=j;N[i]=n
            elif h<ep*1.6:C[i]=j;N[i]=n
        return Y,N,C
def bary(P_,a,b,c):
    v0,v1,v2=b-a,c-a,P_-a;d00=(v0*v0).sum(1);d01=(v0*v1).sum(1);d11=(v1*v1).sum(1);d20=(v2*v0).sum(1);d21=(v2*v1).sum(1);D=d00*d11-d01*d01+1e-15
    v=(d11*d20-d01*d21)/D;w=(d00*d21-d01*d20)/D;return np.stack([1-v-w,v,w],1)
def tendre(X,corps,fixe,n=60,ferme=False,plan=None,glisse=.07):
    """raccourcit la bande, points de fixe tenus, sans entrer dans le corps"""
    C=np.full(len(X),-1);N=np.zeros_like(X)
    for it in range(n):
        m=(np.roll(X,1,0)+np.roll(X,-1,0))/2-X
        m[fixe]=0;t=C>=0
        if t.any():
            nn=(m[t]*N[t]).sum(1,keepdims=True)*N[t];m[t]=nn+(m[t]-nn)*glisse
        Y=X+m*.9
        if plan is not None:c,d=plan;Y=Y-np.outer((Y-c)@d,d)
        Y2,N,C=corps.sortir(Y);Y2[fixe]=X[fixe];X=Y2
    return X,N,C
def droit(X,C,fixe):
    """entre deux appuis, une bande tendue est droite"""
    t=(C>=0);t[list(fixe)]=True;b=np.where(t)[0];o=X.copy()
    for a,e in zip(b,b[1:]):
        if e-a>2:u=np.linspace(0,1,e-a+1)[:,None];o[a:e+1]=X[a]*(1-u)+X[e]*u
    return o
def egaliser(X,fixe):
    """répartit les points régulièrement entre les points tenus"""
    b=sorted(set(fixe)|{0,len(X)-1});o=X.copy()
    for a,e in zip(b,b[1:]):
        if e-a<2:continue
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X[a:e+1],axis=0),axis=1))];u=np.linspace(0,s[-1],e-a+1)
        for k in range(3):o[a:e+1,k]=np.interp(u,s,X[a:e+1,k])
    return o
def poing(O,R,s):
    """prise : creux du poing (au milieu des doigts repliés) et direction du pouce"""
    J=[O[f'finger{f}-{k}.{s}'] for f in (2,3,4,5) for k in (1,2,3)];p=O['wrist.'+s];b=np.mean([O[f'finger{f}-1.{s}'] for f in (3,4)],0)
    return (np.mean(J,0)*.8+(p+(b-p)*.72)*.2),nrm(O['finger2-2.'+s]-O['finger5-2.'+s])
# --- chemins : liste des points de passage (points tenus), à chaque instant ---
ANC=A(1.09,0,1.28)
def trace(seg,n):
    """points de passage [P0,P1,...] et nombre de points par tronçon"""
    lib=[len(q)>3 for q in seg];seg=[np.array(q,float)[:3] for q in seg]
    X=[seg[0]];f=[0]
    for a,b,m,l in zip(seg,seg[1:],n,lib[1:]):
        X+=[a+(b-a)*(i+1)/m for i in range(m)];l or f.append(len(X)-1)
    return np.array(X),f
def bandes(key,p,O,R):
    """renvoie [(points de passage, nb par tronçon, largeur, fermé, plan)]"""
    pr=SEQ[key][1];o=[]
    import nouveaux;o+=nouveaux.bandes(key,p,O,R)
    def bout(s):
        g,c=poing(O,R,s);b=g-c*.05;return [g+c*.048,g-c*.045,g-c*.085]
    if 'ancre' in pr:
        for s in 'LR':
            y=S1[s]*.02;o.append(([ANC+A(0,y,0)]+bout(s),[74,4,3],.024,False,None))
    if 'mains' in pr:
        a,b=bout('L'),bout('R');o.append((a[::-1]+b,[3,4,28,4,3],.024,False,None))
    if 'pied' in pr:
        q=[]
        for s in 'LR':
            f=O['foot.'+s];Rf=R['foot.'+s];x=Rf@A(1,0,0);x[2]=0;x=nrm(x);y=np.cross(Z,x)*S1[s];c=f+x*.075;c[2]=.004;q.append((c+y*.052+Z*.004,c-y*.05))
        o.append((bout('L')[::-1]+[q[0][0],q[0][1],q[1][1],q[1][0]]+bout('R'),[3,4,54,5,8,5,54,4,3],.024,False,None))
    def capsule(a,b,d,r,n=36):
        """boucle lâche autour de deux membres, dans le plan perpendiculaire à d"""
        e=nrm(b-a);d=nrm(d-e*(d@e));u=np.cross(e,d);z=np.linspace(-np.pi/2,np.pi/2,n//3)
        q=[b+(e*np.cos(w)+u*np.sin(w))*r for w in z];h=[a+(-e*np.cos(w)-u*np.sin(w))*r for w in z];m=n//6
        q+=[q[-1]+(h[0]-q[-1])*(i+1)/(m+1) for i in range(m)];h+=[h[-1]+(q[0]-h[-1])*(i+1)/(m+1) for i in range(m)]
        return np.array(q+h),(a,d)
    if 'bande' in pr or 'bande2' in pr:
        h_=.36 if 'bande' in pr else .24 # genoux pliés : plus haut, pour ne pas toucher les mollets
        q_={s:O['lowerleg01.'+s]*(1-h_)+O['upperleg01.'+s]*h_ for s in 'LR'};d=O['lowerleg01.L']+O['lowerleg01.R']-O['upperleg01.L']-O['upperleg01.R']
        X,pl=capsule(q_['L'],q_['R'],nrm(d),.125,72);o.append((X,None,.05,True,pl))
    if 'boucle' in pr:
        g=lambda s:O['foot.'+s]+R['foot.'+s]@A(.085,0,-.01);d=nrm(nrm(R['foot.L']@A(1,0,0))+nrm(R['foot.R']@A(1,0,0)))
        X,pl=capsule(g('L'),g('R'),d,.085,72);o.append((X,None,.04,True,pl))
    return o
def enveloppe(K,zone,plan,l,m=96,ep=.0025,sans=False):
    """boucle tendue autour de deux membres : contour convexe de leur section, sur la largeur de la bande"""
    from scipy.spatial import ConvexHull
    from scipy.spatial import Delaunay
    c,d=plan;e=zone[len(zone)//6]-c;e=e-d*(e@d);e=nrm(e);w=np.cross(d,e);q=(K.V-c);h=q@d;P2=np.stack([q@e,q@w],1);Z2=np.stack([(zone-c)@e,(zone-c)@w],1)
    pts=[]
    for t in np.linspace(-l*.5,l*.5,5):
        A_=K.t[~MOLLET[K.t].any(1)] if sans else K.t;hh=h[A_]-t
        for i,j in ((0,1),(1,2),(2,0)):
            x=hh[:,i]*hh[:,j]<0;u=(hh[x,i]/(hh[x,i]-hh[x,j]))[:,None];pts.append(P2[A_[x,i]]*(1-u)+P2[A_[x,j]]*u)
    pts=np.concatenate(pts);pts=pts[Delaunay(Z2).find_simplex(pts)>=0];H=pts[ConvexHull(pts).vertices]
    a=np.linspace(0,2*np.pi,m,endpoint=False);R=np.r_[H,H[:1]];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=1))]
    g=(R[:-1]+R[1:]).T@np.diff(s)/2/s[-1] # départ de la boucle : toujours dans la même direction
    fin=np.linspace(0,s[-1],2000,endpoint=False);F=np.stack([np.interp(fin,s,R[:,z]) for z in (0,1)],1);k=np.argmin(abs(np.arctan2(F[:,1]-g[1],F[:,0]-g[0])));F=np.roll(F,-k,0)[(np.arange(m)*2000)//m]
    for _ in range(2):F=(np.roll(F,1,0)+2*F+np.roll(F,-1,0))/4
    T=np.roll(F,-1,0)-np.roll(F,1,0);T/=np.linalg.norm(T,axis=1,keepdims=True);n=np.stack([T[:,1],-T[:,0]],1);n*=np.sign(((F-g)*n).sum());F=F+n*ep
    X=c+F[:,[0]]*e+F[:,[1]]*w;N=n[:,[0]]*e+n[:,[1]]*w;X[:,2]=np.maximum(X[:,2],.003);return X,N,np.zeros(m,int)
def normales(X,N,C,ferme):
    """la bande est à plat là où elle touche ; ailleurs elle se vrille doucement"""
    T=np.gradient(X,axis=0) if not ferme else np.roll(X,-1,0)-np.roll(X,1,0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    t=C>=0;M=np.where(t[:,None],N,0.)
    if not t.any():
        r=np.cross(T,Y);M=np.where(np.linalg.norm(r,axis=1,keepdims=True)>.2,r,Z)
    for _ in range(250):
        M2=(np.roll(M,1,0)+np.roll(M,-1,0))/2
        if not ferme:M2[0]=M[1];M2[-1]=M[-2]
        M=np.where(t[:,None],M*.7+M2*.3,M2)
    M-=T*(M*T).sum(1,keepdims=True);M/=np.linalg.norm(M,axis=1,keepdims=True)+1e-9;return M
def ruban(S,X,N,l,ferme=False,ep=.0028,m='ela'):
    """maillage de la bande : section rectangulaire"""
    T=np.gradient(X,axis=0) if not ferme else np.roll(X,-1,0)-np.roll(X,1,0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;L=np.cross(T,N);n=len(X)
    v=np.stack([X+L*l/2-N*ep/2,X+L*l/2+N*ep/2,X-L*l/2+N*ep/2,X-L*l/2-N*ep/2],1).reshape(-1,3);f=[]
    for i in range(n if ferme else n-1):
        j=(i+1)%n
        for k in range(4):f.append((4*i+k,4*j+k,4*j+(k+1)%4,4*i+(k+1)%4))
    if not ferme:f+=[(0,1,2,3),(4*n-1,4*n-2,4*n-3,4*n-4)]
    o=S.mesh('ruban',v,f,m,True);b=o.modifiers.new('b','BEVEL');b.width=.0008;b.segments=2;b.limit_method='ANGLE';return o
def resoudre(key,SOUS=3,tours=2,basY=None):
    if key in ('pont','jambeCote','genouElas'):SOUS=tours=1
    import main as fm,gestes as gl,rig
    if key in fm.MAIN or key in gl.LENTS or key in ('uchikomi','pompeVite','corde','combo','bulgare','souleve','pontUne','sautLongueur','tirageLourd','tirageUn','pompeElas','poingElas','gainageSac','kickElas','kickVite','ecart','accel','cercles','auSol'):rig.SOLIDE.append(1)
    ps,ms=images(key);n=len(ps);p_=PIECES['bas']
    if basY is not None:
        from drap import subd
        p_=subd(PIECES['bas'])
    Fb=tri(p_['F']);cap='capture' in ps[0];out=[None]*n;E=None;prev=None
    for i in range(int(n*tours)):
        a,b=ps[(i-1)%n],ps[i%n]
        for j in range(1 if i==0 else SOUS):
            u=1. if i==0 else (j+1)/SOUS;p=b if u==1 or cap else lerp(a,b,u);T,O,R=solve(p)
            bas=deforme(p_['P'],p_['W'],T) if basY is None else basY[(i-1)%n]*(1-u)+basY[i%n]*u
            K=Corps(T,bas,Fb);B_=bandes(key,p,O,R);new=[]
            for k,(seg,nb,l,fe,plan) in enumerate(B_):
                if fe:
                    if i<n*(tours-1) or u<1:new.append((seg,seg*0,np.zeros(len(seg),int),l,fe))
                    else:new.append((*enveloppe(K,seg,plan,l,ep=.0025 if key=='genouElas' else .0075,sans=key=='pont'),l,fe))
                    continue
                X,f=trace(seg,nb)
                if E is not None:
                    X0,_,C0,_,_=E[k];t=C0>=0;Xp=X0.copy()
                    if t.any(): # entraînée par la surface touchée
                        q=prev.t[C0[t]];w=bary(X0[t],*(prev.V[q[:,z]] for z in range(3)));w=np.clip(w,-.2,1.2)
                        d=sum(w[:,[z]]*(K.V[q[:,z]]-prev.V[q[:,z]]) for z in range(3));Xp[t]+=d
                    Xp[f]=X[f];X=Xp
                X,N,C=tendre(X,K,f,70 if E is not None else 300,fe,plan)
                if not fe:
                    for _ in range(8):X=droit(X,C,f);X,N,C=tendre(X,K,f,10,fe,plan)
                X=egaliser(X,f) if not fe else X;X,N,C=tendre(X,K,f,4,fe,plan);new.append((X,N,C,l,fe))
            E=new;prev=K
        out[i%n]=[(X,N if fe else normales(X,N,C,fe),l,fe,N,C) for X,N,C,l,fe in E]
        if i%20==0:print(i,flush=True)
    return out
def lisser(key,X,N,C):
    """orientation de la bande : verticale au poteau, à plat sur le corps, et jamais de demi-tour d'une image à l'autre"""
    from scipy.ndimage import gaussian_filter1d as G
    n,m=X.shape[:2];T=np.gradient(X,axis=1);T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-9
    bout=np.ptp(X[:,[0,-1]],axis=0).max(1)<1e-3;a=np.linalg.norm(np.diff(X,axis=1),axis=2);s=np.concatenate([np.zeros((n,1)),a.cumsum(1)],1)
    d=s if bout[1] else (s[:,-1:]-s if bout[0] else np.minimum(s,s[:,-1:]-s))
    H=np.cross(T,Y if key=='squatChaise' else Z);H/=np.linalg.norm(H,axis=2,keepdims=True)+1e-9
    M=np.zeros_like(X)
    for i in range(n):
        t=(C[i]>=0)&(d[i]>.16);D=np.where(t[:,None],N[i],0.)
        h=H[i]*(1 if (H[i]*D).sum()>=0 else -1)
        fix=t.copy();val=np.where(t[:,None],N[i],h)
        if bout[0]:fix[0]=True
        if bout[1]:fix[-1]=True
        if not t.any():M[i]=h;continue
        q=np.where(fix)[0];M[i]=np.stack([np.interp(np.arange(m),q,val[q,z]) for z in range(3)],1)
    for i in range(1,n):
        if (M[i]*M[i-1]).sum()<0:M[i]*=-1
    # tenseur N⊗N lissé dans le temps : insensible au signe
    Q=np.einsum('ijk,ijl->ijkl',M,M);Q=G(Q,4.5,axis=0,mode='wrap');Q=G(Q,2.,axis=1,mode='nearest')
    P=np.eye(3)-np.einsum('ijk,ijl->ijkl',T,T);Q=P@Q@P
    v=np.linalg.eigh(Q)[1][...,-1]
    for i in range(n):
        for j in range(1,m):
            if v[i,j]@v[i,j-1]<0:v[i,j]*=-1
    return v
def ecrire(key,out):
    os.makedirs('ela',exist_ok=True);d={}
    if not out[0][0][3]:
        for k in range(len(out[0])):
            v=lisser(key,*(np.array([o[k][z] for o in out]) for z in (0,4,5)))
            for i,o in enumerate(out):o[k]=(o[k][0],v[i],*o[k][2:])
    for k in range(len(out[0])):
        d[f'X{k}']=np.array([o[k][0] for o in out],'f');d[f'N{k}']=np.array([o[k][1] for o in out],'f');d[f'l{k}']=out[0][k][2];d[f'f{k}']=out[0][k][3]
    np.savez_compressed(f'ela/{key}.npz',**d)
if __name__=='__main__':
    k=sys.argv[1];t=f'tis/{k}.npz';Y_=np.load(t)['Y'] if os.path.exists(t) and not os.environ.get('VITE') else None
    o=resoudre(k,basY=Y_);ecrire(k,o)
    for b in range(len(o[0])):
        X=np.array([q[b][0] for q in o]);a=np.linalg.norm(np.roll(X,-1,0)-2*X+np.roll(X,1,0),axis=2).max(1);print('bande',b,'à-coup max cm',(a*100).round(1).max(),'image',a.argmax(),'longueur m',np.linalg.norm(np.diff(X,axis=1),axis=2).sum(1).round(2)[::6])
