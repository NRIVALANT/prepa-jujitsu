"""Gestes relevés image par image sur de vraies démonstrations filmées (vidéos Pexels 7426039 et 5195148, licence libre) :
trajectoires, angles et rythme viennent des mesures (releves/*.npy) ; la vidéo elle-même n'est jamais réutilisée."""
import os
from main import *
from scipy.ndimage import gaussian_filter1d as gf
ICI=os.path.dirname(os.path.abspath(__file__))
lis=lambda u:u*u*(3-2*u)
def phase(R,fps,temps,m=60):
    """moyenne de plusieurs répétitions : chacune est ramenée à 0..1 (descente) puis 1..2 (remontée)"""
    L=[]
    for a,b,c in temps:
        t=np.r_[np.linspace(a,b,m,endpoint=False),np.linspace(b,c,m+1)]
        L.append(np.stack([np.interp(t*fps,np.arange(len(R)),x) for x in R.T],1))
    M=np.mean(L,0);e=(M[0]+M[-1])/2;u=np.linspace(0,1,len(M))[:,None];M=M+(e-M[0])*np.clip(1-u*6,0,1)+(e-M[-1])*np.clip(u*6-5,0,1)
    return gf(M,1.6,axis=0,mode='nearest')
def horloge(td,tp,tm,th,ips):
    """instants → avancement 0..2 ; départs et arrêts sans à-coup, tenue en bas (tp) et en haut (th)"""
    T=td+tp+tm+th;n=int(round(T*ips));t=np.arange(n)/ips
    return T,t,np.interp(t,[0,td,td+tp,td+tp+tm,T],[0,.985,1.015,2,2])
def squatLent(ips=24,amp=1.):
    import rig;rig.SOLIDE or rig.SOLIDE.append(1)
    R=np.load(ICI+'/releves/squat.npy');M=phase(R,30.,[(2.68,3.9,5.02),(5.02,6.1,7.18),(7.18,8.36,9.47)]);m=(len(M)-1)//2
    T,t,q=horloge(4.,.4,2.,.5,ips);q=gf(q,1.5,mode='nearest')
    X=np.stack([np.interp(q*m,np.arange(len(M)),x) for x in M.T],1);out=[]
    h0=M[0,0]
    for i,x in enumerate(X):
        w=2*np.pi*t[i]/T;h=1-(h0-x[0])*amp-.004;pr=np.clip((h0-x[0])/.6,0,1);inc=4+(x[2]-M[0,2])*(.94)
        dos=5*pr;p=P(pitch=inc-.5*dos,bend=dos,head=-.62*inc+3*pr,yaw=.4*np.sin(w),roll=.3*np.sin(w+1),curl=.22)
        p['hip']=A(-(x[1]-M[0,1])*.93*JAM-.005,.004*np.sin(w+.6),h*JAM+.075)
        for s in 'LR':
            g=S1[s];p['f'+s]=A(0,.155*g,.075);p['fy'+s]=14*g;p['k'+s]=A(1,.34*g,0)
        # bras : angle mesuré, depuis la vraie épaule
        a=np.radians(np.clip(x[3],-14,84)*(1+.0*g));d=A(np.sin(a),0,-np.cos(a));av=np.clip(np.sin(a),0,1);fl=np.radians(180-np.clip(x[5]+4,150,172))
        for _ in range(2):
            O=solve(p)[1]
            for s in 'LR':
                g=S1[s];L=sum(REST['arm'+s][2:])*np.cos(fl/2);e=nrm(d+A(0,g*(.16*(1-av)-.03*av),0));o=O['upperarm01.'+s]
                p['h'+s]=o+e*L;p['e'+s]=A(-.75*(1-av)-.1,g*.45,-.9*av);p['hd'+s]=nrm(e+A(0,-.05*g,0)+.22*av*A(np.cos(a),0,np.sin(a)));p['pn'+s]=A(-.25*(1-av),-g*(1-.35*av),-.75*av)
        out.append(p)
    return out,[1000/ips]*len(out)
