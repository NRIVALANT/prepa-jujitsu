"""Gestes captés sur de vraies personnes (base CMU, mocap.cs.cmu.edu) transposés sur notre personnage.
Chaque geste : fichier, début, fin (images à 120/s), boucle, orientation, réglages."""
import numpy as np
from bvh import lire
from rig import *
from scipy.ndimage import gaussian_filter1d as gf
CAP={
 'shadow':dict(f='14_01',a=924,b=1112,fond=34,ips=30,poing=.95,regard=(.75,-6),coup=9),
 'montees':dict(f='13_29',a=3126,b=3448,fond=26,ips=28,poing=.75,vit=1.35,vol=1,regard=(.7,-3),leve=0,axe='bassin'),
 'saut':dict(f='49_02',a=148,b=340,fond=20,ips=30,poing=.45,vol=1,sym=.42,regard=(.6,-3),leve=0,axe='bassin'),
 'squatLent':dict(f='13_29',a=3796,b=4150,fond=20,ips=24,poing=.12,horl=(3905,4032,1.9,.45,1.45),sym=.42,regard=(.6,-4)),
}
JAM=sum(REST['legL'][2:])
semelle={s:np.where((WM[:,[idx[k] for k in names if k.startswith(('foot','toe')) and k.endswith(s)]].sum(1)>.5)&(V[:,2]<V[:,2].min()+.05))[0] for s in 'LR'}
PV={s:semelle[s][::3] for s in 'LR'}
def bas(T,s):return deforme(V[PV[s]],WM[PV[s]],T)[:,2]
def orth(M):
    U,_,Vt=np.linalg.svd(M);return U@Vt
def poses(k):
    return pose_capt(CAP[k],k)
