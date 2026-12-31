"""Gestes du nouveau programme (sans barre de traction), leurs accessoires (sac à dos, serviette, ancrage derrière soi) et la couleur des élastiques."""
import numpy as np,os
from poses import *
import poses as K
from rig import *
JAUNE,BLEU,ROUGE='#dc9f0e','#1f5fb0','#b3231f'
COUL=dict(squatChaise=JAUNE,tirage=BLEU,tirageLourd=JAUNE,pompeElas=JAUNE,tirageUn=BLEU,poingElas=BLEU,kickElas=BLEU,genouElas=BLEU,pont=BLEU,epaules=BLEU,uchikomi=ROUGE)
SANS_BOUCLE=('sautLongueur',)
ACC=dict(bulgare=['chaise','loin','sacDos'],souleve=['sacMains'],pontUne=['sacBassin'],sautSac=['sacVentre'],sautLongueur=[],tirageLourd=['ancre1','serviette'],tirageUn=['ancre1'],pompeElas=['dosElas'],
  poingElas=['ancreDos'],gainageSac=['sacDos'],kickElas=['ancreBas'],kickVite=[],ecart=[],accel=[],cercles=[],auSol=[])
AN1=A(1.09,-.04,1.24);AN2=A(-1.02,-.20,1.18);AN3=A(-1.02,-.16,.24)
G_=lambda:__import__('gestes')
M_=lambda:__import__('modele')
def _cycle(cles,ips=30,**k):
    """boucle à vitesse pleine : clés (instant, pose)"""
    return G_().joue(cles,[(cles[-1][0],0)],ips=ips,**k)
# --- jambes, sac sur le dos ---
_SAN=dict(rel=1,hL=(.155,-.045,-.135),hR=(.155,.045,-.135),eL=(-.2,.45,-1),eR=(-.2,-.45,-1),hdL=(-.10,-.35,1),hdR=(-.10,.35,1),pnL=(-1,-.1,-.1),pnR=(-1,.1,-.1),curl=.95)
def bulgare():
    c=dict(fL=(.27,.10,a),fyL=4,kL=(1,.12,0),fR=(-.40,-.12,.512),fpR=148,tR=0,fyR=0,kR=(.5,-.05,-1),**_SAN)
    h=P(hip=(.055,0,.885),pitch=7,bend=3,head=-5,**c);b=P(hip=(-.015,0,.515),pitch=21,bend=4,head=-15,**c)
    m=G_().mel(h,b,.5,hip=(.012,0,.70),pitch=16)
    return G_().aller(h,b,2.,.25,.85,.6,(.5,m),(.5,m),ret=.35,equil=.8,figes=())
def souleve(ips=24):
    lis=M_().lis;pas_=M_().pas_;td,tb,tm,th=3.,.25,1.1,.6;T=td+tb+tm+th;n=round(T*ips);out=[]
    for i in range(n):
        t=i/ips;w=2*np.pi*t/T;u=pas_(t,0,td) if t<td+tb else 1-pas_(t,td+tb,td+tb+tm);inc=4+58*u
        q=np.radians(8+78*u);p=P(ST,hip=(-.135*u,.045+.004*np.sin(w),.925-.055*u),pitch=inc-3*u,bend=3*u,head=-.42*inc+1,fL=(0,.075,a),fyL=2,kL=(1,.08,0),roll=.5*np.sin(w),curl=.95,kR=(.6,-.05,-1))
        L=.853-.05*np.sin(np.pi*u)*(1-u);j=solve(p)[1]['upperleg01.R'];p['fR']=A(j[0]-L*np.sin(q),-.10,max(j[2]-L*np.cos(q),.13));p['fpR']=10+74*u;p['tR']=10*(1-u)
        for _ in range(2):
            O=solve(p)[1]
            for s in 'LR':
                g=S1[s];o=O['upperarm01.'+s];x=.115+.0*u;dz=.50;p['h'+s]=A(max(o[0]-.10*u,.17-.0*u)*1.,g*.095,o[2]-dz) if u>.0 else A(.17,g*.095,o[2]-dz)
                p['e'+s]=A(-1,g*.5,0);p['hd'+s]=A(.05,-.12*g,-1);p['pn'+s]=A(-1,0,0)
        out.append(p)
    return out,[1000/ips]*n