def pompe(ips=24):
    R=np.load(ICI+'/releves/pompe.npy');fps=29.97
    # hauteur d'épaule au-dessus des mains : 2e et 3e répétitions, les plus nettes
    M=phase(R,fps,[(1.25,3.62,5.0),(5.35,7.95,9.6)]);m=(len(M)-1)//2
    h=M[:,2];u=(h.max()-h)/(h.max()-h.min());u=np.clip((u-.03)/.95,0,1);u=gf(u,1.5,mode='nearest')
    nez=M[:,5]-M[:,2];nez=(nez[0]-nez)/(nez[0]-nez.min());ec=np.clip((M[:,4]-28)/(68-28),0,1)
    _,_,O,_=etat(24);hx=O['upperarm01.L'][0]-.02
    def f(phi):
        T_,O=etat(phi,hx=hx,bend=0)[1:3];return deforme(V[CH],WM[CH],T_)[:,2].min()
    g=np.linspace(0,30,61);z=np.array([f(x) for x in g]);bas_=np.interp(.045,z,g)
    def coude(x):
        O=etat(x,hx=hx,bend=1.)[2];return np.degrees(np.arccos(np.clip(nrm(O['upperarm01.L']-O['lowerarm01.L'])@nrm(O['wrist.L']-O['lowerarm01.L']),-1,1)))
    haut=np.interp(168,[coude(x) for x in g],g)
    # rythme réel : 2,4 s de descente dont 1 s freinée en haut, arrêt court, poussée franche ; repos en haut raccourci
    td,tp,tm,th=1.75,.4,.85,.35;T=td+tp+tm+th;n=int(round(T*ips));out=[]
    i0=np.argmax(u>.02);i1=np.argmax(u>.985);i2=len(u)-np.argmax(u[::-1]>.985);f_=PC([0,td,td+tp,td+tp+tm,T+1e-6],[i0/m*.6,i1/m,i2/m,1.93,2]);dq=lambda t:f_(t%T)
    for i in range(n):
        t=i/ips;q=dq(t);I=lambda y,q=q:np.interp(q*m,np.arange(len(y)),y);x=I(u);w=2*np.pi*t/T;v=(I(u,dq(t+.03))-I(u,dq(t-.03)))/.06
        eff=np.clip(-v/3,0,1);phi=haut+(bas_-haut)*x
        p=corps(phi,s=5*x,hx=hx,la=.25,bend=1.*(1-x)-2.4*x-1.5*eff,head=-6-10*(1-I(nez))+3*x,fuite=-.42+.25*I(ec),pli=0)
        p['hip']=p['hip']+A(0,.0025*np.sin(w),-.012*eff);p['yaw']=.25*np.sin(w+1.1);p['roll']=.35*np.sin(w-.4);out.append(p)
    # même phase de départ et de fin
    print('pentes',bas_,haut,n);return out,[1000/ips]*n

import gestes as G,poses as K,rapides as Q
SE=G.SE
def suivi(t,cles):
    x,y=np.array(cles,float).T;return float(np.interp(t,x,y))
def pas_(t,a,b):return float(lis(np.clip((t-a)/(b-a),0,1)))
def bras_(p,ang,flex=18,ecart=.12,paume=None):
    """bras tendus ou souples, angle depuis la verticale (degrés, + devant), depuis la vraie épaule ; ang peut différer à gauche et à droite"""
    for _ in range(2):
        O=solve(p)[1]
        for s in 'LR':
            g=S1[s];a=np.radians(ang[s] if isinstance(ang,dict) else ang);f=np.radians(flex[s] if isinstance(flex,dict) else flex)
            L=sum(REST['arm'+s][2:])*np.cos(f/2);e=nrm(A(np.sin(a),g*ecart,-np.cos(a)));p['h'+s]=O['upperarm01.'+s]+e*L;p['rel']=0.
            av=max(0,np.sin(a));p['e'+s]=A(-1+.7*av,g*.45,-.5*av);p['hd'+s]=nrm(e+A(np.sin(f/2)*np.cos(a),0,np.sin(f/2)*np.sin(a)+.1*av));p['pn'+s]=A(-.25,-g,-.4*av)
    return p
