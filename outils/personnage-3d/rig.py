import numpy as np
from body import load
V,F,G,B,W=load()
nrm=lambda v:v/(np.linalg.norm(v)+1e-9)
A=lambda *x:np.array(x,float)
def rot(ax,a):
    x,y,z=nrm(ax);c,s=np.cos(a),np.sin(a);C=1-c
    return np.array([[x*x*C+c,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,y*y*C+c,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,z*z*C+c]])
Y=A(0,1,0);Z=A(0,0,1)
def frame(d,h):
    d=nrm(d);h=nrm(h-d*(h@d));return np.stack([d,h,np.cross(d,h)],1)
order=[];
def _o(k):
    if k in order:return
    if B[k]['p']:_o(B[k]['p'])
    order.append(k)
for k in B:_o(k)
names=order;idx={k:i for i,k in enumerate(names)}
WM=np.zeros((len(V),len(names)))
for k,l in W.items():
    for i,w in l:WM[i,idx[k]]=w
WM/=np.maximum(WM.sum(1,keepdims=True),1e-9)
H=np.array([B[k]['h'] for k in names])
HIP0=(B['upperleg01.L']['h']+B['upperleg01.R']['h'])/2
SOL=.0  # hauteur du sol
S1={'L':1,'R':-1};TH=.95
def limbrest(a,b,c):
    ax=nrm(c-a);p=b-a;p=nrm(p-ax*(p@ax));h=np.cross(ax,p)
    return frame(b-a,h),frame(c-b,h),np.linalg.norm(b-a),np.linalg.norm(c-b)
REST={}
for s in 'LR':
    REST['leg'+s]=limbrest(B['upperleg01.'+s]['h'],B['lowerleg01.'+s]['h'],B['foot.'+s]['h'])
    REST['arm'+s]=limbrest(B['upperarm01.'+s]['h'],B['lowerarm01.'+s]['h'],B['wrist.'+s]['h'])
    w=B['wrist.'+s]['h'];m=B['finger3-1.'+s]['h'];t=B['finger2-1.'+s]['h']-B['finger5-1.'+s]['h'];d=nrm(m-w)
    n=np.cross(d,t);n=n if n[2]<0 else -n
    REST['hand'+s]=frame(d,n)
def ik(a,c,l1,l2,pole):
    d=c-a;L=np.linalg.norm(d);m=min(L,(l1+l2)*.999);ax=d/L
    p=nrm(pole-ax*(pole@ax));x=(l1*l1-l2*l2+m*m)/(2*m);h=np.sqrt(max(l1*l1-x*x,1e-8))
    e=a+ax*x+p*h;return e,a+ax*m,np.cross(ax,p)
BASE=dict(hip=A(0,0,.96),yaw=0.,pitch=0.,roll=0.,bend=0.,head=0.,twist=0.,
  hL=A(.02,.30,.93),hR=A(.02,-.30,.93),eL=A(-1,.35,0),eR=A(-1,-.35,0),
  foll=0.,hdL=A(0,0,0),hdR=A(0,0,0),pnL=A(0,0,0),pnR=A(0,0,0),curl=.35,
  fL=A(0,.12,.1),fR=A(0,-.12,.1),kL=A(1,.12,0),kR=A(1,-.12,0),fpL=0.,fpR=0.,tL=0.,tR=0.,plR=0.,hyaw=0.,rel=0.,fyL=0.,fyR=0.)
def P(b=None,**k):
    d={x:(v.copy() if isinstance(v,np.ndarray) else v) for x,v in (b or BASE).items()}
    for a,v in k.items():d[a]=np.array(v,float) if isinstance(v,(tuple,list)) else (v if isinstance(v,np.ndarray) else float(v))
    return d
def lerp(p,q,u):return {k:p[k]*(1-u)+q[k]*u for k in p}
DBG={};SOLIDE=[]
def moy(M,N,u):
    U,_,Vt=np.linalg.svd(M*(1-u)+N*u);return U@np.diag([1,1,np.sign(np.linalg.det(U@Vt))])@Vt