def pontUne():
    # jambe droite levée dans l'alignement de la cuisse ; les mains tiennent le sac posé sur les hanches
    def f():
        b0,b1=P(K.SEQ['pont'][0][0][0]),P(K.SEQ['pont'][0][1][0]);h=dict(eL=(-.6,1,.1),eR=(-.6,-1,.1),hdL=(.75,-.55,.25),hdR=(.75,.55,.25),pnL=(0,-1,0),pnR=(0,1,0),curl=.35)
        x=P(b0,fL=(.42,.07,a),fR=(.72,-.10,.44),fpR=-58,kR=(0,0,1),kL=(1,.02,1),hL=(-.06,.215,.245),hR=(-.06,-.215,.245),**h);y=P(b1,hip=(-.075,0,.335),pitch=-126,bend=17,head=18,fL=(.42,.07,a),fR=(.67,-.10,.64),fpR=-46,kR=(0,0,1),kL=(1,.02,1),hL=(-.10,.215,.475),hR=(-.10,-.215,.475),**h)
        ps,ms=G_().au_sol(G_().aller(x,y,1.,1.,2.,.35,ret=.35,equil=.3,figes=('hL','hR')))
        for p in ps: # les mains suivent le bassin
            Rp=rot(Y,np.radians(p['pitch']))
            for s in 'LR':p['h'+s]=p['hip']+Rp@A(.185,S1[s]*.205,.095)
        return ps,ms
    return G_().garde('pontUne',f)
# --- sauts ---
def sautSac():
    import capture as C
    ps,ms=C.poses('saut')
    for p in ps:
        B_=p['capture']['buste'];p['curl']=.55
        for s in 'LR':
            g=S1[s];p['capture']['bras'+s]=(B_@nrm(A(.50,.22*g,-.84)),B_@nrm(A(.42,-.86*g,.30 if s=='L' else .02)));p['hd'+s]=B_@nrm(A(.05,-1*g,.22 if s=='L' else .0));p['pn'+s]=B_@A(-1,0,0)
    return ps,ms
def _seul(cles,T,ips):
    """geste qui avance : pas de retour au départ"""
    from mouv import vec,dev,KEYS,DIM,PC
    t=np.array([c[0] for c in cles],float);f=PC(t,np.array([vec(c[1]) for c in cles]),axis=0);n=round(T*ips);return [dev(f(min(i/ips,t[-1]))) for i in range(n)],[1000/ips]*n
def sautLongueur(ips=30):
    SQ_={k:v for k,v in K.SQ.items() if k[0]!='f' or k[1]=='y'};D=1.75;tl=dict(eL=(-.8,.7,0),eR=(-.8,-.7,0),curl=.35)
    deb=P(hip=(-.8,0,.93),pitch=3,head=-2,hL=(-.72,.31,.95),hR=(-.72,-.31,.95),fL=(-.8,.13,a),fR=(-.8,-.13,a),**SQ_,**tl)
    mont=P(deb,hip=(-.79,0,.935),pitch=2,hL=(-.42,.30,1.55),hR=(-.42,-.30,1.55),fpL=6,fpR=6,tL=6,tR=6,fL=(-.8,.13,a+.012),fR=(-.8,-.13,a+.012))
    acc=P(deb,hip=(-.97,0,.62),pitch=50,bend=6,head=-26,hL=(-1.20,.33,.98),hR=(-1.20,-.33,.98))
    pou=P(deb,hip=(-.44,0,.93),pitch=30,head=-16,hL=(.10,.27,1.42),hR=(.10,-.27,1.42),fL=(-.735,.13,.185),fR=(-.735,-.13,.185),fpL=62,fpR=62,tL=58,tR=58)
    vol=P(pou,hip=(.12,0,1.06),pitch=20,bend=4,head=-10,hL=(.62,.27,1.62),hR=(.62,-.27,1.62),fL=(-.12,.13,.50),fR=(-.12,-.13,.50),fpL=48,fpR=48,tL=20,tR=20)
    ext=P(vol,hip=(.58,0,.90),pitch=36,bend=14,head=-18,hL=(1.08,.26,1.10),hR=(1.08,-.26,1.10),fL=(.80,.14,.26),fR=(.80,-.14,.26),fpL=-12,fpR=-12,tL=0,tR=0)
    rec=P(deb,hip=(.66,0,.66),pitch=44,bend=10,head=-22,fL=(D-.8,.14,a),fR=(D-.8,-.14,a),hL=(1.40,.27,.93),hR=(1.40,-.27,.93))
    bas_=P(rec,hip=(.74,0,.575),pitch=46);fin=P(deb,hip=(D-.8,0,.93),hL=(D-.72,.31,.95),hR=(D-.72,-.31,.95),fL=(D-.8,.14,a),fR=(D-.8,-.14,a))
    c=[(0,deb),(.18,deb),(.55,mont),(.98,acc),(1.06,acc),(1.29,pou),(1.50,vol),(1.71,ext),(1.80,rec),(1.96,bas_),(2.55,bas_),(3.15,fin),(3.6,fin)]
    ps,ms=_seul(c,3.6,ips)
    from capture import bas
    for i,p in enumerate(ps): # jamais sous le tatami
        t=i/ips
        for s in 'LR':
            for _ in range(3):
                z=np.sort(bas(solve(p)[0],s))[:4].mean();air=1.31<t<1.79
                if z<0 or not air:p['f'+s][2]-=z
    return ps,ms