def squatChaise(ips=24):
    """même trajectoire que le squat relevé, arrêtée à hauteur de chaise ; les mains tiennent l'élastique aux épaules"""
    R=np.load(ICI+'/releves/squat.npy');M=phase(R,30.,[(2.68,3.9,5.02),(5.02,6.1,7.18),(7.18,8.36,9.47)]);m=(len(M)-1)//2
    prof=np.clip((M[0,0]-M[:,0])/(M[0,0]-.5),0,1.0);i1=np.argmax(prof>.995);i2=len(M)-np.argmax(prof[::-1]>.995)-1
    td,tp,tm,th=2.1,.35,1.25,.5;T=td+tp+tm+th;n=round(T*ips);a_=SE('squatChaise',0);out=[]
    f=PC([0,td,td+tp,td+tp+tm,T],[0,i1,i2,len(M)-1,len(M)-1]) ;ref=M[i1,1]-M[0,1]
    for i in range(n):
        t=i/ips;q=float(f(t));I=lambda y:np.interp(q,np.arange(len(M)),y);u=I(prof);w=2*np.pi*t/T;r=(I(M[:,1])-M[0,1])/ref;inc=3+(I(M[:,2])-M[0,2])*.92
        p=P(a_,hip=A(-.355*np.clip(r,0,1.02),.004*np.sin(w+.6),.93-(.93-.56)*u),pitch=inc-.5*5*u,bend=5*u,head=-.62*inc+2*u,yaw=.4*np.sin(w),roll=.3*np.sin(w+1));out.append(p)
    return out,[1000/ips]*n
def lever(ips=24):
    """lever et assise relevés sur une vraie personne (CMU 113_15) : le buste bascule d'abord, puis les jambes poussent"""
    M=np.load(ICI+'/releves/lever.npy');tu,ts,td,ta=.85,.5,2.1,.55;T=tu+ts+td+ta;n=round(T*ips);out=[]
    f1=PC([0,tu],[440,612]) ;f2=PC([0,td],[22,238]);h1=M[606:625,0].max();h0=M[430,0]
    X=[]
    for i in range(n):
        t=i/ips;a=M[int(0)]
        g=lambda q:np.array([np.interp(q,np.arange(len(M)),y) for y in M.T])
        if t<tu:x=g(481+131*lis(t/tu)**.9)
        elif t<tu+ts:x=g(612)*(1-pas_(t,tu,tu+ts))+g(22)*pas_(t,tu,tu+ts)
        elif t<tu+ts+td:x=g(22+212*lis((t-tu-ts)/td))
        else:v=pas_(t,tu+ts+td,T);x=g(234)*(1-v)+g(481)*v
        X.append(x)
    X=gf(np.array(X),1.,axis=0,mode='wrap');zb=X[:,0].min();zh=X[:,0].max();xb=X[np.argmin(X[:,0]),1]
    for i,x in enumerate(X):
        w=2*np.pi*i/n;u=np.clip((x[0]-zb)/(zh-zb),0,1);inc=x[2];b=.18*inc+2
        p=P(hip=A(-.375*np.clip(x[1]/xb,-.06,1.02),.003*np.sin(w),.55+(.932-.55)*u),pitch=inc-.5*b,bend=b,head=-.6*inc+2,yaw=.4*np.sin(w),curl=.3,**{k:v for k,v in K.SQ.items()})
        v=(1-u)**.8;out.append(bras_(p,float(4+50*v),flex=float(16+44*v*(1-.5*np.clip(inc/50,0,1))),ecart=.12)) # bras devant pour l'équilibre, sans pousser sur la chaise
    return out,[1000/ips]*n
def fente(ips=24):
    """fente arrière : le pied part et se pose, puis le corps descend droit ; genou avant à 84°, buste vertical (photos de coach)"""
    td,tp,tm,th=1.55,.3,1.25,.5;T=td+tp+tm+th;n=round(T*ips);out=[]
    for i in range(n):
        t=i/ips;w=2*np.pi*t/T
        s=pas_(t,.02,.60*td) if t<td+tp else 1-pas_(t,td+tp+.38*tm,td+tp+tm)
        x=pas_(t,.05,.85*td) if t<td+tp else 1-pas_(t,td+tp+.05,td+tp+tm*.97)
        z=pas_(t,.16*td,td) if t<td+tp else 1-pas_(t,td+tp,td+tp+.88*tm)
        lev=np.sin(np.pi*s)**1.2;fp=66*(.55*s**1.5+.45*z*s);hip=A(-.355*x,.022*np.sin(np.pi*min(s,1))*(1-z),.932-.352*z)
        p=P(K.ST,hip=hip,pitch=2+4*z+2.5*lev,head=-2-2*z,roll=.4*np.sin(w),yaw=-1.5*lev,fL=(0,.115,.075),fR=(-.77*s,-.115,.075+.0985*np.sin(np.radians(fp))+.05*lev),fpR=fp,tR=.9*fp*(1-.6*lev),kR=(1,-.03,-.6*z),kL=(1,.06,0),curl=.35)
        out.append(bras_(p,{'L':-4-10*z,'R':4+16*z},flex=26,ecart=.13))
    return out,[1000/ips]*n