def solve(p):
    """yaw, pitch (penché en avant), bend (flexion du dos), en degrés ; mains et pieds en position monde.
    rel=1 : mains données dans le repère du buste, depuis l'épaule."""
    r=np.pi/180;R={};O={}
    Rw=rot(Z,p['yaw']*r);Rp=Rw@rot(Y,p['pitch']*r)@rot(A(1,0,0),p['roll']*r)
    def setb(k,rr):
        par=B[k]['p'];R[k]=rr
        if k not in O:O[k]=O[par]+R[par]@(B[k]['h']-B[par]['h'])
    C_=p.get('capture')  # geste capté : orientations et directions en repère monde
    if C_:Rw=np.eye(3);Rp=C_['bassin']
    O['root']=p['hip']-Rp@(HIP0-B['root']['h']);setb('root',Rp)
    cur=Rp
    for n_,k in enumerate(['spine05','spine04','spine03','spine02','spine01']):
        cur=moy(Rp,C_['buste'],(n_+1)/5) if C_ else cur@rot(Z,p['twist']*r/5)@rot(Y,p['bend']*r/5);setb(k,cur)
    RT=cur
    for n_,k in enumerate(['neck01','neck02','neck03']):cur=moy(RT,C_['tete'],(n_+1)/4) if C_ else cur@rot(Z,p.get('hyaw',0)*r/4)@rot(Y,p['head']*r/4);setb(k,cur)
    setb('head',C_['tete'] if C_ else cur@rot(Z,p.get('hyaw',0)*r/4)@rot(Y,p['head']*r/4))
    ax=Rw
    for s in 'LR':
        sg=S1[s];h=p['h'+s]
        # clavicule : suit un peu le bras
        setb('clavicle.'+s,RT);s0=O['clavicle.'+s]+RT@(B['upperarm01.'+s]['h']-B['clavicle.'+s]['h'])
        tgt=h if p['rel']<.5 else s0+RT@h
        _,_,l1_,l2_=REST['arm'+s]
        if C_:d1,d2=C_['bras'+s];tgt=s0+l1_*d1+l2_*d2;p['e'+s]=d1
        e_,_,_=ik(s0,tgt,l1_,l2_,(Rw if p['rel']<.5 else RT)@p['e'+s]);loc=RT.T@nrm(e_-s0)
        up=np.clip((loc[2]+.45)/1.45,-.2,1)*28*r;fw=np.clip(loc[0],-.6,1)*21*r
        Rc=RT@rot(A(1,0,0),up*sg)@rot(Z,-fw*sg*-1*-1)
        R.pop('clavicle.'+s);setb('clavicle.'+s,Rc);setb('shoulder01.'+s,Rc)
        a=O['shoulder01.'+s]+Rc@(B['upperarm01.'+s]['h']-B['shoulder01.'+s]['h'])
        f1,f2,l1,l2=REST['arm'+s];pole=(Rw if p['rel']<.5 else RT)@p['e'+s]
        if C_:tgt=a+l1*d1+l2*d2
        e,c,hg=ik(a,tgt,l1,l2,pole)
        Ru=frame(e-a,hg)@f1.T;Rf=frame(c-e,hg)@f2.T
        # torsion du bras répartie le long du bras, l'épaule garde sa forme
        ad=nrm(e-a);D_=Ru@Rc.T;v_=A(D_[2,1]-D_[1,2],D_[0,2]-D_[2,0],D_[1,0]-D_[0,1])
        r0=Rc@nrm(B['lowerarm01.'+s]['h']-B['upperarm01.'+s]['h']);cx=np.cross(r0,ad);sw=rot(cx,np.arctan2(np.linalg.norm(cx),r0@ad))@Rc if np.linalg.norm(cx)>1e-6 else Rc
        Q_=Ru@sw.T;tb=np.arctan2(ad@A(Q_[2,1]-Q_[1,2],Q_[0,2]-Q_[2,0],Q_[1,0]-Q_[0,1])/2,(np.trace(Q_)-1)/2)
        setb('upperarm01.'+s,rot(ad,tb*.35)@sw);setb('upperarm02.'+s,rot(ad,tb*.85)@sw)
        DBG[s]=tb/r
        fd=nrm(c-e);Rh=Rf
        if np.linalg.norm(p['hd'+s])>.01 or np.linalg.norm(p['pn'+s])>.01:
            M=Rw if p['rel']<.5 else RT
            hd=M@p['hd'+s] if np.linalg.norm(p['hd'+s])>.01 else fd
            pn=M@p['pn'+s] if np.linalg.norm(p['pn'+s])>.01 else (Rf@REST['hand'+s])[:,1]
            Rh=frame(hd,pn)@REST['hand'+s].T
        Q=Rh@Rf.T;tw=2*np.arctan2(fd@A(Q[2,1]-Q[1,2],Q[0,2]-Q[2,0],Q[1,0]-Q[0,1])/2,1+np.trace(Q)-1+1e-6) if 1 else 0
        tw=np.clip(np.arctan2(fd@A(Q[2,1]-Q[1,2],Q[0,2]-Q[2,0],Q[1,0]-Q[0,1])/2,(np.trace(Q)-1)/2),-2.4,2.4)
        setb('lowerarm01.'+s,rot(fd,tw*.2)@Rf);setb('lowerarm02.'+s,rot(fd,tw*.65)@Rf)
        O['wrist.'+s]=c;setb('wrist.'+s,Rh)
        # jambe
        a=O['root']+Rp@(B['upperleg01.'+s]['h']-B['root']['h']);f1,f2,l1,l2=REST['leg'+s]
        e,c,hg=ik(a,p['f'+s],l1,l2,Rw@p['k'+s])
        Rt=frame(e-a,hg)@f1.T;Rs=frame(c-e,hg)@f2.T
        setb('pelvis.'+s,Rp)
        for k in ('upperleg01.','upperleg02.'):setb(k+s,Rt)
        for k in ('lowerleg01.','lowerleg02.'):setb(k+s,Rs)
        Rft=Rw@rot(Z,(p['fy'+s])*r)@rot(Y,p['fp'+s]*r);wf=abs(p['foll']) if (p['foll']>0 or s=='R') else 0
        if wf>.001:U_,_s,V_=np.linalg.svd(Rft*(1-wf)+Rs*wf);Rft=U_@V_
        if s=='R' and p.get('plR'):Rft=Rft@rot(Y,p['plR']*r) # pointe de pied tendue
        if C_:Rft=C_['pied'+s]
        setb('foot.'+s,Rft)
        for t in range(1,6):
            setb(f'toe{t}-1.{s}',Rft@rot(Y,-p['t'+s]*r))
    hx={}
    for k in names:
        if k in R:continue
        par=B[k]['p'];rr=R[par]
        if k.startswith('finger') :
            s=k[-1];n=int(k[6]);seg=int(k[8]);Rh=R['wrist.'+s];fr=REST['hand'+s]
            c=p['curl'];d0=nrm(B[k]['t']-B[k]['h']);q=fr.T@d0;lt=S1[s]*(1 if (fr.T@(B['finger1-1.'+s]['t']-B['wrist.'+s]['h']))[2]*S1[s]>0 else -1)
            if n==1:tg=[A(.62,.72,.30*lt),A(.62,.42,-.66*lt),A(.10,.10,-.99*lt)][seg-1];tg=nrm(q*(1-c)+nrm(tg)*c) if not p.get('plat') else nrm(A(q[0],.10+q[1]*.1,q[2]))
            else:
                th0=np.arctan2(q[1],q[0]);th=th0*(1-c)+np.radians([80,178,238][seg-1]+(n-2)*3)*c;th=np.radians([6,8,5][seg-1]) if p.get('plat') else th;la=q[2]*(.62-.5*c);tg=A(np.cos(th)*np.sqrt(1-la*la),np.sin(th)*np.sqrt(1-la*la),la)
            # rotation autour de l'axe de flexion propre au doigt
            q0=nrm(A(q[0],q[1],0));t0_=nrm(A(tg[0],tg[1],0)) if n>1 else tg
            if n>1:
                fl=th-th0;Rl=rot(np.cross(A(np.cos(th),np.sin(th),0),Z),0) if 0 else np.eye(3)
                b1=A(np.cos(th0),np.sin(th0),0);b2=A(-np.sin(th0),np.cos(th0),0);Rf_=rot(Z,fl);v=Rf_@q;cx=np.cross(v,tg);Rl=rot(cx,np.arctan2(np.linalg.norm(cx),v@tg)) if np.linalg.norm(cx)>1e-6 else np.eye(3);Q_=Rl@Rf_
            else:
                cx=np.cross(q,tg);Q_=rot(cx,np.arctan2(np.linalg.norm(cx),q@tg)) if np.linalg.norm(cx)>1e-6 else np.eye(3)
            rr=Rh@fr@Q_@fr.T
        setb(k,rr)
    M=np.array([R[k] for k in names]);T=np.array([O[k] for k in names])
    off=T-np.einsum('bij,bj->bi',M,H)
    return (M,off),O,R