# --- tirages à un bras ---
def _tir1(d,ret,x0,fort):
    c=dict(K.PULL);c.update(hL=(-.055,.235,1.0),eL=(-.7,1,0),hdL=(.72,-.45,-.52),pnL=(0,-1,.1),curl=1.,hdR=(1,0,0),pnR=(0,1,0),eR=(-1,-.22,-.5));u=x0-.06;c['fL']=(.20-u,.12,a);c['fR']=(-.24-u,-.14,a)
    h=P(**{**c,'hip':(-.03-x0,0,.885),'pitch':7,'bend':2,'head':-4,'twist':10,'hR':(.555-x0,-.10,1.27)});b=P(h,hip=(-.05-x0,0,.89),pitch=1,bend=-2,head=1,twist=-6,hR=(.0-x0,-.235,1.10),eR=(-1,-.12,-.2))
    m=G_().mel(h,b,.5,hR=(.25-x0,-.18,1.18));return G_().aller(h,b,*d,(.5,m),(.5,m),ret=ret,figes=('hL',))
def tirageLourd():return _tir1((1.,2.,2.,.4),-.5,.16,1)
def tirageUn():return _tir1((.9,1.,2.,.35),-.5,.06,0)
def pompeElas():
    ps,ms=M_().pompe();return ps,ms
def gainageSac():return M_().gainage()
# --- frappes ---
def poingElas(ips=30):
    arme=P(K.s0,hip=(.045,0,.86),twist=12,hR=(.23,.07,.05),fpR=26,tR=26);s2=P(K.s2,hdR=(1,.05,.05),hR=(.55,.06,.10))
    r=G_().mel(K.s0,s2,.35)
    return G_().joue([(0,K.s0),(.35,K.s0),(.56,arme),(.80,s2),(.90,s2),(1.22,r),(1.62,K.s0),(2.0,K.s0)],[(.35,1),(1.27,0),(.38,1)],ret=.25,equil=1.2,souffle=.6,ips=ips)
