"""aplat.py <geste> <n> : des points n (et symétrique) jusqu'aux mains, la bande garde l'orientation qu'elle a sur le corps, sans se pincer"""
import sys,numpy as np
from scipy.ndimage import gaussian_filter1d as G
k,n=sys.argv[1],int(sys.argv[2]);f=f'ela/{k}.npz';d=dict(np.load(f));X=d['X0'].astype(float);N=d['N0'].astype(float);m=X.shape[1]
T=np.gradient(X,axis=1);T/=np.linalg.norm(T,axis=2,keepdims=True)
for idx in (range(n,m),range(m-1-n,-1,-1)):
    idx=list(idx);r=N[:,idx[0]].copy()
    for i in range(1,len(r)):
        if r[i]@r[i-1]<0:r[i]*=-1
    r=G(r,2.,axis=0,mode='wrap');print(r[::16].round(2).tolist())
    p=r.copy()
    for q,j in enumerate(idx):
        p=p-(p*T[:,j]).sum(1)[:,None]*T[:,j];p/=np.linalg.norm(p,axis=1)[:,None]
        s=np.sign((p*N[:,j]).sum(1)) if q==0 else s
        o=N[:,j]*np.sign((N[:,j]*p*s[:,None]).sum(1))[:,None];u=min(1,q/8);w=o*(1-u)+p*s[:,None]*u;N[:,j]=w/np.linalg.norm(w,axis=1)[:,None]
d['N0']=N.astype('f');np.savez_compressed(f,**d)
