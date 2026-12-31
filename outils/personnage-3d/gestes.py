"""Exercices lents animés à la main : poses clés, rythme de coach (descente contrôlée, tenue, retour), et la vie qui va avec :
les parties du corps ne partent pas toutes en même temps, la respiration soulève le buste, l'équilibre bouge un peu."""
import numpy as np
from poses import *
import poses as K
from mouv import vec,dev,KEYS,DIM,PC,u15,decol,touche,debout,genou,charge,mST,m0h,m1h,S_
RET=dict(hip=0.,pitch=.03,yaw=0,roll=.02,twist=.03,bend=.06,head=.11,hL=.05,hR=.05,eL=.08,eR=.08,hdL=.09,hdR=.09,pnL=.09,pnR=.09,curl=.05)
def horl(segs,ips=24):
    """segs : (durée, tenue ?) ; une tenue est calculée une image sur deux"""
    ts=[];ms=[];t=0
    for d,ten in segs:
        n=max(1,round(d*(ips/2 if ten else ips)));ts+=[t+d*i/n for i in range(n)];ms+=[d*1000/n]*n;t+=d
    return ts,ms
def joue(cles,segs,ret=1.,souffle=1.,equil=1.,ips=24,arc=None,figes=()):
    """cles : (instant, pose), la dernière = la première. souffle : respiration, equil : balancement du corps"""
    t=np.array([c[0] for c in cles],float);X=np.array([vec(c[1]) for c in cles]);T=t[-1];f=PC(np.concatenate([t[:-1]-T,t,t[1:]+T]),np.concatenate([X[:-1],X,X[1:]]),axis=0)
    ts,ms=horl(segs,ips);assert abs(sum(ms)/1000-T)<1e-6,(sum(ms),T);out=[];nr=max(1,round(T/3.6))
    for q in ts:
        v=np.empty(DIM[-1])
        for k,a_,b_ in zip(KEYS,DIM,DIM[1:]):v[a_:b_]=f(q-RET.get(k,0)*ret)[a_:b_]
        p=dev(v);w=2*np.pi*q/T;r=np.sin(w*nr-.5)
        p['bend']-=souffle*.9*r;p['head']+=souffle*.7*np.sin(w*nr-1.1)+.6*equil*np.sin(w+2);p['pitch']-=souffle*.25*r
        p['hip']=p['hip']+equil*A(.0035*np.sin(w+1),.005*np.sin(w+.3),.0015*r);p['roll']+=equil*.35*np.sin(w+.9);p['yaw']+=equil*.5*np.sin(w+2.2)
        for s in 'LR':
            if 'h'+s not in figes:p['h'+s]=p['h'+s]+A(.002*np.sin(w+S1[s]),0,.004*souffle*r+.002*np.sin(2*w+S1[s]))
        if arc:arc(p,q)
        out.append(p)
    return out,ms
SE=lambda k,i:K.SEQ[k][0][i][0]
def aller(a_,b_,d1,h1,d2,h2,milieu=None,m2=None,**k):
    """a → b en d1, tenue h1, retour en d2, tenue h2 ; milieu/m2 : poses de passage (part du trajet, pose)"""
    c=[(0,a_)]+([(milieu[0]*d1,milieu[1])] if milieu else [])+[(d1,b_),(d1+h1,b_)]+([(d1+h1+m2[0]*d2,m2[1])] if m2 else [])+[(d1+h1+d2,a_),(d1+h1+d2+h2,a_)]
    return joue(c,[(d1,0),(h1,1),(d2,0),(h2,1)],**k)
def mel(p,q,u,**k):return P(lerp(p,q,u),**k)
def squatChaise():
    a_,b_=SE('squatChaise',0),SE('squatChaise',1);b_=P(b_,pitch=33,head=-19)
    # les hanches reculent d'abord, puis descendent ; à la remontée elles montent un peu avant le buste
    m=mel(a_,b_,.42,hip=(-.20,0,.80),pitch=24,head=-13);r=mel(a_,b_,.45,hip=(-.17,0,.775),pitch=24,head=-14)
    return aller(a_,b_,2.1,.3,1.2,.5,(.45,m),(.5,r),ret=.8)
