"""Exercices rapides : entrées de projection, pompes explosives, corde (à la main), enchaînement (captures + entrée à la main)."""
import numpy as np
from poses import *
import capture as C,main as M,gestes as G
from mouv import u15,PC
# entrée de projection : les mains montent en tirant, l'épaule droite passe sous l'élastique, puis tout descend devant
mains=lambda q,L,R,eL=(-.2,.5,-1),eR=(-.1,-.45,-1),hdL=(1,0,-.12),hdR=(1,0,-.12),**k:P(q,hL=L,hR=R,eL=eL,eR=eR,hdL=hdL,hdR=hdR,pnL=(0,-1,0),pnR=(0,1,0),**k)
v0=mains(u0,(.43,.01,-.08),(.43,-.01,-.08),hdL=(.93,0,-.36),hdR=(.93,0,-.36),hip=(-.05,0,.89))
v1=mains(u1,(.40,-.02,.15),(.27,.0,.17))
v2=mains(u2,(.40,-.10,-.02),(.25,.05,.05),(0,.5,-1),(.1,-.35,-1),(1,-.2,-.1),(.9,.3,.1),pitch=24,head=-6)
v3=mains(v2,(.36,-.17,-.16),(.29,.06,-.04),(0,.6,-1),(.1,-.3,-1),(.8,-.5,-.2),(.8,.4,-.1),hip=(.405,0,.69),pitch=36,bend=18,head=-10)
def uchikomi():
    ap=mains(v0,(.36,.02,.06),(.34,-.02,.10),hdL=(1,0,-.2),hdR=(1,0,-.2),hip=(-.085,0,.885),pitch=0,head=2)
    pas=mains(G.mel(v0,v1,.62,yaw=38,fR=(.20,-.12,.13),fpR=22,tR=18,hip=(.07,0,.86)),(.38,.0,.15),(.31,-.01,.19))
    m=mains(G.mel(v1,v2,.5,yaw=140,hip=(.27,0,.77),fL=(.27,.0,.12),fpL=14,tL=12),(.41,-.05,.12),(.25,.02,.16),pitch=12)
    r1=mains(G.mel(v1,v2,.55,yaw=138,hip=(.26,0,.79),fL=(.26,.0,.12),fpL=14,tL=12),(.40,-.05,.12),(.26,.02,.16),pitch=12)
    r2=mains(G.mel(v0,v1,.55,yaw=42,fR=(.14,-.10,.125),fpR=18,tR=14),(.38,.0,.12),(.33,-.01,.14))
    c=[(0,v0),(.26,ap),(.50,pas),(.68,v1),(.88,m),(1.08,v2),(1.48,v3),(1.80,r1),(2.06,v1),(2.30,r2),(2.62,v0),(2.9,v0)]
    return G.joue(c,[(1.08,0),(.4,1),(1.14,0),(.28,1)],ret=.45,equil=.6,souffle=.6,ips=30)
def pompeVite(ips=30):
    _,_,O,_=M.etat(24);hx=O['upperarm01.L'][0]-.04
    # pente du corps, mains : bas, poussée, envol, réception amortie, descente
    cles=[(0,3.6,0,0),(.16,3.6,0,0),(.38,17,0,0),(.45,21.2,0,0),(.55,23.6,.045,.25),(.63,23.4,.05,.3),(.74,20.3,0,0),(.86,16.2,0,0),(1.06,18.8,0,0),(1.3,18.8,0,0),(2.0,5.0,0,0),(2.2,3.6,0,0)]
    X=np.array(cles);T=X[-1,0];t=X[:,0];f=PC(np.r_[t[:-1]-T,t,t[1:]+T],np.concatenate([X[:-1],X,X[1:]])[:,1:],axis=0);out=[]
    ts,ms=G.horl([(.16,1),(.9,0),(.24,1),(.9,0)],ips)
    for q in ts:
        phi,hz,pli=f(q);u=np.clip((19.4-phi)/16,0,1);w=2*np.pi*q/T
        out.append(M.corps(phi,s=5*u,hx=hx-.0*hz,bend=1.8-3.8*u+.7*np.sin(w),head=-9-7*u+1.2*np.sin(2*w),roll=.5*np.sin(w),fuite=.12*u,hz=max(0,hz),pli=max(0,pli)))
    return out,ms
