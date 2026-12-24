"""Gestes animés à la main, sans capture : le corps pivote sur les orteils, les mains restent posées, et de petits décalages évitent l'effet robot."""
from rig import *
from capture import bas
from scipy.interpolate import PchipInterpolator as PC
JAM=sum(REST['legL'][2:])*.996
CH=np.where((np.abs(V[:,1])<.14)&(V[:,2]>.25)&(V[:,2]<.52)&(V[:,0]>.05)&(V[:,0]<.3))[0][::4]
HP=.022;ZM=.034
MN=np.where(WM[:,[idx[k] for k in names if k.startswith(('finger','metacarpal','wrist')) and k.endswith('L')]].sum(1)>.6)[0]
def corps(phi,s=0.,bend=0.,head=0.,roll=0.,hx=None,la=.27,fuite=0.,hz=0.,pli=0.):
    """phi : pente du corps (degrés) ; s : flexion de la cheville ; hx : position des mains"""
    r=np.pi/180;TX=0.
    # avant-pied fixe au sol, cheville au-dessus, qui roule vers l'avant
    c=68-s;f=A(TX,0,.0);ch=A(-.138*np.cos(c*r)-.045*np.sin(c*r)+.02,0,.138*np.sin(c*r)+.045*np.cos(c*r)*.6+.012+HP)
    hip=ch+JAM*A(np.cos(phi*r),0,np.sin(phi*r));p=P(hip=hip,pitch=90-phi,bend=bend,head=head,roll=roll)
    for S,y in(('L',.075),('R',-.075)):
        p['f'+S]=ch+A(0,y,0);p['k'+S]=A(0,y*.3,-1);p['fp'+S]=c;p['t'+S]=c*.97
        g=S1[S];p['h'+S]=A(hx or 0,g*la,ZM+hz);p['hd'+S]=A(1,-.06*g,-.07-pli);p['pn'+S]=A(0,0,-1);p['e'+S]=A(-1,g*(.85+fuite),.25)
    p['curl']=.0;p['plat']=1;return p
def etat(phi,**k):
    p=corps(phi,**k);T,O,R=solve(p);return p,T,O,R
def pompe(ips=24):
    _,_,O,_=etat(24);hx=O['upperarm01.L'][0]-.04
    def f(phi):
        T,O=etat(phi,hx=hx,bend=0)[1:3];return deforme(V[CH],WM[CH],T)[:,2].min(),O['upperarm01.L'][2]
    # pentes : bras presque tendus en haut, poitrine à 6 cm du sol en bas
    la,lb=REST['armL'][2:];g=np.linspace(0,30,61);z=np.array([f(x) for x in g]);h=np.interp(.06,z[:,0],g)
    def coude(x):
        O=etat(x,hx=hx,bend=1.8)[2];return np.degrees(np.arccos(np.clip(nrm(O['upperarm01.L']-O['lowerarm01.L'])@nrm(O['wrist.L']-O['lowerarm01.L']),-1,1)))
    haut=np.interp(163,[coude(x) for x in g],g)
    cles=[(0,0),(.22,.0),(.75,.33),(1.35,.80),(1.80,.985),(2.02,1.),(2.20,.93),(2.55,.55),(2.90,.14),(3.12,.015),(3.40,0)]
    t,u=np.array(cles).T;T_=t[-1];c=PC(np.r_[t[:-1]-T_,t,t[1:]+T_],np.r_[u[:-1],u,u[1:]]);n=int(round(T_*ips));out=[]
    for i in range(n):
        x=i/ips;q=c(x);v=(c(x+.02)-c(x-.02))/.04;w=2*np.pi*x/T_;effort=max(0,-v)
        phi=haut+(h-haut)*q
        p=corps(phi,s=5*q,hx=hx,bend=1.8*(1-q)-2.0*q+.8*np.sin(w+.6),head=-9-7*c(x-.10)+1.2*np.sin(2*w+1),roll=.5*np.sin(w-.4)+.5*effort*np.sin(9*x),fuite=.12*q)
        p['hip']=p['hip']+A(0,.004*np.sin(w),-.010*effort*q*(1-q)*4+.002*np.sin(3*w));p['yaw']=.35*np.sin(w+1.1)
        out.append(p)
    print('pente',h,haut,'mains',hx);return out,[1000/ips]*n
MAIN={'pompe':pompe}
