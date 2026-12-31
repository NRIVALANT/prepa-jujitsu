"""Gestes : poses clés + horloge. Chaque partie du corps a son propre décalage (hanches d'abord, mains et tête ensuite)."""
import os
import poses as K
from poses import *
from scipy.interpolate import PchipInterpolator as PC
KEYS=list(BASE);DIM=np.cumsum([0]+[np.size(BASE[k]) for k in KEYS])
vec=lambda p:np.concatenate([np.ravel(p[k]) for k in KEYS])
def dev(v):return {k:(v[a:b].copy() if isinstance(BASE[k],np.ndarray) else float(v[a])) for k,a,b in zip(KEYS,DIM,DIM[1:])}
LAG=dict(hip=-.02,pitch=0,yaw=-.03,roll=0,twist=0,bend=.02,head=.035,hL=.02,hR=.02,eL=.03,eR=.03,hdL=.03,hdR=.03,pnL=.03,pnR=.03,curl=.02)
def horloge(cles,segs,lag=1.,boucle=True,vie=0.):
    """cles : [(t, pose)], segs : [(t0,t1,n)] ; renvoie poses et durées (ms) de chaque image"""
    t=np.array([c[0] for c in cles],float);X=np.array([vec(c[1]) for c in cles]);T=t[-1]
    if boucle:tt=np.concatenate([t[:-1]-T,t,t[1:]+T]);XX=np.concatenate([X[:-1],X,X[1:]])
    else:tt,XX=t,X
    f=PC(tt,XX,axis=0);ts=[]
    for a,b,n in segs:ts+=[a+(b-a)*i/n for i in range(n)]
    out=[]
    for q in ts:
        v=np.empty(DIM[-1])
        for k,a,b in zip(KEYS,DIM,DIM[1:]):v[a:b]=f(np.clip(q-LAG.get(k,0)*lag,tt[0],tt[-1]))[a:b]
        p=dev(v)
        if vie:
            w=2*np.pi*q/T;p['hip']=p['hip']+vie*A(.010*np.sin(w*2),.012*np.sin(w),.008*np.cos(w*4));p['bend']+=vie*1.2*np.sin(w*2)
        out.append(p)
    ms=[(b-a)*1000 for a,b in zip(ts,ts[1:]+[segs[-1][1]])]
    return out,ms
def lent(cles,n,warp=1.,duree=2.,arc=None):
    """geste lent, joué dans les deux sens : n images entre la première et la dernière clé"""
    X=np.array([vec(c) for c in cles]);m=len(cles)-1;f=PC(np.arange(m+1.),X,axis=0) if m>1 else None;out=[]
    for i in range(n):
        u=i/(n-1);v=np.empty(DIM[-1])
        for k,a,b in zip(KEYS,DIM,DIM[1:]):
            g=np.clip(u-warp*LAG.get(k,0)*2.2*np.sin(np.pi*u)**2,0,1)
            v[a:b]=f(g*m)[a:b] if m>1 else X[0,a:b]*(1-g)+X[1,a:b]*g
        p=dev(v)
        if arc:arc(p,u)
        out.append(p)
    return out,[duree*1000/(n-1)]*n