def _kick(k,ips=30):
    B0=dict(K.GU);g=P(**B0)
    lev=P(g,hip=(.10,.045,.885),yaw=14,pitch=2,roll=-9,bend=8,twist=-14,hyaw=-6,fL=(.20,.085,.082),fyL=26,fpL=7,tL=7,fR=(.03,-.36,.50),fpR=62,plR=22,tR=0,fyR=0,kR=(1,-.35,.6),kL=(1,.3,0),hR=(.20,.04,-.01))
    arm=P(lev,hip=(.15,.07,.905),yaw=56,pitch=0,roll=-29,bend=6,twist=-28,hyaw=-22,head=8,fyL=42,fpL=10,tL=10,fR=(.30,-.42,.83),fpR=60,kR=(.95,-.25,.30),kL=(1,.7,0),foll=-.9,plR=40,hR=(.17,.0,-.07),eR=(-.1,-.5,-1))
    fr=P(arm,hip=(.18,.07,.905),yaw=90,pitch=2,roll=-41,bend=5,twist=-44,hyaw=-42,head=26,fyL=46,kL=(1,.9,0),fR=(1.03,-.05,.92),kR=(1,-.02,.12),plR=48,hR=(.13,-.05,-.13),eR=(-.3,-.6,-1))
    ret=P(arm,yaw=50,fR=(.36,-.38,.76));pose_=P(lev,yaw=-6,hip=(.05,.02,.88),fR=(-.10,-.26,.24))
    c=[(0,g),(.25,g),(.45,lev),(.60,arm),(.735,fr),(.79,fr),(.96,ret),(1.18,pose_),(1.42,g),(1.9,g)];c=[(round(t*k,4),p) for t,p in c]
    ps,ms=G_().joue(c,[(c[1][0],1),(c[-2][0]-c[1][0],0),(round(c[-1][0]-c[-2][0],4),1)],ret=.12,equil=.8,souffle=.5,ips=ips)
    from capture import bas
    for p in ps: # le pied d'appui reste au sol
        for _ in range(3):p['fL'][2]-=np.sort(bas(solve(p)[0],'L'))[:4].mean()
        z=np.sort(bas(solve(p)[0],'R'))[:4].mean();p['fR'][2]-=min(z,0)
    return ps,ms
def kickElas():return _kick(1.18)
def kickVite():return _kick(.88)
# --- au sol ---
def ecart():
    y=-68;w=tourne(y);an=np.radians(52);l=.85;c,s=np.cos(an)*l,np.sin(an)*l+.10
    q=dict(yaw=y,fL=w(c,s,.075),fR=w(c,-s,.075),fyL=52,fyR=-52,fpL=-76,fpR=-76,kL=(-.1,.0,1),kR=(-.1,.0,1),eL=(-.4,1,.1),eR=(-.4,-1,.1),hdL=(1,-.1,0),hdR=(1,.1,0),pnL=(0,0,-1),pnR=(0,0,-1),curl=.06)
    a_=P(hip=(0,0,.115),pitch=4,bend=10,head=-4,hL=w(.40,.13,.035),hR=w(.40,-.13,.035),**q);b_=P(hip=(0,0,.115),pitch=30,bend=22,head=-6,hL=w(.66,.12,.035),hR=w(.66,-.12,.035),**q)
    return G_().garde('ecart',lambda:G_().assis(G_().aller(a_,b_,2.4,2.2,1.8,.5,ret=.3,souffle=1.8,equil=.3,figes=('hL','hR'))))
def auSol(ips=30):
    HD=dict(hdL=(1,.08,0),hdR=(1,-.08,0),pnL=(0,0,-1),pnR=(0,0,-1),eL=(-.8,.6,.3),eR=(-.8,-.6,.3),kL=(.2,.05,-1),kR=(.2,-.05,-1),fyL=0,fyR=0,rel=0,curl=.05)
    gd=dict(rel=0,curl=.9,eL=(.0,.25,-1),eR=(.0,-.25,-1),hdL=(.25,-.1,1),hdR=(.25,.1,1),pnL=(-.4,-1,0),pnR=(-.4,1,0),fyL=8,fyR=-8,kL=(1,.2,0),kR=(1,-.2,0))
    g=P(hip=(-.10,0,.87),pitch=10,bend=6,head=-8,fL=(-.02,.16,a),fR=(-.16,-.16,a),hL=(.33,.11,1.36),hR=(.27,-.11,1.33),**gd)
    ac=P(hip=(-.24,0,.44),pitch=66,bend=16,head=-22,fL=(-.10,.17,.12),fR=(-.10,-.17,.12),fpL=30,fpR=30,tL=30,tR=30,hL=(.30,.20,.034),hR=(.30,-.20,.034),**{**HD,'kL':(1,.5,0),'kR':(1,-.5,0)})
    ar=P(hip=(-.20,0,.60),pitch=82,bend=4,head=-22,fL=(-.80,.13,.36),fR=(-.80,-.13,.36),fpL=62,fpR=62,tL=30,tR=30,hL=(.30,.20,.034),hR=(.30,-.20,.034),**HD)
    ch=dict(fL=(-1.09,.13,.165),fR=(-1.09,-.13,.165),fpL=72,fpR=72,tL=62,tR=62)
    pl=P(hip=(-.24,0,.29),pitch=80,bend=-6,head=-18,hL=(.30,.20,.034),hR=(.30,-.20,.034),**ch,**HD);so=P(hip=(-.24,0,.128),pitch=88,bend=-7,head=-14,hL=(.24,.27,.034),hR=(.24,-.27,.034),**ch,**HD)
    so['hL']=so['hR']=None;so['hL']=pl['hL'].copy();so['hR']=pl['hR'].copy()
    po=P(pl,hip=(-.24,0,.40),pitch=73,bend=0);rm=P(ar,hip=(-.20,0,.64),fL=(-.62,.15,.27),fR=(-.62,-.15,.27));re=P(g,hip=(-.16,0,.66),pitch=38,head=-14,hL=(.28,.16,.80),hR=(.28,-.16,.80))
    c=[(0,g),(.25,g),(.62,ac),(.80,ar),(.96,pl),(1.18,so),(1.42,so),(1.74,po),(1.92,rm),(2.08,ac),(2.36,re),(2.68,g),(3.0,g)]
    ps,ms=G_().joue(c,[(.25,1),(2.43,0),(.32,1)],ret=.1,equil=.4,souffle=.6,ips=ips,figes=('hL','hR'))
    from capture import bas
    for i,p in enumerate(ps):
        for s in 'LR':
            for _ in range(2):p['f'+s][2]-=min(0,np.sort(bas(solve(p)[0],s))[:4].mean())
    return ps,ms
