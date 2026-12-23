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
  fL=A(0,.12,.1),fR=A(0,-.12,.1),kL=A(1,.12,0),kR=A(1,-.12,0),fpL=0.,fpR=0.,tL=0.,tR=0.,rel=0.,fyL=0.,fyR=0.)
def P(b=None,**k):
    d={x:(v.copy() if isinstance(v,np.ndarray) else v) for x,v in (b or BASE).items()}
    for a,v in k.items():d[a]=np.array(v,float) if isinstance(v,(tuple,list)) else (v if isinstance(v,np.ndarray) else float(v))
    return d
def lerp(p,q,u):return {k:p[k]*(1-u)+q[k]*u for k in p}
def solve(p):
    """yaw, pitch (penché en avant), bend (flexion du dos), en degrés ; mains et pieds en position monde.
    rel=1 : mains données dans le repère du buste, depuis l'épaule."""
    r=np.pi/180;R={};O={}
    Rw=rot(Z,p['yaw']*r);Rp=Rw@rot(Y,p['pitch']*r)@rot(A(1,0,0),p['roll']*r)
    def setb(k,rr):
        par=B[k]['p'];R[k]=rr
        if k not in O:O[k]=O[par]+R[par]@(B[k]['h']-B[par]['h'])
    O['root']=p['hip']-Rp@(HIP0-B['root']['h']);setb('root',Rp)
    cur=Rp
    for k in ['spine05','spine04','spine03','spine02','spine01']:
        cur=cur@rot(Z,p['twist']*r/5)@rot(Y,p['bend']*r/5);setb(k,cur)
    RT=cur
    for k in ['neck01','neck02','neck03']:cur=cur@rot(Y,p['head']*r/4);setb(k,cur)
    setb('head',cur@rot(Y,p['head']*r/4))
    ax=Rw
    for s in 'LR':
        sg=S1[s];h=p['h'+s]
        # clavicule : suit un peu le bras
        setb('clavicle.'+s,RT);s0=O['clavicle.'+s]+RT@(B['upperarm01.'+s]['h']-B['clavicle.'+s]['h'])
        tgt=h if p['rel']<.5 else s0+RT@h
        loc=RT.T@nrm(tgt-s0)
        up=np.clip((loc[2]+.25)/1.25,0,1)*24*r;fw=np.clip(loc[0],-.6,1)*13*r
        Rc=RT@rot(A(1,0,0),up*sg)@rot(Z,-fw*sg*-1*-1)
        R.pop('clavicle.'+s);setb('clavicle.'+s,Rc);setb('shoulder01.'+s,Rc)
        a=O['shoulder01.'+s]+Rc@(B['upperarm01.'+s]['h']-B['shoulder01.'+s]['h'])
        f1,f2,l1,l2=REST['arm'+s];pole=(Rw if p['rel']<.5 else RT)@p['e'+s]
        e,c,hg=ik(a,tgt,l1,l2,pole)
        Ru=frame(e-a,hg)@f1.T;Rf=frame(c-e,hg)@f2.T
        for k in ('upperarm01.','upperarm02.'):setb(k+s,Ru)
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
        setb('foot.'+s,Rft)
        for t in range(1,6):
            setb(f'toe{t}-1.{s}',Rft@rot(Y,-p['t'+s]*r))
    hx={}
    for k in names:
        if k in R:continue
        par=B[k]['p'];rr=R[par]
        if k.startswith('finger') :
            s=k[-1];n=int(k[6]);seg=int(k[8]);Rh=R['wrist.'+s];fr=REST['hand'+s]
            axis=np.cross(fr[:,0],fr[:,1])
            c=p['curl']*1.12*(1.45 if seg>1 else 1.25)
            if n==1:rr=R[par]@rot(axis,c*.75)@(rot(fr[:,0],TH*S1[s]*p['curl']) if seg==1 else np.eye(3))
            else:rr=R[par]@rot(axis,c)
        setb(k,rr)
    M=np.array([R[k] for k in names]);T=np.array([O[k] for k in names])
    off=T-np.einsum('bij,bj->bi',M,H)
    X=np.zeros_like(V)
    for i in range(len(names)):
        w=WM[:,i];m=w>0
        if m.any():X[m]+=w[m,None]*(V[m]@M[i].T+off[i])
    return X,O,R