S_=lambda u:np.sin(np.pi*np.clip(u,0,1))
SEQK=lambda k:[c[0] for c in K.SEQ[k][0]]
def a_fente(p,u):p['fR'][2]+=.05*S_(u*1.25);p['fpR']-=10*S_(u*1.25)
# --- poses en plus pour les gestes rapides ---
charge=P(s0,hip=(-.05,0,.86),twist=6,hL=(.24,-.05,.04))
arme=P(s0,hip=(.05,0,.86),twist=14,hR=(.24,.07,.03),fpR=26)
genou=P(s0,hip=(.05,0,.90),yaw=0,pitch=-6,bend=8,fL=(.12,.08,a),fR=(.34,-.08,.68),fpR=35,tR=0,fyL=20,fyR=0,kR=(.7,-.35,1))
u15=P(u1,hip=(.14,0,.84))
decol=P(j1,hip=(-.0,0,.985),fL=(0,.14,.145),fR=(0,-.14,.145),fpL=46,fpR=46,tL=46,tR=46,hL=(.30,.27,1.45),hR=(.30,-.27,1.45),pitch=5)
touche=P(j1,hip=(-.02,0,.93),pitch=10,fL=(0,.15,.105),fR=(0,-.15,.105),fpL=20,fpR=20,tL=20,tR=20,hL=(.38,.26,1.35),hR=(.38,-.26,1.35),head=-6)
debout=P(j0,hip=(-.01,0,.93),pitch=3,head=-2,bend=2,hL=(.05,.31,.95),hR=(.05,-.31,.95))
mST=P(ST,hL=(.06,.29,1.12),hR=(.06,-.29,1.12),eL=(-1,.3,-.2),eR=(-1,-.3,-.2),hdL=(.8,0,.2),hdR=(.8,0,.2),curl=.8)
bas_=P(m0,hip=(.0,0,.94));m0h=P(m0,hip=(-.01,.03,.945),fR=(0,-.10,.095),fpR=10,tR=10,curl=.8);m1h=P(m1,hip=(-.01,-.03,.945),fL=(0,.10,.095),fpL=10,tL=10,curl=.8)
def rapide(k):
    if k=='shadow':
        return horloge([(0,s0),(.14,charge),(.31,s1),(.36,s1),(.58,s0),(.70,arme),(.90,s2),(.96,s2),(1.28,s0),(2.1,s0)],[(0,1.35,32),(1.35,2.1,12)],vie=1)
    if k=='combo':
        return horloge([(0,s0),(.12,charge),(.29,s1),(.34,s1),(.56,s0),(.72,P(s0,hip=(.03,0,.87))),(.95,genou),(1.13,k1),(1.19,k1),(1.38,genou),(1.66,P(s0,hip=(.05,0,.865))),(1.98,u15),(2.30,u2),(2.85,u2),(3.25,u15),(3.65,s0),(4.0,s0)],[(0,2.3,43),(2.3,2.85,4),(2.85,4.0,9)],vie=.6)
    if k=='uchikomi':
        return horloge([(0,u0),(.35,u0),(.62,u1),(.95,u2),(1.35,u2),(1.75,u1),(2.15,u0),(2.5,u0)],[(0,.35,3),(.35,.95,17),(.95,1.35,3),(1.35,2.15,15),(2.15,2.5,2)],vie=0)
    if k=='saut':
        return horloge([(0,debout),(.25,debout),(.70,j0),(.90,decol),(1.09,j1),(1.28,touche),(1.50,j2),(1.95,j2),(2.5,debout),(2.8,debout)],[(0,.25,1),(.25,.70,9),(.70,1.5,22),(1.5,1.95,4),(1.95,2.8,8)],lag=.5)
    if k=='corde':
        return horloge([(0,c0),(.26,c1),(.52,c0)],[(0,.52,18)],lag=0)
    if k=='montees':
        return horloge([(0,m0h),(.34,mST),(.68,m1h),(1.02,mST),(1.36,m0h)],[(0,1.36,32)],lag=1)
    if k=='pompeVite':
        return horloge([(0,pd),(.12,pd),(.34,pu),(.47,pj),(.60,pu),(.70,pu),(1.7,pd),(2.0,pd)],[(0,.12,2),(.12,.70,16),(.70,1.8,15),(1.8,2.0,2)],lag=.4)
RAP=('shadow','combo','uchikomi','saut','corde','montees','pompeVite')
N=dict(squatChaise=(34,2.2),lever=(30,1.6),squatLent=(36,2.6),fente=(34,1.5),pont=(26,1.5),pontNu=(26,1.),pompe=(28,1.6),tirage=(28,1.5),gainage=(12,1.5),lateral=(26,1.1),hanches=(38,2.4),genouElas=(28,1.9),jambeCote=(28,1.9),kickLent=(36,3.2),fenteBasse=(24,1.8),papillon=(24,1.8),epaules=(36,2.6))
def images(k):
    import capture,main as fait_main,modele,nouveaux
    if k in nouveaux.NOUV:return nouveaux.NOUV[k]()
    if k in modele.MODELE and not os.environ.get('ANCIEN'):return modele.MODELE[k]()
    if k in fait_main.MAIN and not os.environ.get('ANCIEN'):return fait_main.MAIN[k]()
    import gestes,rapides
    if k in rapides.VITES and not os.environ.get('ANCIEN'):return rapides.VITES[k]()
    if k in gestes.LENTS and not os.environ.get('ANCIEN'):return gestes.LENTS[k]()
    if k in capture.CAP and not os.environ.get('ANCIEN'):return capture.poses(k)
    if k in RAP:return rapide(k)
    n,d=N[k];w={'tirage':-.8,'pont':.3,'pontNu':.3,'gainage':0,'lateral':.3}.get(k,1)
    return lent(SEQK(k),n,w,d,a_fente if k=='fente' else None)
SEQ=K.SEQ
