"""Exercices rapides : entrées de projection, pompes explosives, corde (à la main), enchaînement (captures + entrée à la main)."""
import numpy as np
from poses import *
import capture as C,main as M,gestes as G
from mouv import u15,PC
def uchikomi():
    # appel, pivot sur l'avant du pied, dos à l'ancrage, genoux fléchis, retour en garde
    ap=P(u0,hip=(-.055,0,.885),pitch=1,hL=(.48,-.08,-.06),hR=(.48,.08,-.06))
    pas=G.mel(u0,u1,.62,yaw=38,fR=(.20,-.12,.13),fpR=22,tR=18,hip=(.07,0,.86));m=G.mel(u1,u2,.5,yaw=140,hip=(.27,0,.77),fL=(.27,.0,.12),fpL=14,tL=12)
    r1=G.mel(u1,u2,.55,yaw=138,hip=(.26,0,.79),fL=(.26,.0,.12),fpL=14,tL=12);r2=G.mel(u0,u1,.55,yaw=42,fR=(.14,-.10,.125),fpR=18,tR=14)
    c=[(0,u0),(.22,ap),(.42,pas),(.58,u1),(.76,m),(.95,u2),(1.35,P(u2,hip=(.405,0,.695),pitch=32)),(1.62,r1),(1.86,u1),(2.08,r2),(2.35,u0),(2.6,u0)]
    return G.joue(c,[(.95,0),(.4,1),(1.0,0),(.25,1)],ret=.45,equil=.6,souffle=.6,ips=30)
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
        p=P(ST,**cR);p['hip']=A(-.005,0,.925+.052*e-.022*am);p['pitch']=2+1.5*am;p['bend']=1.5*am;p['head']=-1.5*am+.8*np.sin(w-.6)
        for s in 'LR':
            p['f'+s]=A(0,S1[s]*.10,.108+.045*e);p['fp'+s]=16+16*e;p['t'+s]=16-6*e;g=S1[s]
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
    e,_=G.joue([(0,s0),(.2,s0),(.42,pas),(.6,u1),(.8,m),(1.0,u2),(1.36,P(u2,hip=(.41,0,.69),pitch=33)),(1.64,r1),(1.88,u1),(2.12,r2),(2.42,s0),(2.75,s0)],[(1.0,0),(.36,1),(1.39,0)],ret=.45,equil=.6,souffle=.6,ips=ips)
    o=C.colle(o,[C.vers(p) for p in e],9,tourner=False)
    # boucle : la fin rejoint la garde de départ
    q=o[-9:];d=(q[4]['fL']+q[4]['fR'])/2-(A_[4]['fL']+A_[4]['fR'])/2;d[2]=0;n=len(o)
    for i in range(n):u=np.clip((i-n*.72)/(n*.28),0,1);u=u*u*(3-2*u);o[i]=C.place(o[i],np.eye(3),-d*u)
    for i in range(9):u=(i+1)/10;u=u*u*(3-2*u);o[n-9+i]=C.mix(o[n-9+i],A_[i],u)
    o=o[9:]
    o=C.sol(o,ips)
    return o,[1000/ips]*len(o)
VITES=dict(uchikomi=uchikomi,pompeVite=pompeVite,corde=corde,combo=combo)