def lever():
    s,d=SE('lever',0),P(SE('lever',1),hL=(.02,.31,.93),hR=(.02,-.31,.93),hdL=(.15,0,-1),hdR=(.15,0,-1),curl=.3)
    ap=P(s,hip=(-.375,0,.55),pitch=20,head=-10,bend=5,hL=(.0,.20,.70),hR=(.0,-.20,.70))
    m=mel(s,d,.45,hip=(-.21,0,.74),pitch=33,head=-20,hL=(.12,.24,.95),hR=(.12,-.24,.95));r=mel(s,d,.5,hip=(-.20,0,.76),pitch=31,head=-20)
    c=[(0,ap),(.45,s),(.85,m),(1.4,d),(1.9,d),(2.65,r),(3.35,s),(3.65,ap),(3.9,ap)]
    return joue(c,[(1.4,0),(.5,1),(1.75,0),(.25,1)],ret=.6)
def fente():
    a_,b_=SE('fente',0),SE('fente',1);b_=P(b_,pitch=5,head=-3)
    m=mel(a_,b_,.5,hip=(-.16,0,.845),pitch=7,fR=(-.42,-.12,.17),fpR=38,tR=20);r=mel(a_,b_,.45,hip=(-.13,.02,.82),pitch=8,fR=(-.40,-.12,.185),fpR=42,tR=22)
    return aller(a_,b_,1.35,.35,1.25,.5,(.5,m),(.55,r),ret=.9)
def garde(k,f):
    """calcul un peu long : gardé dans poses_<geste>.pkl (à effacer si le geste change)"""
    import pickle,os
    n=os.path.dirname(os.path.abspath(__file__))+f'/poses_{k}.pkl'
    if not os.path.exists(n):r=f();pickle.dump(r,open(n+'.t','wb'));os.replace(n+'.t',n)
    return pickle.load(open(n,'rb'))
def au_sol(r):
    """pont : le haut du dos et la tête restent posés sur le tatami, le bassin aussi en bas du geste ; seuls le buste et la nuque sont ajustés"""
    from scene import CORPS,deforme,names
    from scipy.optimize import least_squares
    ps,ms=r;W=CORPS['W'];g=lambda *q:np.where(W[:,[k.startswith(q) for k in names]].sum(1)>.55)[0]
    I=[g('spine02','spine01','clavicle','shoulder01'),g('head','neck03'),g('root','spine05','pelvis','upperleg01')];sel=np.concatenate(I);c=np.cumsum([0]+[len(i) for i in I]);bas=min(p['hip'][2] for p in ps);haut=max(p['hip'][2] for p in ps)
    def hauteurs(p):z=deforme(CORPS['P'][sel],W[sel],solve(p)[0])[:,2];return [np.sort(z[a_:b_])[:12].mean() for a_,b_ in zip(c,c[1:])]
    sol=[];x0=np.zeros(3)
    for p in ps:
        u=(p['hip'][2]-bas)/(haut-bas)
        def q(x):return P(p,pitch=p['pitch']+x[0]*20,head=p['head']+x[1]*20,hip=p['hip']+A(0,0,x[2]*.05*(1-u)**2))
        def e(x):h=hauteurs(q(x));return [(h[0]-.006)*100,(h[1]-.006)*60,(h[2]-.008)*100*(1-u)**4,x[2]*.3*u,x[1]*.15,x[0]*.6]
        x0=least_squares(e,x0,diff_step=.02,max_nfev=12).x;sol.append(x0)
    n=len(ps);X=np.array(sol)
    for _ in range(2):X=(np.roll(X,1,0)+2*X+np.roll(X,-1,0))/4
    for p,x in zip(ps,X):
        u=(p['hip'][2]-bas)/(haut-bas);p['pitch']+=x[0]*20;p['head']+=x[1]*20;p['hip']=p['hip']+A(0,0,x[2]*.05*(1-u)**2)
    return ps,ms
_PM=dict(hL=(-.02,.38,.035),hR=(-.02,-.38,.035),eL=(-.3,1,-.1),eR=(-.3,-1,-.1))
def pont():return garde('pont',lambda:au_sol(aller(P(SE('pont',0),**_PM),P(SE('pont',1),**_PM),1.05,.95,1.4,.35,ret=.5,equil=.4,figes=('hL','hR'))))
def pontNu():return garde('pontNu',lambda:au_sol(aller(P(SE('pont',0),**_PM),P(SE('pont',1),**_PM),.42,.4,1.4,.45,ret=.35,equil=.4,figes=('hL','hR'))))
def tirage():
    a_,b_=SE('tirage',0),SE('tirage',1);b_=P(b_,pitch=-4,hL=(.05,.26,1.09),hR=(.05,-.26,1.09),head=2)
    return aller(P(a_,pitch=6),b_,.95,.6,1.35,.3,ret=-.7)