# --- échauffement ---
def accel(ips=32):
    ps,ms=M_().montees(ips,.66);n=len(ps)
    for i,p in enumerate(ps):
        w=2*np.pi*i/n;o=solve(p)[1];h=.030*max(0,np.sin(2*w+.4))**.8;p['pitch']+=7;p['head']-=4;p['hip'][2]+=h-.012;p['fL'][2]+=h;p['fR'][2]+=h;o2=solve(p)[1]
        for s in 'LR':p['h'+s]=p['h'+s]+o2['upperarm01.'+s]-o['upperarm01.'+s];p['curl']=.7
    return ps,ms
def cercles(ips=30,T=2.2):
    n=round(T*ips);out=[]
    for i in range(n):
        w=2*np.pi*i/n;an=-w;p=P(K.ST,pitch=1.2*np.sin(w),head=0,curl=.15);ar=max(0,-np.sin(an))
        for _ in range(3):
            O=solve(p)[1]
            for s in 'LR':
                g=S1[s];L=sum(REST['arm'+s][2:])*.992;e=nrm(A(np.sin(an)*(1-.35*ar),g*(.14+.50*ar),-np.cos(an)));t=A(np.cos(an),0,np.sin(an));p['h'+s]=O['upperarm01.'+s]+e*L;p['e'+s]=t*-1+A(0,g*.5,0);p['hd'+s]=e;p['pn'+s]=A(0,-g,0)-e*(e@A(0,-g,0))
        out.append(p)
    return out,[1000/ips]*n
NOUV={k:globals()[k] for k in ACC}
for k,v in ACC.items():K.SEQ[k]=([(P(ST),0)],v)
K.SEQ['jambeCote']=(K.SEQ['jambeCote'][0],['poteau'])
SOL=set(NOUV)-{'sautSac'}
# --- élastiques ---
def bandes(key,p,O,R):
    from elastique import poing
    pr=K.SEQ[key][1];o=[]
    def bout(s,dep=None):g,c=poing(O,R,s);b=g-c*.05;return [g+c*.048,g-c*.045,g-c*.085]
    if 'ancre1' in pr:
        g,c=poing(O,R,'R')
        if 'serviette' in pr:o.append(([AN1,g+nrm(AN1-g)*.20],[60],.030,False,None))
        else:o.append(([AN1]+bout('R'),[74,4,3],.024,False,None))
    if 'ancreDos' in pr:o.append(([AN2,np.r_[O['upperarm01.R']*.55+O['lowerarm01.R']*.45+R['spine02']@A(-.01,.055,0),1.]]+bout('R')[::-1],[54,30,4,3],.024,False,None))
    if 'ancreBas' in pr:o.append(([AN3,cheville(O,R)[0]-cheville(O,R)[1]*.045],[70],.024,False,None))
    if 'dosElas' in pr:
        m={s:O['wrist.'+s]+R['wrist.'+s]@REST['hand'+s]@A(.06,.0,0) for s in 'LR'}
        for s in 'LR':m[s]=A(m[s][0],m[s][1],.006)
        d=(O['shoulder01.L']+O['shoulder01.R'])/2;Rb=R['spine02'];e=lambda y:Rb@A(-.14,y,-.09)+d
        L=lambda v:np.r_[v,1.] # 4e valeur : point de départ seulement, pas tenu
        x={s:m[s]+A(0,S1[s]*.055,0) for s in 'LR'}
        o.append(([m['L'],x['L'],L(x['L']+A(0,.03,.12)),L(e(.24)),L(e(-.24)),L(x['R']+A(0,-.03,.12)),x['R'],m['R']],[4,8,26,28,26,8,4],.040,False,((m['L']+m['R'])/2,nrm(np.cross(A(0,1,0),e(0)-(m['L']+m['R'])/2)))))
    return o
