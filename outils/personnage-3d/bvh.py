"""Lit une capture de mouvement BVH (base CMU) : positions et rotations globales, dans notre repère (x devant, y gauche, z haut), en mètres."""
import numpy as np,os
D='/tmp/moc/cmu/data/'
def euler(ax,a):
    c,s=np.cos(a),np.sin(a);M=np.zeros(a.shape+(3,3));i='XYZ'.index(ax);j,k=(i+1)%3,(i+2)%3
    M[...,i,i]=1;M[...,j,j]=c;M[...,k,k]=c;M[...,j,k]=-s;M[...,k,j]=s;return M
C=np.array([[0,0,1.],[1,0,0],[0,1,0]])
def lire(n,a=0,b=None,pas=1):
    n=f'{D}{int(n.split("_")[0]):03d}/{n}.bvh';J=[];pile=[];ch=[];it=open(n);cur=None
    for l in it:
        t=l.split()
        if not t:continue
        if t[0] in('ROOT','JOINT'):J.append([t[1],pile[-1] if pile else -1,None,None]);cur=len(J)-1
        elif t[0]=='End':cur='E'
        elif t[0]=='{':pile.append(cur)
        elif t[0]=='}':pile.pop()
        elif t[0]=='OFFSET':
            if pile[-1]=='E':J.append([J[pile[-2]][0]+'_fin',pile[-2],np.array(t[1:],float),[]])
            else:J[pile[-1]][2]=np.array(t[1:],float)
        elif t[0]=='CHANNELS':J[pile[-1]][3]=t[2:]
        elif t[0]=='MOTION':break
    next(it);next(it);X=np.array([np.array(l.split(),float) for k,l in enumerate(it) if k>=a and (b is None or k<b) and (k-a)%pas==0])
    c=0;P={};R={};noms=[j[0] for j in J];ordre=[]
    for j in J: # canaux dans l'ordre d'écriture
        if j[3]:j.append(c);c+=len(j[3])
    for nm,par,off,cn,*st in J:
        T=np.tile(off,(len(X),1));L=np.tile(np.eye(3),(len(X),1,1))
        for i,k in enumerate(cn or []):
            v=X[:,st[0]+i]
            if 'pos' in k:T[:,'XYZ'.index(k[0])]=v
            else:L=L@euler(k[0],np.radians(v))
        if par<0:P[nm]=T;R[nm]=L
        else:q=noms[par];P[nm]=P[q]+np.einsum('nij,nj->ni',R[q],T);R[nm]=R[q]@L
    e=2.54/100/.45 # unité CMU
    return {k:v@C.T*e for k,v in P.items()},{k:C@v@C.T for k,v in R.items()}
