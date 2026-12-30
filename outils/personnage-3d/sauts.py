import sys,numpy as np
from scene import *
from mouv import *
import main as fm,gestes as gl,rig
for k in sys.argv[1:]:
    rig.SOLIDE.clear()
    if key_ok:=(k in fm.MAIN or k in gl.LENTS or k in ('uchikomi','pompeVite','corde','combo')):rig.SOLIDE.append(1)
    ps,ms=images(k);S=[solve(p) for p in ps];n=len(S);r=[]
    for b in S[0][2]:
        R=np.array([s[2][b] for s in S]);O=np.array([s[1][b] for s in S])
        D=np.einsum('nij,nij->n',R,np.roll(R,1,0));a=np.degrees(np.arccos(np.clip((D-1)/2,-1,1)));m=np.median(np.stack([np.roll(a,j) for j in (-3,-2,-1,1,2,3)]),0)
        i=int((a-m).argmax());r.append(((a-m)[i].round(1),b,i))
    r.sort(reverse=True);print(k,n,r[:4],flush=True)
