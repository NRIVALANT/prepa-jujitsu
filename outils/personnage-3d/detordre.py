"""detordre.py <geste> <n> : brin libre du poteau au corps (points 0 à n) sans vrille, l'angle passe régulièrement de 0 à celui du corps"""
import sys,numpy as np
k,n=sys.argv[1],int(sys.argv[2]);f=f'ela/{k}.npz';d=dict(np.load(f));X=d['X0'].astype(float);N=d['N0'].astype(float)
T=np.gradient(X,axis=1);T/=np.linalg.norm(T,axis=2,keepdims=True);H=np.cross(T,[0,0,1.]);H/=np.linalg.norm(H,axis=2,keepdims=True);V=np.cross(H,T)
A=(np.arctan2((N*V).sum(2),(N*H).sum(2))+np.pi/2)%np.pi-np.pi/2;u=np.linspace(0,1,n+1);a=A[:,[n]]*u*u
M=np.cos(a)[...,None]*H[:,:n+1]+np.sin(a)[...,None]*V[:,:n+1]
M*=np.sign((M[:,-1]*N[:,n]).sum(1))[:,None,None];N[:,:n+1]=M;d['N0']=N.astype('f');np.savez_compressed(f,**d);print(np.degrees(A[:,n]).round())