def cheville(O,R,s='R'):
    f=O['foot.'+s];k=O['lowerleg01.'+s];d=nrm(k-f);return f+d*.075,d
def manchon(O,R,s='R',jeu=.004):
    """sangle serrée sur la cheville : contour pris sur la peau, arrondi"""
    from scene import CORPS,deforme
    M=np.array([R[q] for q in names]);Tq=np.array([O[q] for q in names]);ch=CORPS['_ch'] if '_ch' in CORPS else CORPS.setdefault('_ch',np.where((CORPS['W'][:,[i for i,n in enumerate(names) if n.startswith(('lowerleg','foot')) and n.endswith(s)]].sum(1)>.5))[0])
    V=deforme(CORPS['P'][ch],CORPS['W'][ch],(M,Tq-np.einsum('bij,bj->bi',M,H)));f,d=cheville(O,R,s);x=nrm(np.cross(d,A(0,1,0)));y=np.cross(d,x);h=(V-f)@d;v=V[abs(h)<.02]-f;P2=np.stack([v@x,v@y],1);P2=P2[np.linalg.norm(P2,axis=1)<.09]
    w=np.linspace(0,2*np.pi,49)[:-1];D=np.stack([np.cos(w),np.sin(w)],1);c=(P2.max(0)+P2.min(0))/2;sup=((P2-c)@D.T).max(0) # largeur dans chaque direction, puis contour convexe
    F=np.fft.rfft(sup);F[4:]=0;sup=np.fft.irfft(F,48)+jeu;ds=np.gradient(np.r_[sup[-2:],sup,sup[:2]],w[1])[2:-2];Q=sup[:,None]*D+ds[:,None]*np.stack([-D[:,1],D[:,0]],1)+c
    return f+Q[:,[0]]*x+Q[:,[1]]*y,D[:,[0]]*x+D[:,[1]]*y
