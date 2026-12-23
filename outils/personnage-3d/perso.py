"""Pièces du personnage : peau, yeux, cheveux, tenue, calées sur le corps et liées au squelette."""
import json,numpy as np
from rig import V,F,G,B,WM,H,names
A_='/home/user/mh/x/HumanGenWeb-HEAD/data/'
uvs=[];Fuv=[]
for l in open('/home/user/r3d2/base.obj'):
    if l[:3]=='vt ':uvs.append([float(x) for x in l.split()[1:3]])
    elif l[:2]=='f ':Fuv.append([int(t.split('/')[1])-1 for t in l.split()[1:]])
uvs=np.array(uvs)
def proxy(p):
    d=json.load(open(A_+p+'.json'));f=np.array(d['fit'],float);i=f[:,:3].astype(int);w=f[:,3:6];o=f[:,6:9]
    s=[abs(V[d['scale'][k][0]]-V[d['scale'][k][1]])[a]*10/d['scale'][k][2] for k,a in (('x',1),('y',2),('z',0))]
    o=o*np.array(s)/10;o=np.stack([o[:,2],o[:,0],o[:,1]],1)
    P=(V[i]*w[...,None]).sum(1)+o
    ww=np.clip(w,0,None);ww/=ww.sum(1,keepdims=True);W=np.einsum('nk,nkb->nb',ww,WM[i])
    m=np.array(d['map']);q=np.array(d['quads']).reshape(-1,4);uv=np.array(d['uv']).reshape(-1,2)
    h=set();r=d['hide']
    for a,b in zip(r[::2],r[1::2]):h|=set(range(a,b+1))
    return dict(P=P,W=W,F=m[q],UV=uv[q],hide=h)
def sous(p,keep):
    fi=np.where(keep)[0];f=p['F'][fi];u,inv=np.unique(f,return_inverse=True)
    return dict(P=p['P'][u],W=p['W'][u],F=inv.reshape(f.shape),UV=p['UV'][fi],hide=p['hide'])
def bords(p):
    from collections import Counter
    e=Counter(tuple(sorted((q[a],q[(a+1)%4]))) for q in p['F'] for a in range(4) if q[a]!=q[(a+1)%4])
    return np.array(sorted({v for k,c in e.items() if c==1 for v in k}))
def lisse(p,n,verrou=None,k=.5):
    N=len(p['P']);E=np.unique(np.sort(np.concatenate([p['F'][:,[a,(a+1)%4]] for a in range(4)]),1),axis=0);E=E[E[:,0]!=E[:,1]]
    d=np.bincount(E.ravel(),minlength=N)[:,None]
    for _ in range(n):
        for c in ('P','W'):
            s=np.zeros_like(p[c]);np.add.at(s,E[:,0],p[c][E[:,1]]);np.add.at(s,E[:,1],p[c][E[:,0]])
            m=p[c]*(1-k)+s/np.maximum(d,1)*k
            if verrou is not None:m[verrou]=p[c][verrou]
            p[c]=m