def pont_(k):
    """trajectoire déjà posée au sol, bras le long du corps paumes au sol comme sur les photos de coach"""
    ps,ms=G.LENTS[k]()
    for p in ps:
        for s in 'LR':g=S1[s];p['h'+s]=A(.05,g*.285,.032);p['e'+s]=A(-.2,g,.1);p['hd'+s]=A(1,.05*g,0)
    return ps,ms
def pont():return pont_('pont')
def pontNu():return pont_('pontNu')
def _tir(*d,**k):
    a_=P(SE('tirage',0),pitch=5,bend=3,hL=(.47,.10,1.30),hR=(.47,-.10,1.30),head=-3)
    b_=P(SE('tirage',1),pitch=-3,bend=-3,hL=(.035,.215,1.10),hR=(.035,-.215,1.10),eL=(-1,.10,-.25),eR=(-1,-.10,-.25),head=3,hip=(-.045,0,.895))
    m=G.mel(a_,b_,.5,hL=(.27,.17,1.19),hR=(.27,-.17,1.19));return G.aller(a_,b_,*d,(.5,m),(.5,m),**k)
def tirage():return _tir(1.05,.7,1.9,.3,ret=-.6) # rythme relevé : tirer, serrer, revenir deux fois plus lentement
def tirageVite():return _tir(.34,.4,1.75,.45,ret=-.25)
def gainage():
    g=P(SE('gainage',1),hip=(0,0,.262),pitch=86,head=-10,hL=(.69,.14,.05),hR=(.69,-.14,.05),bend=-1);return G.joue([(0,g),(1.8,P(g,hip=(0,0,.258),pitch=85.6,head=-9)),(3.6,g)],[(3.6,1)],souffle=2.4,equil=.6,figes=('hL','hR'),ips=30)
def lateral():
    # bras libre allongé sur la cuisse, sans entrer dans le corps
    a_=P(SE('lateral',0),head=0,hR=(-.165,-.045,.425),hdR=(-1,-.15,-.22),pnR=(-.2,.1,-1),eR=(.1,-.6,1),curl=.2);b_=P(SE('lateral',1),hip=(0,0,.372),hR=(-.12,-.02,.615),hdR=(-1,-.03,-.42),pnR=(-.4,.05,-1),eR=(.1,-.6,1),curl=.2)
    return G.aller(a_,b_,1.15,2.0,1.4,.4,ret=.5,figes=('hL',))
def hanches():
    a_,b_,c_=(SE('hanches',i) for i in range(3));s=P(K.ST,**K.W);s=P(s,hip=(0,.01,.93));d=P(s,fR=(-.10,-.13,.125),fpR=24,tR=20)
    a_=P(a_,hip=(0,.025,.93),pitch=-2,fR=(.27,-.13,.565),fpR=8);b_=P(b_,hip=(0,.04,.93),fR=(-.0,-.44,.56),fpR=14,roll=3);c_=P(c_,hip=(.03,.02,.93),fR=(-.46,-.20,.50),pitch=6)
    return G.joue([(0,s),(.95,a_),(1.95,b_),(2.95,c_),(3.65,d),(4.1,s),(4.4,s)],[(4.1,0),(.3,1)],ret=.6,equil=1.1,figes=('hL',))
def genouElas():
    a_,b_=SE('genouElas',0),SE('genouElas',1);a_=P(a_,hip=(0,.01,.93),hdR=(.15,.02,-1),curl=.5);b_=P(b_,hip=(.0,.025,.93),pitch=1,fR=(.33,-.12,.545),fpR=-4,hR=(.20,-.27,1.10),eR=(-1,-.3,-.4),hdR=(.8,.1,.5),curl=.6)
    m=G.mel(a_,b_,.5,fR=(.10,-.12,.28),fpR=16);return G.aller(a_,b_,.95,.75,1.7,.35,(.5,m),(.5,m),ret=.6,figes=('hL',))