def pose_capt(c,k=''):
    a,b,m=c['a'],c['b'],c['fond'];pad=max(m,12);Pp,Rr=lire(c['f'],a-pad,b+pad);n=b-a
    sg=c.get('lisse',2.)
    Pp={j:gf(v,sg,axis=0) for j,v in Pp.items()};Rr={j:orth(gf(v,sg,axis=0)) for j,v in Rr.items()}
    esc=JAM/(np.linalg.norm(Pp['LeftUpLeg'][0]-Pp['LeftLeg'][0])+np.linalg.norm(Pp['LeftLeg'][0]-Pp['LeftFoot'][0]))
    if 'horl' in c: # descente, pause en bas, remontée : la capture est étirée, jamais inventée
        f1,f2,td,tp,tm=c['horl'];n=int((td+tp+tm)*120);t_=np.arange(n)/120;i=np.arange(len(Pp['Hips']))
        e1=lambda u:1-(1-np.clip(u,0,1))**1.6;e2=lambda u:np.clip(u,0,1)**1.35
        ia=pad+(f1-a)*e1(t_/td);ib=pad+f2-a+(b-f2)*e2((t_-td-tp)/tm);w=np.clip((t_-td+.25)/(tp+.45),0,1);w=w*w*(3-2*w)
        def re(v):
            g=lambda x:v[np.floor(x).astype(int)]*(1-x%1).reshape((-1,)+(1,)*(v.ndim-1))+v[np.minimum(np.floor(x).astype(int)+1,len(v)-1)]*(x%1).reshape((-1,)+(1,)*(v.ndim-1))
            k_=w.reshape((-1,)+(1,)*(v.ndim-1));return np.concatenate([v[:pad],g(ia)*(1-k_)+g(ib)*k_,v[pad+b-a:]])
        # les deux passages en bas sont recalés l'un sur l'autre
        for j in Pp:Pp[j]=re(Pp[j])
        for j in Rr:Rr[j]=orth(re(Rr[j]))
    # orientation : ligne des pieds (garde) ou bassin, vers l'avant
    if c.get('axe','pieds' if k=='shadow' else 'bassin')=='pieds':d=(Pp['LeftFoot']-Pp['RightFoot']).mean(0)
    else:d=Rr['Hips'][:,:,0].mean(0)
    y0=np.arctan2(d[1],d[0])-np.radians(c.get('tourne',0));G=rot(Z,-y0)
    hip=(Pp['LeftUpLeg']+Pp['RightUpLeg'])/2;o=hip.mean(0)*[1,1,0]
    X={'hip':(hip-o)@G.T*esc}
    for s,L in(('L','Left'),('R','Right')):
        X['f'+s]=(Pp[L+'Foot']-o)@G.T*esc
        g=Pp[L+'Leg']-(Pp[L+'UpLeg']+Pp[L+'Foot'])/2;X['k'+s]=g@G.T
        for q,(i,j) in enumerate(((L+'Arm',L+'ForeArm'),(L+'ForeArm',L+'Hand'))):
            v=(Pp[j]-Pp[i])@G.T;X[f'd{q}{s}']=v/np.linalg.norm(v,axis=1,keepdims=True)
    M={'bassin':G@Rr['Hips'],'buste':G@Rr['Spine1'],'tete':G@Rr['Head'],'piedL':G@Rr['LeftFoot'],'piedR':G@Rr['RightFoot'],'avL':G@Rr['LeftForeArm'],'avR':G@Rr['RightForeArm']}
    if 'sym' in c: # geste à deux côtés : l'écart gauche-droite de la personne captée est réduit
        w=c['sym'];m_=np.diag([1.,-1,1]);X0=dict(X);M0=dict(M);au=lambda j:j[:-1]+{'L':'R','R':'L'}[j[-1]] if j[-1] in 'LR' else j
        X={j:v*(1-w)+X0[au(j)]@m_*w for j,v in X0.items()};M={j:orth(v*(1-w)+m_@M0[au(j)]@m_*w) for j,v in M0.items()}
    # boucle : la dérive au sol est retirée, puis la fin se fond dans ce qui précède le début
    i0=pad;der=(X['hip'][i0+n]-X['hip'][i0])*[1,1,0];t=(np.arange(len(hip))-i0)/n
    der=der*(not c.get('libre'))
    for j in ('hip','fL','fR'):X[j]=X[j]-t[:,None]*der
    def boucle(v,rotn):
        o=v[i0:i0+n].copy()
        for i in range(m):
            u=(i+1)/(m+1);u=u*u*(3-2*u);q=n-m+i;o[q]=o[q]*(1-u)+v[i0-m+i]*u
        return orth(o) if rotn else o
    X={j:boucle(v,0) for j,v in X.items()};M={j:boucle(v,1) for j,v in M.items()}
    vit=c.get('vit',1.);N_=int(round(n/120/vit*c['ips']));out=[]
    idt=np.arange(N_)*n/N_;h0={s:min(X['f'+s][:,2]) for s in 'LR'}
    for z in idt:
        i=int(z);u=z-i;j=(i+1)%n;g=lambda v:v[i]*(1-u)+v[j]*u;R_=lambda v:moy(v[i],v[j],u)
        p=P(hip=g(X['hip']),curl=c['poing'],tL=0,tR=0);p['hip'][2]+=.075-min(h0.values())
        C_=dict(bassin=R_(M['bassin']),buste=R_(M['buste']),tete=R_(M['tete']))
        if 'regard' in c: # la tête regarde devant, comme face à un adversaire
            w,el=c['regard'];h_=C_['tete'];d=h_[:,0];but=A(np.cos(np.radians(el)),0,np.sin(np.radians(el)));cx=np.cross(d,but)
            C_['tete']=rot(cx,w*np.arctan2(np.linalg.norm(cx),d@but))@h_
        for s in 'LR':
            p['f'+s]=g(X['f'+s]);p['f'+s][2]+=.075-h0[s];p['k'+s]=g(X['k'+s])
            C_['bras'+s]=(nrm(g(X['d0'+s])),nrm(g(X['d1'+s])));F_=R_(M['pied'+s])
            if 'coup' in c: # bras tendu : le poing arrive à hauteur du menton
                d0,d1=C_['bras'+s];e=nrm(d0+d1);w=np.clip((d0@d1-.3)/.5,0,1);w=w*w*(3-2*w);q=rot(np.cross(e,Z),-w*max(0,np.arcsin(e[2])-np.radians(c['coup'])));C_['bras'+s]=(q@d0,q@d1)
            C_['pied'+s]=F_
            p['t'+s]=float(np.clip(-np.degrees(np.arcsin(np.clip(F_[2,0],-1,1))),0,45))
            p['hd'+s]=C_['bras'+s][1];p['pn'+s]=R_(M['av'+s])@A(0,0,-1)
        p['capture']=C_
        out.append(p)
    # appuis : pied lent = semelle au sol ; pied qui se déplace = décollé, il ne glisse jamais
    for s in 'LR':
        q=np.array([p['f'+s][:2] for p in out]);v=np.linalg.norm(np.roll(q,-1,0)-np.roll(q,1,0),axis=1)*c['ips']/2
        w=gf(np.clip((v-.25)/.6,0,1),1.2,mode='wrap');lev=c.get('leve',.028)*w*w*(3-2*w)
        for p,h in zip(out,lev):
            for _ in range(3):
                z_=np.sort(bas(solve(p)[0],s))[:4].mean();but=max(h,(z_ if c.get('vol') else min(z_,.05)) if h>.004 or z_>.03 else 0);p['f'+s][2]+=but-z_
    return out,[1000/c['ips']]*N_

