"""kickbande.py : élastique du coup de pied, du poteau à la sangle de la cheville ; le point d'attache tourne autour de la sangle pour ne jamais traverser le pied"""
import numpy as np,main,rig
rig.SOLIDE.append(1)
import nouveaux as nv
from scene import CORPS,deforme
from poses import solve
from mouv import images
ps,ms=images('kickElas');n=len(ps);C=[];cout=[]
nm=nv.names;pied=np.where((CORPS['W'][:,[i for i,q in enumerate(nm) if q.endswith('.R') and q.startswith(('lowerleg','foot','toe','upperleg'))]].sum(1)>.5))[0]
for p in ps:
    T,O,R=solve(p);c,N=nv.manchon(O,R);V=deforme(CORPS['P'][pied],CORPS['W'][pied],T);co=[]
    for j in range(len(c)):
        a=c[j]+N[j]*.004;d=nv.AN3-a;L=np.linalg.norm(d);d/=L;t=(V-a)@d;m=(t>.0)&(t<.45);r=np.linalg.norm(V[m]-a-t[m,None]*d,axis=1) if m.any() else np.array([1.])
        co.append(max(0,.016-r.min())*4000+(1-N[j]@d)*1.)
    C.append((c,N));cout.append(co)
cout=np.array(cout);m=cout.shape[1]
D=np.abs(np.arange(m)[:,None]-np.arange(m)[None]);D=np.minimum(D,m-D)**2*.25
best=None
for tour in range(3): # chemin le plus court, bouclé
    F=cout[0].copy() if best is None else cout[0]+1e6*(np.arange(m)!=best);B_=[]
    for i in range(1,n):Z_=F[:,None]+D;B_.append(Z_.argmin(0));F=Z_.min(0)+cout[i]
    F=F+(0 if best is None else D[:,best]);j=int(F.argmin());ch=[j]
    for b in B_[::-1]:j=int(b[j]);ch.append(j)
    ch=ch[::-1];best=ch[-1] if best is None else best
print(ch);print('coût',[round(float(cout[i,j]),1) for i,j in enumerate(ch)])
from scipy.ndimage import gaussian_filter1d as G
a=G(np.unwrap(np.array(ch)*2*np.pi/m),1.2,mode='nearest' if abs(np.unwrap(np.array(ch)*2*np.pi/m)[-1]-ch[0]*2*np.pi/m)>1 else 'wrap')/(2*np.pi/m);X=[];NN=[]
for i in range(n):
    c,N=C[i];k=np.floor(a[i]);u=a[i]-k;j0,j1=int(k)%m,int(k+1)%m;e=(c[j0]*(1-u)+c[j1]*u)+(N[j0]*(1-u)+N[j1]*u)*.004
    x=nv.AN3+(e-nv.AN3)*np.linspace(0,1,71)[:,None];t=nv.nrm(e-nv.AN3);h=nv.nrm(np.cross(t,[0,0,1.]));X.append(x);NN.append(np.repeat(h[None],71,0))
d=dict(np.load('ela/kickElas.npz'));d['X0']=np.array(X,'f');d['N0']=np.array(NN,'f');np.savez_compressed('ela/kickElas.npz',**d)