def jambeCote():
    a_,b_=SE('jambeCote',0),SE('jambeCote',1);return G.aller(a_,P(b_,fR=(-.71,-.02,.40),roll=-6,hip=(.035,0,.928)),.95,.65,1.7,.35,ret=.45,figes=('hL',))
def kickLent():
    """coup de pied latéral : genou armé haut, le pied d'appui pivote talon vers la cible, puis la jambe s'étend"""
    a_,b_,c_=(SE('kickLent',i) for i in range(3));b_=P(b_,fR=(-.27,-.24,.74),kR=(.5,-1,1.),fyL=22,hip=(.02,0,.925));c_=P(c_,fyL=48,fR=(-.88,-.05,1.0),roll=-32,hip=(.03,0,.925))
    return G.joue([(0,a_),(1.1,b_),(1.35,b_),(2.2,c_),(3.4,c_),(4.2,b_),(4.4,b_),(5.4,a_),(5.7,a_)],[(1.1,0),(.25,1),(.85,0),(1.2,1),(.8,0),(.2,1),(1.0,0),(.3,1)],ret=.4,equil=1.4,figes=('hL',))
def fenteBasse():
    """étirement du fléchisseur : tout le bassin avance, le buste reste droit, mains sur la cuisse avant"""
    m=dict(rel=0,hdL=(.75,-.45,-.45),hdR=(.75,.6,-.45),pnL=(0,-.2,-1),pnR=(0,.2,-1),eL=(-.6,1,-.2),eR=(-.6,-1,-.2),curl=.12)
    a_=P(SE('fenteBasse',0),hip=(-.02,0,.53),pitch=2,**{**m,'hL':(.33,.15,.695),'hR':(.34,.035,.705)});b_=P(SE('fenteBasse',1),hip=(.235,0,.452),pitch=-3,bend=-4,head=2,**{**m,'hL':(.50,.15,.655),'hR':(.51,.035,.67)})
    return G.aller(a_,b_,1.5,1.9,1.5,.5,ret=.7,souffle=1.6)
def epaules():
    ex=dict(eL=(-.2,1,-.3),eR=(-.2,-1,-.3));a_,b_,c_=(P(SE('epaules',i),**ex) for i in range(3));a_=P(a_,hL=(.40,.44,1.30),hR=(.40,-.44,1.30));b_=P(b_,hL=(.27,.44,1.70),hR=(.27,-.44,1.70));c_=P(c_,hL=(-.10,.43,1.82),hR=(-.10,-.43,1.82))
    return G.joue([(0,a_),(1.2,b_),(2.2,c_),(2.7,c_),(3.8,b_),(5.0,a_),(5.3,a_)],[(2.2,0),(.5,1),(2.3,0),(.3,1)],ret=.4,souffle=1.3)
def montees(ips=30,T=1.3):
    """montées de genoux relevées sur un coach (vidéo Pexels 6326753, ralenti remis à vitesse douce), sans saut : l'appui reste au sol"""
    D=np.load(ICI+'/releves/montees.npz')['D'][:32];m_=np.array([1,-1,1.]);J={}
    for nom,(g,d,rg,rd) in dict(pied=(27,28,23,24),main=(15,16,11,12)).items():
        a=D[:,g]-D[:,rg];b=(D[:,d]-D[:,rd])*m_;J[nom]=gf((a+np.roll(b,16,0))/2,1.4,axis=0,mode='wrap')
    n=round(T*ips);out=[]
    for i in range(n):
        q=32*i/n;w=2*np.pi*i/n;p=P(K.ST,curl=.35,pitch=1.5,head=-1.5)
        e=lambda y,s:np.array([np.interp((q+(16 if s=='R' else 0))%32,np.arange(33),np.r_[c,c[:1]]) for c in y.T])
        lib={s:np.clip((e(J['pied'],s)[2]+.70)/.36,0,1) for s in 'LR'} # 1 : genou en haut
        p['hip']=A(0,.022*(lib['R']-lib['L']),.928+.012*abs(lib['L']-lib['R']));p['yaw']=5*(lib['R']-lib['L'])*1.;p['twist']=-9*(lib['R']-lib['L']);p['roll']=-1.5*(lib['R']-lib['L'])
        for s in 'LR':
            g=S1[s];x=e(J['pied'],s);v=lis(np.clip(lib[s]*1.5,0,1));sol_=A(-.01,.085*g,.08);air=A(x[0]*1.12+.03,.10*g,p['hip'][2]+x[2]*1.1+.02)
            p['f'+s]=sol_*(1-v)+air*v;autre=lib['R' if s=='L' else 'L'];tal=10*autre*(1-v);p['fp'+s]=tal+34*np.sin(np.pi*v)*.6+10*v;p['t'+s]=tal+14*np.sin(np.pi*min(1,v*1.6));p['f'+s][2]+=.0022*tal;p['k'+s]=A(1,.06*g,.2)
        O=solve(p)[1]
        for s in 'LR':
            g=S1[s];x=e(J['main'],s);sw=lib['R' if s=='L' else 'L']-lib[s];p['h'+s]=O['upperarm01.'+s]+A(.25+.10*sw,g*.085,-.235+.06*sw);p['e'+s]=A(-1,g*.35,-.5);p['hd'+s]=A(1,-g*.1,.22*sw);p['pn'+s]=A(0,-g*.75,-.6)
        out.append(p)
    return out,[1000/ips]*n