# --- raccords entre captures et poses animées à la main ---
def vers(p):
    """pose animée à la main → même description qu'une pose captée"""
    T,O,R=solve(p);q=P(hip=(O['upperleg01.L']+O['upperleg01.R'])/2,curl=p['curl']);C_=dict(bassin=R['root'],buste=R['spine01'],tete=R['head'])
    for s in 'LR':
        q['f'+s]=O['foot.'+s].copy();q['k'+s]=O['lowerleg01.'+s]-(O['upperleg01.'+s]+O['foot.'+s])/2;q['t'+s]=p['t'+s]
        d0=nrm(O['lowerarm01.'+s]-O['upperarm01.'+s]);d1=nrm(O['wrist.'+s]-O['lowerarm01.'+s]);C_['bras'+s]=(d0,d1);C_['pied'+s]=R['foot.'+s]
        h=R['wrist.'+s]@REST['hand'+s];q['hd'+s]=h[:,0];q['pn'+s]=h[:,1]
    q['capture']=C_;return q
def mix(p,q,u):
    o={}
    for k in p:
        if k=='capture':
            a,b=p[k],q[k];o[k]={j:((nrm(a[j][0]*(1-u)+b[j][0]*u),nrm(a[j][1]*(1-u)+b[j][1]*u)) if j.startswith('bras') else moy(a[j],b[j],u)) for j in a}
        else:o[k]=p[k]*(1-u)+q[k]*u
    return o
def place(p,G,d):
    """tourne (autour de la verticale) et déplace une pose captée"""
    o=dict(p);C_=p['capture'];R_=lambda v:G@v
    for k in ('hip','fL','fR'):o[k]=G@p[k]+d
    for k in ('kL','kR','hdL','hdR','pnL','pnR'):o[k]=G@p[k]
    o['capture']={j:((G@v[0],G@v[1]) if j.startswith('bras') else G@v) for j,v in C_.items()};return o
def cap_(p):f=p['capture']['bassin'][:,0];return np.arctan2(f[1],f[0])
def colle(A_,B_,m,tourner=True):
    """met B à la suite de A : même endroit, même orientation, fondu sur m images"""
    G=rot(Z,cap_(A_[-m//2])-cap_(B_[m//2])) if tourner else np.eye(3);d=(A_[-m//2]['fL']+A_[-m//2]['fR'])/2-G@((B_[m//2]['fL']+B_[m//2]['fR'])/2);d[2]=0
    B2=[place(p,G,d) for p in B_];o=A_[:-m]
    for i in range(m):u=(i+1)/(m+1);u=u*u*(3-2*u);o.append(mix(A_[len(A_)-m+i],B2[i],u))
    return o+B2[m:]
def sol(out,ips,leve=.028):
    for s in 'LR':
        q=np.array([p['f'+s][:2] for p in out]);v=np.linalg.norm(np.roll(q,-1,0)-np.roll(q,1,0),axis=1)*ips/2
        w=gf(np.clip((v-.25)/.6,0,1),1.2,mode='wrap');lev=leve*w*w*(3-2*w)
        for p,h in zip(out,lev):
            for _ in range(3):
                z_=np.sort(bas(solve(p)[0],s))[:4].mean();but=max(h,z_ if h>.004 or z_>.03 else 0);p['f'+s][2]+=but-z_
    return out
