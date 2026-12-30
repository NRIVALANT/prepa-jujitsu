"""mains.py <geste>... : la main entre-t-elle dans le corps ? profondeur maxi en cm, par image contrôlée"""
import sys,numpy as np
import elastique as e
from elastique import *
import main as fm,gestes as gl,rig
FIN=np.array([k.startswith(('wrist','finger','metacarpal')) for k in names]);H=np.where(CORPS['W'][:,FIN].sum(1)>.95)[0][::9]
def controle(k,pas=9):
    rig.SOLIDE.clear()
    if k in fm.MAIN or k in gl.LENTS or k in ('uchikomi','pompeVite','corde','combo'):rig.SOLIDE.append(1)
    ps,ms=images(k);r=[]
    for i in range(0,len(ps),pas):
        T,O,R=solve(ps[i]);c=Corps(T,deforme(PIECES['bas']['P'],PIECES['bas']['W'],T),tri(PIECES['bas']['F']));m=0
        for x in deforme(CORPS['P'][H],CORPS['W'][H],T):
            l,n,j,d=c.b.find_nearest(x.tolist(),.12)
            if l is not None and (x-np.array(l))@np.array(n)<0:m=max(m,d)
        r.append(round(m*100,1))
    print(k,r,flush=True)
if __name__=='__main__':
    for k in sys.argv[1:]:controle(k)