def corde(ips=32):
    n=17;out=[];T=n/ips
    for i in range(n): # un saut : amorti, poussée des chevilles, envol, réception sur l'avant du pied
        w=2*np.pi*i/n;h=max(0,-np.cos(w));am=max(0,np.cos(w));e=h**.8
        p=P(ST,**cR);p['hip']=A(-.005,0,.925+.098*e-.022*am);p['pitch']=2+1.5*am;p['bend']=1.5*am;p['head']=-1.5*am+.8*np.sin(w-.6)
        for s in 'LR':
            p['f'+s]=A(0,S1[s]*.10,.108+.112*e);p['fp'+s]=16+12*e;p['t'+s]=16-6*e;g=S1[s]
            p['h'+s]=A(.13+.022*np.sin(w),g*.36,1.035+.02*np.cos(w)+.018*e);p['hd'+s]=A(.8,g*(.62+.1*np.cos(w)),-.15+.32*np.sin(w))
        out.append(p)
    return out,[T*1000/n]*n
def combo(ips=30):
    b=dict(ips=ips,poing=.95,regard=(.8,-5),coup=8,fond=0,libre=1,vol=1,leve=.028,axe='pieds')
    A_,_=C.pose_capt(dict(b,f='14_01',a=944,b=1090));K_,_=C.pose_capt(dict(b,f='86_01',a=3868,b=4030,axe='bassin',regard=(.7,-3)))
    # la garde reste haute pendant le coup de pied : bras repris de la fin des directs, par rapport au buste
    g=A_[-5];Bg=g['capture']['buste']
    for p in K_:
        D=p['capture']['buste']@Bg.T
        for s in 'LR':
            p['capture']['bras'+s]=tuple(D@v for v in g['capture']['bras'+s])
            for k in ('hd','pn'):p[k+s]=D@g[k+s]
    o=C.colle(A_,K_,9);o=[dict(p) for p in o];n1=len(o)
    # entrée de projection, animée à la main, fondue dans la garde captée avant et après
    pas=G.mel(s0,u1,.6,yaw=36,fR=(.18,-.12,.13),fpR=22,tR=18);m=G.mel(u1,u2,.5,yaw=140,hip=(.27,0,.77),fL=(.27,.0,.12),fpL=14,tL=12)
    r1=G.mel(u1,u2,.55,yaw=138,hip=(.26,0,.79),fL=(.26,.0,.12),fpL=14,tL=12);r2=G.mel(s0,u1,.5,yaw=34,fR=(.12,-.12,.125),fpR=18,tR=14)
    e,_=G.joue([(0,s0),(.2,s0),(.42,pas),(.6,u1),(.8,m),(1.0,u2),(1.36,P(u2,hip=(.40,0,.775),pitch=43,bend=18,head=-12)),(1.64,r1),(1.88,u1),(2.12,r2),(2.42,s0),(2.75,s0)],[(1.0,0),(.36,1),(1.39,0)],ret=.45,equil=.6,souffle=.6,ips=ips)
    o=C.colle(o,[C.vers(p) for p in e],9,tourner=False)
    # boucle : la fin rejoint la garde de départ
    q=o[-9:];d=(q[4]['fL']+q[4]['fR'])/2-(A_[4]['fL']+A_[4]['fR'])/2;d[2]=0;n=len(o)
    for i in range(n):u=np.clip((i-n*.72)/(n*.28),0,1);u=u*u*(3-2*u);o[i]=C.place(o[i],np.eye(3),-d*u)
    for i in range(9):u=(i+1)/10;u=u*u*(3-2*u);o[n-9+i]=C.mix(o[n-9+i],A_[i],u)
    o=o[9:]
    o=C.sol(o,ips)
    return o,[1000/ips]*len(o)
VITES=dict(uchikomi=uchikomi,pompeVite=pompeVite,corde=corde,combo=combo)