def quats(M):
    q=np.empty((len(M),4));t=np.trace(M,axis1=1,axis2=2)
    for i,m in enumerate(M):
        k=np.argmax([t[i],m[0,0],m[1,1],m[2,2]])
        if k==0:v=[1+t[i],m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1]]
        elif k==1:v=[m[2,1]-m[1,2],1+m[0,0]-m[1,1]-m[2,2],m[0,1]+m[1,0],m[0,2]+m[2,0]]
        elif k==2:v=[m[0,2]-m[2,0],m[0,1]+m[1,0],1+m[1,1]-m[0,0]-m[2,2],m[1,2]+m[2,1]]
        else:v=[m[1,0]-m[0,1],m[0,2]+m[2,0],m[1,2]+m[2,1],1+m[2,2]-m[0,0]-m[1,1]]
        q[i]=np.array(v)/np.linalg.norm(v)
    return q
def qmul(a,b):
    w,x,y,z=a.T;W_,X_,Y_,Z_=b.T
    return np.stack([w*W_-x*X_-y*Y_-z*Z_,w*X_+x*W_+y*Z_-z*Y_,w*Y_-x*Z_+y*W_+z*X_,w*Z_+x*Y_-y*X_+z*W_],1)
PAR=np.array([idx.get(B[k]['p'],-1) for k in names])
def deforme(P_,W_,T,mix=.4):
    """Déformation de la peau : mélange de quaternions duaux (volume gardé) et linéaire."""
    M,off=T;q=quats(M)
    for i,p in enumerate(PAR):
        if p>=0 and q[i]@q[p]<0:q[i]=-q[i]
    d=.5*qmul(np.concatenate([np.zeros((len(off),1)),off],1),q)
    bq=W_@q;bd=W_@d;n=np.linalg.norm(bq,axis=1,keepdims=True);bq/=n;bd/=n
    w=bq[:,:1];v=bq[:,1:];dw=bd[:,:1];dv=bd[:,1:]
    X=P_+2*np.cross(v,np.cross(v,P_)+w*P_)+2*(w*dv-dw*v+np.cross(v,dv))
    L=np.einsum('nij,nj->ni',np.tensordot(W_,M,1),P_)+W_@off
    X=X*mix+L*(1-mix)
    if SOLIDE:X[:,2]=np.where(X[:,2]<.004,.004-.004*np.tanh((.004-X[:,2])/.02),X[:,2])  # la peau s'écrase au sol au lieu de le traverser
    return X