# --- accessoires ---
def prepare(S,key):
    import scene
    if key in COUL:S.m['ela'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=scene.lin(COUL[key])
    S.m['toile']=scene.m_tissu('toile','#39424f','#2b323d',.8,.0);S.m['toile2']=scene.m_tissu('toile2','#55606f','#475160',.8,.0);S.m['sangle']=scene.m_uni('sangle','#20252e',.7);S.m['eponge']=scene.m_tissu('eponge','#e8e3d8','#d6cfc0',.95,.0)
def fixe(S,pr):
    if 'ancre1' in pr:S.box((1.15,-.04,1.6),(.10,.10,3.2),'bois',.006);return [(1.17,-.05,0),(1.17,0,1.5)]
    if 'ancreDos' in pr:S.box((-1.08,-.20,1.6),(.10,.10,3.2),'bois',.006);return [(-1.1,-.3,0),(-1.1,-.3,1.4)]
    if 'ancreBas' in pr:S.box((-1.08,-.16,1.6),(.10,.10,3.2),'bois',.006);return [(-1.1,-.16,0),(-1.1,-.16,1.0)]
    return []
def points(pr,sol):
    """place que prennent les accessoires qui bougent avec le corps, pour le cadrage et la zone calculée"""
    L=[];Q=[]
    if 'sacDos' in pr:Q=[A(-.36,y,z) for y in (-.16,.16) for z in (.12,-.40)]
    if 'sacVentre' in pr:Q=[A(.33,y,z) for y in (-.16,.16) for z in (.06,-.40)]
    for T,O,R in sol:
        if Q:L.append(np.array([(O['shoulder01.L']+O['shoulder01.R'])/2+R['spine02']@q for q in Q]))
        if 'sacMains' in pr:c=(O['wrist.L']+O['wrist.R'])/2;L.append(np.array([c+A(x,y,-.44) for x in (-.05,.15) for y in (-.17,.17)]))
        if 'sacBassin' in pr:L.append(np.array([O['root']+R['root']@A(.33,y,z) for y in (-.16,.16) for z in (-.12,.27)]))
    return L
def _gelule(c,d,n=2.6,nu=40,nv=24,bas=0.):
    """volume arrondi (superellipsoïde) ; bas : le fond est plus plein que le haut"""
    u=np.linspace(0,2*np.pi,nu,endpoint=False);v=np.linspace(-np.pi/2,np.pi/2,nv);f=lambda w,e:np.sign(w)*abs(w)**e;X=[]
    for q in v:
        for r in u:x=f(np.cos(q),2/n)*f(np.cos(r),2/n);y=f(np.cos(q),2/n)*f(np.sin(r),2/n);z=f(np.sin(q),2/3.2);g=1+bas*(-z);X.append(c+np.array([x*g,y*(1+.4*bas*(-z)),z])*np.array(d)/2)
    F=[(i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j) for i in range(nv-1) for j in range(nu)];return np.array(X),F
def sac(S,o,M,ep=.17,h=.42,poignee=True,poche=True):
    """sac à dos : o = centre, M = axes (x : du dos du sac vers la poche... inverse, y : largeur, z : haut)"""
    t=S.tmp;pose=lambda X:X@M.T+o
    X,F=_gelule(A(0,0,0),(ep,.30,h),bas=.10);t.append(S.mesh('sac',pose(X),F,'toile',True))
    if poche:X,F=_gelule(A(-ep*.44,0,-h*.17),(ep*.55,.235,h*.46),3.);t.append(S.mesh('poche',pose(X),F,'toile2',True))
    X,F=_gelule(A(-ep*.02,0,h*.40),(ep*.98,.285,h*.20),2.4);t.append(S.mesh('rabat',pose(X),F,'toile2',True))
    if poignee:
        w=np.linspace(0,np.pi,13);t.append(S.tube([pose(A(ep*.12,.055*np.cos(q),h*.485+.045*np.sin(q))) for q in w],.007,'sangle'))
_ST={}
def sangles():
    """deux bretelles posées sur le buste au repos, puis entraînées par le corps comme le tissu"""
    if _ST:return _ST
    from scene import PIECES,CORPS
    from mathutils.bvhtree import BVHTree
    p=PIECES['haut'];Pp=p['P'];q=[tuple(map(int,f)) for f in p['F']];q=[tuple(dict.fromkeys(f)) for f in q];bv=BVHTree.FromPolygons([tuple(map(float,x)) for x in Pp],q)
    ep=(B['shoulder01.L']['h']+B['shoulder01.R']['h'])/2;ex=Pp[:,0]
    from scipy.interpolate import splprep,splev
    from scipy.spatial import cKDTree
    tr=cKDTree(Pp)
    for s in 'LR':
        g=S1[s];c=ep+A(0,0,0)
        w=[A(-.16,.075,.00),A(-.05,.082,.075),A(.04,.088,.055),A(.13,.095,-.04),A(.15,.105,-.12),A(.12,.135,-.19),A(.04,.17,-.245),A(-.06,.165,-.275),A(-.15,.11,-.30)]
        w=np.array([c+A(x,y_*g,z) for x,y_,z in w]);tk,_=splprep(w.T,s=0);X=np.array(splev(np.linspace(0,1,70),tk)).T;N=[]
        for _ in range(6):
            N=[]
            for i,x in enumerate(X):
                l,n,j,d=bv.find_nearest(x.tolist());l=np.array(l);n=np.array(n)
                if 6<i<62:X[i]=l+n*.006
                elif (x-l)@n<.006:X[i]=l+n*.006
                N.append(n)
            X[1:-1]=(X[:-2]+2*X[1:-1]+X[2:])/4
        N=np.array(N)
        for _ in range(4):N[1:-1]=N[:-2]+2*N[1:-1]+N[2:];N/=np.linalg.norm(N,axis=1,keepdims=True)
        d,j=tr.query(X,k=6);k=1/(d+.004);W_=(p['W'][j]*k[...,None]).sum(1);bon=np.array([n.startswith(('spine','clavicle','shoulder','neck')) for n in names]);W_=W_*bon;W_/=W_.sum(1,keepdims=True);W_=np.apply_along_axis(lambda v:np.convolve(np.pad(v,4,'edge'),np.ones(9)/9,'valid'),0,W_)
        T=np.gradient(X,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);L=np.cross(T,N);_ST[s]=(X,L,N,W_)
    return _ST
def props(S,O,R,pr,i,n,p):
    from scene import deforme
    t=S.tmp
    if 'sacDos' in pr or 'sacVentre' in pr:
        k='spine02';Rb=R[k];ep=(O['shoulder01.L']+O['shoulder01.R'])/2
        if 'sacDos' in pr:
            sac(S,ep+Rb@A(-.215,0,-.155),Rb)
            M=np.array([R[q] for q in names]);Tq=np.array([O[q] for q in names]);T=(M,Tq-np.einsum('bij,bj->bi',M,H))
            for X,L,N,W_ in sangles().values():
                l=.036;e=.0035;v=[deforme(X+L*(u*l/2)+N*(h*e),W_,T) for u,h in ((-1,-1),(-1,1),(1,1),(1,-1))];m=len(X);V_=np.stack(v,1).reshape(-1,3);F=[(4*a_+b,4*a_+(b+1)%4,4*a_+4+(b+1)%4,4*a_+4+b) for a_ in range(m-1) for b in range(4)]
                t.append(S.mesh('sangle',V_,F,'sangle',True))
        else:sac(S,ep+Rb@A(.19,0,-.19),Rb@rot(Z,np.pi),.13,.36,poche=False)
    if 'sacMains' in pr:
        g=[O['wrist.'+s]+R['wrist.'+s]@REST['hand'+s]@A(.085,.02,0) for s in 'LR'];c=(g[0]+g[1])/2;y=nrm(g[0]-g[1]);x=nrm(np.cross(y,Z));M=np.stack([x,y,np.cross(x,y)],1)@rot(Z,np.pi);sac(S,c-A(0,0,.195),M,.15,.33,False)
        for s_ in (1,-1):t.append(S.tube([c+y*(.0+s_*.02)+A(0,0,.0),c+y*s_*.10+A(0,0,.004),c+y*s_*.125-A(0,0,.045)],.009,'sangle',True))
    if 'sacBassin' in pr:
        Rb=R['root'];sac(S,O['root']+Rb@A(.225,0,.01),Rb@rot(Z,np.pi)@rot(A(1,0,0),np.pi/2),.15,.38)
    if 'serviette' in pr:
        from elastique import poing,ruban
        g,c=poing(O,R,'R');d=nrm(AN1-g);e=g+d*.20
        for q in (1,-1):
            P_=np.array([g-d*.028+c*0,g-c*.0+d*.0+c*q*.016,g+d*.09+c*q*.020,g+d*.18+c*q*.012,e+d*.012]);u=np.linspace(0,1,24);P_=np.stack([np.interp(u,np.linspace(0,1,5),P_[:,z]) for z in range(3)],1)
            for _ in range(5):P_[1:-1]=(P_[:-2]+2*P_[1:-1]+P_[2:])/4
            N=np.repeat(nrm(np.cross(np.cross(d,c),d))[None],24,0);t.append(ruban(S,P_,N,.055,False,.007,'eponge'))
        w=np.cross(d,c);t.append(S.tube([g+c*x for x in (-.075,-.045,0,.045,.07)],.014,'eponge',True))
    if 'ancreBas' in pr:
        from elastique import ruban
        C_,N=manchon(O,R);t.append(ruban(S,C_,N,.045,True,.006,'sangle'))