def gainage():
    g=SE('gainage',1);return joue([(0,g),(1.8,P(g,hip=(0,0,.273),pitch=86.5,head=-11)),(3.6,g)],[(3.6,1)],souffle=2.6,equil=.7,figes=('hL','hR'),ips=30)
def lateral():
    a_,b_=SE('lateral',0),SE('lateral',1);return aller(a_,b_,1.2,1.6,1.3,.4,(.55,mel(a_,b_,.66,hR=(.22,-.28,.86))),(.5,mel(a_,b_,.42,hR=(.18,-.28,.78))),ret=.6,figes=('hL',))
def hanches():
    a_,b_,c_=(SE('hanches',i) for i in range(3));s=P(ST,**K.W)
    s=P(s,hip=(0,.01,.93));d=P(s,fR=(-.08,-.13,.12),fpR=22,tR=18)
    a_=P(a_,hip=(0,.02,.93),pitch=-1);b_=P(b_,hip=(0,.03,.93));c_=P(c_,hip=(.02,.02,.93))
    return joue([(0,s),(.95,a_),(1.15,a_),(2.2,b_),(3.25,c_),(3.95,d),(4.4,s),(4.6,s)],[(4.4,0),(.2,1)],ret=.9,equil=1.3,figes=('hL',))
def genouElas():
    a_,b_=SE('genouElas',0),SE('genouElas',1);b_=P(b_,hip=(.0,.025,.925),pitch=-2);m=mel(a_,b_,.5,fR=(.10,-.12,.26),fpR=16)
    return aller(P(a_,hip=(0,.01,.93)),b_,1.,.75,1.6,.35,(.5,m),(.5,m),ret=.7,figes=('hL',))
def jambeCote():
    a_,b_=SE('jambeCote',0),SE('jambeCote',1);return aller(a_,b_,1.05,.75,1.6,.35,ret=.6,figes=('hL',))
def kickLent():
    a_,b_,c_=(SE('kickLent',i) for i in range(3))
    return joue([(0,a_),(1.1,b_),(1.3,b_),(2.2,c_),(3.6,c_),(4.4,b_),(4.55,b_),(5.5,a_),(5.8,a_)],[(1.1,0),(.2,1),(.9,0),(1.4,1),(.8,0),(.15,1),(.95,0),(.3,1)],ret=.6,equil=1.6,figes=('hL',))
def fenteBasse():return aller(SE('fenteBasse',0),SE('fenteBasse',1),1.6,1.6,1.4,.4,ret=1.,souffle=1.7)
def assis(r):
    """assis par terre : le bassin descend jusqu'à ce que le short touche le tatami"""
    from scene import PIECES,CORPS,names,deforme
    ps,ms=r;b=PIECES['bas'];m=CORPS['W'][:,[k.startswith(('foot','toe')) for k in names]].sum(1)>.6
    for _ in range(3):
        d=np.array([np.sort(deforme(b['P'],b['W'],solve(p)[0])[:,2])[:15].mean() for p in ps])-.001;d=(np.roll(d,1)+2*d+np.roll(d,-1))/4
        g=np.array([deforme(CORPS['P'][m],CORPS['W'][m],solve(p)[0])[:,2].min() for p in ps])-.002;g=(np.roll(g,1)+2*g+np.roll(g,-1))/4
        for p,x,y in zip(ps,d,g):
            p['hip']=p['hip']-A(0,0,x)
            for c in ('fL','fR','hL','hR'):p[c]=p[c]-A(0,0,y)
    return ps,ms
def papillon():return garde('papillon',lambda:assis(aller(SE('papillon',0),SE('papillon',1),1.7,1.5,1.4,.4,ret=.6,souffle=1.8,equil=.5,figes=('hL','hR'))))
def epaules():
    a_,b_,c_=(SE('epaules',i) for i in range(3));return joue([(0,a_),(1.15,b_),(2.2,c_),(2.7,c_),(3.75,b_),(4.9,a_),(5.2,a_)],[(2.2,0),(.5,1),(2.2,0),(.3,1)],ret=.6,souffle=1.5)
LENTS={k:globals()[k] for k in 'squatChaise lever fente pont pontNu tirage gainage lateral hanches genouElas jambeCote kickLent fenteBasse papillon epaules'.split()}