def corde():
    ps,ms=Q.corde();n=len(ps)
    for i,p in enumerate(ps): # bras relevés sur la vidéo Pexels 6326812 : coudes bas, mains écartées à hauteur de hanches
        w=2*np.pi*i/n;h=max(0,-np.cos(w));am=max(0,np.cos(w));p['hip'][2]-=.012*am;p['pitch']+=1.5
        for s in 'LR':g=S1[s];p['h'+s]=A(.10+.028*np.sin(w),g*.415,1.0+.025*np.cos(w)+.03*h**.8);p['e'+s]=A(-1,g*.25,-.5);p['hd'+s]=A(.55,g*(.85+.1*np.cos(w)),-.12+.36*np.sin(w))
    return ps,ms
def pompeVite(ips=30):
    """même forme que les pompes relevées, poussée jusqu'au décollage des mains"""
    _,_,O,_=etat(24);hx=O['upperarm01.L'][0]-.03
    cles=[(0,2.9,0,0),(.18,2.9,0,0),(.40,17,0,0),(.47,21.2,0,0),(.57,23.8,.05,.25),(.65,23.6,.055,.3),(.76,20.2,0,0),(.90,15.6,0,0),(1.14,19.0,0,0),(1.40,19.0,0,0),(2.35,4.6,0,0),(2.6,2.9,0,0)]
    X=np.array(cles);T=X[-1,0];t=X[:,0];f=PC(np.r_[t[:-1]-T,t,t[1:]+T],np.concatenate([X[:-1],X,X[1:]])[:,1:],axis=0);out=[];ts,ms=G.horl([(T,0)],ips)
    for q in ts:
        phi,_,pli=f(q);hz=float(PC([0,.47,.57,.655,.735,.77,.80,3],[0,0,.055,.088,.040,.014,0,0])(q));u=np.clip((19.4-phi)/16.5,0,1);w=2*np.pi*q/T
        out.append(corps(phi,s=5*u,hx=hx,la=.25,bend=1.2-3.2*u+.5*np.sin(w),head=-6-9*u+1*np.sin(2*w),roll=.4*np.sin(w),fuite=-.17-.25*u,hz=max(0,hz),pli=max(0,pli)))
    return out,ms
# entrée de projection relue sur une vraie projection de hanche (vidéo Pexels 6766140) : genoux fléchis et buste droit pendant l'entrée,
# puis les jambes poussent et le buste bascule
Q.v2=Q.mains(P(K.u2,hip=(.385,0,.665),pitch=17,bend=6),(.40,-.10,.06),(.25,.05,.09),(0,.5,-1),(.1,-.35,-1),(1,-.2,-.1),(.9,.3,.1),head=-4)
Q.v3=Q.mains(P(K.u2,hip=(.385,0,.775),pitch=44,bend=20),(.35,-.17,-.13),(.29,.06,-.03),(0,.6,-1),(.1,-.3,-1),(.8,-.5,-.2),(.8,.4,-.1),head=-12)
def uchikomi():return Q.uchikomi()
def combo():return Q.combo()
Q.u2=P(K.u2,hip=(.40,0,.67),pitch=18,bend=7)
MODELE={k:globals()[k] for k in 'squatLent pompe squatChaise lever fente pont pontNu tirage gainage lateral hanches genouElas jambeCote kickLent fenteBasse epaules montees corde pompeVite uchikomi combo'.split()}
