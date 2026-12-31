import bpy,numpy as np,os
from rig import *
import perso
from perso import proxy,sous,bords,lisse,Fuv,uvs,A_
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)];return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
# ---------- pièces ----------
suit=proxy('proxies/clothes/male_casualsuit02');zc=suit['P'][suit['F']].mean(1)[:,2];uc=suit['UV'].mean(1)[:,1]
fp=lambda:np.array([suit['P'][q][:,2].mean() for q in suit['F']])
import collections
par=list(range(len(suit['P'])))
def _f(x):
    while par[x]!=x:par[x]=par[par[x]];x=par[x]
    return x
for q in suit['F']:
    for a in q[1:]:par[_f(a)]=_f(q[0])
rc=np.array([_f(q[0]) for q in suit['F']]);big=collections.Counter(rc).most_common(1)[0][0]
haut=sous(suit,rc==big);OUR=-.235
# manches courtes : coupe au milieu du bras
def le_long(P_):
    o=np.full(len(P_),-1.)
    for s_ in 'LR':
        a=B['upperarm01.'+s_]['h'];d=B['lowerarm01.'+s_]['h']-a;L_=np.linalg.norm(d);d=d/L_
        o=np.where(P_[:,1]*S1[s_]>.20,((P_-a)@d)/L_,o)
    return o
MAN=.60
t_=le_long(haut['P']);haut=sous(haut,t_[haut['F']].min(1)<MAN);t_=le_long(haut['P']);b=bords(haut)
for s_ in 'LR':
    a=B['upperarm01.'+s_]['h'];d=B['lowerarm01.'+s_]['h']-a;q=[v for v in b if haut['P'][v,1]*S1[s_]>.22 and t_[v]>.3]
    haut['P'][q]+=np.outer(MAN+.02-t_[q],d)
    t2=np.clip((le_long(haut['P'])-.05)/.55,0,1);m=(haut['P'][:,1]*S1[s_]>.20);u_=d/np.linalg.norm(d);r=haut['P']-a;r-=np.outer(r@u_,u_)
    haut['P']+=np.where(m[:,None],r*.16*t2[:,None],0)
bas=sous(suit,(rc!=big)&(suit['P'][suit['F']][:,:,2].max(1)>OUR))
b=bords(bas);b=b[bas['P'][b][:,2]<-.1];bas['P'][b,2]=OUR
lisse(bas,2,b,.35)
# short un peu ample : on l'écarte de la cuisse vers le bas
for s in 'LR':
    a_,c_=B['upperleg01.'+s]['h'],B['lowerleg01.'+s]['h'];m=(bas['P'][:,1]*S1[s]>0);t=np.clip((bas['P'][:,2]-a_[2])/(c_[2]-a_[2]),0,1)[:,None]
    ax=a_+(c_-a_)*t;r=bas['P']-ax;r[:,2]=0;bas['P']+=np.where(m[:,None],r*(.02+.17*t),0)
bas['P'][:,1]*=1.02
for _ in range(3):
    pass
# bas du t-shirt ample, par-dessus le short ; ourlets réguliers
b=bords(haut);b=b[haut['P'][b][:,2]<.25];lisse(haut,3,np.setdiff1d(np.arange(len(haut['P'])),b),.5)
t2=np.clip((.42-haut['P'][:,2])/.30,0,1)[:,None];r=haut['P']-A(.035,0,0);r[:,2]=0;m=np.abs(haut['P'][:,1])<.26
haut['P']+=np.where(m[:,None],r*.10*t2,0)
cote={'haut':haut,'bas':bas}
body=np.where(G=='body')[0]
FB=np.array([F[i] for i in body]);UB=np.array([uvs[Fuv[i]] for i in body])
cach=np.array(sorted(suit['hide']));hid=np.zeros(len(V),bool);hid[cach]=True
hid&=(V[:,2]>OUR+.10)&(le_long(V)<MAN-.42)
# la peau couverte est gardée entière, rentrée de quelques millimètres sous le tissu
Nv=np.zeros_like(V);fn=np.cross(V[FB[:,1]]-V[FB[:,0]],V[FB[:,2]]-V[FB[:,0]])
for a in range(4):np.add.at(Nv,FB[:,a],fn)
Nv/=np.linalg.norm(Nv,axis=1,keepdims=True)+1e-12
hid=np.zeros(len(V));hid[cach]=1
hid*=np.clip((V[:,2]-(OUR+.05))/.05,0,1)*np.clip((MAN-.12-le_long(V))/.15,0,1)
P_=V.copy() if os.environ.get('NU') else V-Nv*(hid*.007)[:,None]
u,inv=np.unique(FB,return_inverse=True)
CORPS=dict(P=V[u],W=WM[u],F=inv.reshape(-1,4))
# haut de sport ajusté et cuissard sous le short : taillés dans le corps lui-même, donc jamais traversés par la peau
CF=V[FB].mean(1);LL=le_long(V)[FB].mean(1);MA=.62
def taille(m,ep,n):
    f=FB[m];u,inv=np.unique(f,return_inverse=True);p=dict(P=V[u].copy(),W=WM[u].copy(),F=inv.reshape(-1,4),UV=UB[m],hide=set());P0=p['P'].copy();N0=Nv[u];b=bords(p);W0=p['W'].copy();lisse(p,n,b);p['W']=W0
    e=((p['P']-P0)*N0).sum(1);p['P']=P0+N0*np.maximum(e,ep)[:,None]+0;return p,b,P0
# encolure : plan incliné, plus bas devant ; au-delà des trapèzes tout est couvert
COL=lambda x:.654-.40*x[:,0]
haut,b,P0=taille((CF[:,2]>.12)&(CF[:,2]<.71)&(((CF[:,2]<COL(CF)))|(np.abs(CF[:,1])>.08))&(LL<MA),.0045,8)
col=[v for v in b if haut['P'][v,2]>.5 and abs(haut['P'][v,1])<.2]
vois={v:set() for v in col}
for q in haut['F']:
    for a_ in range(4):
        x_,y_=q[a_],q[(a_+1)%4]
        if x_ in vois and y_ in vois:vois[x_].add(y_);vois[y_].add(x_)
for it in range(14):
    N_={v:(haut['P'][v]*.4+.6*np.mean([haut['P'][w] for w in vois[v]],0) if vois[v] else haut['P'][v]) for v in col}
    for v in col:
        haut['P'][v]=N_[v]
        if it<8:haut['P'][v,2]+=.3*np.clip(COL(haut['P'][v][None])[0]-haut['P'][v,2],-.03,.03)*(abs(haut['P'][v,1])<.1)
from mathutils.bvhtree import BVHTree
_t=BVHTree.FromPolygons([tuple(map(float,x)) for x in V[:13380]],[tuple(map(int,q)) for q in FB if max(q)<13380])
for v in col:
    l_,n_,_,_=_t.find_nearest(tuple(haut['P'][v]));haut['P'][v]=np.array(l_)+np.array(n_)*.005
for v in b:
    x=haut['P'][v]
    for s_ in 'LR':
        a=B['upperarm01.'+s_]['h'];d=B['lowerarm01.'+s_]['h']-a;L_=np.linalg.norm(d)
        if x[1]*S1[s_]>.22 and x[2]<.6:x+=d*(MA+.02-((x-a)@d)/L_**2)
# renfort discret des ourlets
haut['P'][b]+=(haut['P'][b]-P0[b])*0
haut['UV']=np.stack([haut['P'][haut['F']][:,:,1]+.6*haut['P'][haut['F']][:,:,0],haut['P'][haut['F']][:,:,2]],-1)
cuis,b,_=taille((CF[:,2]<.19)&(CF[:,2]>OUR+.07)&(np.abs(CF[:,1])<.32),.0035,2)
cach_=(CF[:,2]>.15)&(CF[:,2]<COL(CF)-.045)&(LL<MA-.14)|(CF[:,2]<=.16)&(CF[:,2]>OUR+.12)&(np.abs(CF[:,1])<.32)&(LL<0)
if not os.environ.get('NU'):
    f=FB[~cach_];u,inv=np.unique(f,return_inverse=True);peau=dict(P=V[u],W=WM[u],F=inv.reshape(-1,4),UV=UB[~cach_])
else:peau=dict(CORPS,UV=UB)
haut['P'][:,2]=np.where((haut['P'][:,2]<.172)&(np.abs(haut['P'][:,1])<.24),.172,haut['P'][:,2]) # l'ourlet s'arrête sous la ceinture du short
_z=np.clip((.225-haut['P'][:,2])/.03,0,1)*(np.abs(haut['P'][:,1])<.24);haut['P'][:,1]*=1-.06*_z;haut['P'][:,0]=.02+(haut['P'][:,0]-.02)*(1-.09*_z)
def ceinture():
    """taille du short : un bandeau régulier qui couvre la jonction avec le haut"""
    from scipy.ndimage import gaussian_filter1d as g1
    from scipy.spatial import cKDTree
    t=[BVHTree.FromPolygons(p['P'].tolist(),[list(map(int,q)) for q in p['F']]) for p in (haut,bas)];zz=np.linspace(.158,.236,7);n=120;th=np.arange(n)*2*np.pi/n;R_=np.zeros((7,n))
    for i,z in enumerate(zz):
        for j,a in enumerate(th):
            r=[(q[0]-__import__('mathutils').Vector((.02,0,z))).length for q in (b.ray_cast((.02,0,z),(np.cos(a),np.sin(a),0),.3) for b in t) if q[0]];R_[i,j]=max(r) if r else np.nan
        k=np.isfinite(R_[i]);R_[i]=np.interp(np.arange(n),np.arange(n)[k],R_[i][k],period=n)
    R_=np.maximum(g1(g1(R_,2.5,axis=1,mode='wrap'),1.,axis=0,mode='nearest'),0)+np.array([.0075,.009,.0095,.0095,.0095,.009,.0065])[:,None]
    P_=np.array([(.02+R_[i,j]*np.cos(th[j]),R_[i,j]*np.sin(th[j]),zz[i]) for i in range(7) for j in range(n)]);d,k=cKDTree(CORPS['P']).query(P_,8);w=1/(d+.01);w/=w.sum(1,keepdims=True)
    W_=(CORPS['W'][k]*w[...,None]).sum(1);F_=np.array([(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(6) for j in range(n)]);return dict(P=P_,W=W_,F=F_,UV=np.stack([P_[F_][:,:,1]*1.3+P_[F_][:,:,0],P_[F_][:,:,2]],-1),hide=set())
PIECES={'ceint':ceinture(),'peau':peau,'haut':haut,'cuis':cuis,'bas':bas,'yeux':proxy('eye'),'sourcils':proxy('proxies/eyebrows/eyebrow001'),'cils':proxy('proxies/eyelashes/eyelashes01'),'cheveux':proxy(os.environ.get('CHEV','proxies/hair/short01'))}
# ---------- matières ----------
def base(n,rough=.6,c='#808080'):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Base Color'].default_value=lin(c);return m,t,b
def img(t,p,data=False,**k):
    n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(p,check_existing=True)
    if data:n.image.colorspace_settings.name='Non-Color'
    return n
def bruit(t,sc,det=3,coord='UV'):
    c=t.nodes.new('ShaderNodeTexCoord');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;t.links.new(c.outputs[coord],n.inputs['Vector']);return n
def m_peau():
    m,t,b=base('peau',.48);L=t.links.new
    i=img(t,A_+'skins/young_caucasian_male2.jpg');h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=float(os.environ.get('SAT',1.06));h.inputs['Value'].default_value=float(os.environ.get('VAL',.80));h.inputs['Hue'].default_value=.503;i2=img(t,A_+'skins/peau2.png');L(i2.outputs[0],h.inputs['Color']);L(h.outputs[0],b.inputs['Base Color']) # teinte égalisée ; l'originale sert au relief
    b.inputs['Subsurface Weight'].default_value=.22;b.inputs['Subsurface Radius'].default_value=(1,.35,.18);b.inputs['Subsurface Scale'].default_value=.008;b.inputs['Specular IOR Level'].default_value=.42
    n=bruit(t,420,4);bw=t.nodes.new('ShaderNodeRGBToBW');L(i.outputs[0],bw.inputs[0])
    b1=t.nodes.new('ShaderNodeBump');b1.inputs['Strength'].default_value=.35;b1.inputs['Distance'].default_value=.006;L(bw.outputs[0],b1.inputs['Height'])
    b2=t.nodes.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.10;b2.inputs['Distance'].default_value=.0015;L(n.outputs[0],b2.inputs['Height']);L(b1.outputs[0],b2.inputs['Normal']);L(b2.outputs[0],b.inputs['Normal']);return m
def m_tissu(n,c,c2,rough=.85,plis=1.):
    m,t,b=base(n,rough);L=t.links.new
    i=img(t,A_+'proxies/clothes/male_casualsuit02_normal.webp',True);nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=plis;L(i.outputs[0],nm.inputs['Color'])
    w=bruit(t,900,2);b2=t.nodes.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.25;b2.inputs['Distance'].default_value=.001;L(w.outputs[0],b2.inputs['Height']);L(nm.outputs[0],b2.inputs['Normal']);L(b2.outputs[0],b.inputs['Normal'])
    g=bruit(t,14,4);mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs['A'].default_value=lin(c);mx.inputs['B'].default_value=lin(c2);L(g.outputs[0],mx.inputs['Factor']);L([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value=.25;b.inputs['Sheen Roughness'].default_value=.4;return m
def m_lycra(n,c,c2):
    m,t,b=base(n,.78);L=t.links.new
    g=bruit(t,9,3);mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs['A'].default_value=lin(c);mx.inputs['B'].default_value=lin(c2);L(g.outputs[0],mx.inputs['Factor']);L([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color'])
    # plis fins en travers du buste, trame du tissu
    tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(5,16,1);mp.inputs['Rotation'].default_value=(0,0,.35);L(tc.outputs['UV'],mp.inputs['Vector']);n1=t.nodes.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=2.2;n1.inputs['Detail'].default_value=3;n1.inputs['Distortion'].default_value=1.2;L(mp.outputs[0],n1.inputs['Vector'])
    b1=t.nodes.new('ShaderNodeBump');b1.inputs['Strength'].default_value=.18;b1.inputs['Distance'].default_value=.012;L(n1.outputs[0],b1.inputs['Height'])
    w=bruit(t,900,2);b2=t.nodes.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.2;b2.inputs['Distance'].default_value=.001;L(w.outputs[0],b2.inputs['Height']);L(b1.outputs[0],b2.inputs['Normal']);L(b2.outputs[0],b.inputs['Normal'])
    b.inputs['Sheen Weight'].default_value=.3;b.inputs['Sheen Roughness'].default_value=.35;return m
def m_alpha(n,p,rough,val=1.,sat=1.,al=1.):
    m,t,b=base(n,rough);L=t.links.new;i=img(t,p);h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=val;h.inputs['Saturation'].default_value=sat;L(i.outputs[0],h.inputs['Color']);L(h.outputs[0],b.inputs['Base Color'])
    k=t.nodes.new('ShaderNodeMath');k.operation='MULTIPLY';k.use_clamp=True;k.inputs[1].default_value=al;L(i.outputs[1],k.inputs[0]);L(k.outputs[0],b.inputs['Alpha']);b.inputs['Specular IOR Level'].default_value=.35
    bw=t.nodes.new('ShaderNodeRGBToBW');L(i.outputs[0],bw.inputs[0]);b1=t.nodes.new('ShaderNodeBump');b1.inputs['Strength'].default_value=.5;b1.inputs['Distance'].default_value=.004;L(bw.outputs[0],b1.inputs['Height']);L(b1.outputs[0],b.inputs['Normal']);return m
def m_uni(n,c,rough):return base(n,rough,c)[0]
def bruns(m):
    """cheveux : la texture ne donne que les reflets, la teinte est un brun franc"""
    t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');im=next(n for n in t.nodes if n.type=='TEX_IMAGE');bw=t.nodes.new('ShaderNodeRGBToBW');r=t.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color=lin('#1c100a');r.color_ramp.elements[1].color=lin('#8a5f3f');r.color_ramp.elements[1].position=.32
    t.links.new(im.outputs[0],bw.inputs[0]);t.links.new(bw.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Base Color']);return m
class Studio:
    def __init__(s,w=800,h=600,spp=24,drap=False):
        bpy.ops.wm.read_factory_settings(use_empty=True);sc=s.sc=bpy.context.scene
        sc.render.engine='CYCLES';c=sc.cycles;c.samples=spp;c.use_denoising=True;c.max_bounces=4;c.transparent_max_bounces=8;c.denoising_prefilter='FAST';c.denoising_quality='BALANCED';c.use_adaptive_sampling=True;c.adaptive_threshold=.04;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=3
        if os.environ.get('FILS'):sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ['FILS'])
        sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.use_persistent_data=True;sc.view_settings.view_transform='Standard'
        sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.compression=5;sc.render.film_transparent=True
        wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes['Background'];bg.inputs[0].default_value=(.93,.96,1,1);bg.inputs[1].default_value=.5
        s.m={'ceint':m_tissu('ceint','#1b2030','#141823',.75,.3),'peau':m_peau(),'haut':m_lycra('haut','#2f4a80','#28406f'),'cuis':m_lycra('cuis','#191d2b','#12151f'),'bas':m_tissu('bas','#191d2b','#12151f',.8,.9),
          'yeux':m_alpha('yeux',A_+'textures/eye_brown.png',.08),'sourcils':m_alpha('sourcils',A_+'proxies/eyebrows/eyebrow001.webp',.7,.6,1),'cils':m_alpha('cils',A_+'proxies/eyelashes/eyelashes01.webp',.7,.4),'cheveux':m_alpha('cheveux',A_+os.environ.get('CHEV','proxies/hair/short01')+'.webp',.6,1.5,.95,1.25),
          'bois':m_uni('bois','#8a6f55',.55),'noir':m_uni('noir','#1d1f26',.5),'ela':m_uni('ela','#a8332f',.45),'mur':m_uni('mur','#5a6275',.8)}
        bruns(s.m['cheveux'])
        g=bpy.data.meshes.new('sol');g.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]);s.sol=bpy.data.objects.new('sol',g);sc.collection.objects.link(s.sol);s.sol.is_shadow_catcher=True
        def area(loc,size,e,look=(0,0,.8),col=(1,1,1)):
            l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=size;l.color=col;o=bpy.data.objects.new('a',l);sc.collection.objects.link(o);o.location=loc;s.look(o,look)
        area((1.9,-2.7,4.3),1.5,175,col=(1,.965,.92));area((-3.2,1.8,2.9),1.0,150,col=(.88,.94,1));area((-2.6,-3.4,1.6),2.6,32)
        cd=bpy.data.cameras.new('c');cd.lens=62;s.cam=bpy.data.objects.new('c',cd);sc.collection.objects.link(s.cam);sc.camera=s.cam
        s.ob={}
        if drap:
            from drap import subd
        for k,p in PIECES.items():
            if drap and k=='bas':p=subd(p)
            me=bpy.data.meshes.new(k);fs=[list(dict.fromkeys(map(int,q))) for q in p['F']];me.from_pydata([tuple(map(float,x)) for x in p['P']],[],fs)
            uv=me.uv_layers.new(name='UVMap');co=[]
            for q,uq in zip(p['F'],p['UV']):
                vu=set()
                for v,z in zip(q,uq):
                    if v not in vu:vu.add(v);co+=[z[0],z[1]]
            uv.data.foreach_set('uv',co);me.materials.append(s.m[k]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
            o=bpy.data.objects.new(k,me);sc.collection.objects.link(o)
            if k in('haut','bas'):
                a=o.modifiers.new('e','SOLIDIFY');a.thickness=.004;a.offset=1
            if k in('peau','haut','cuis','bas','yeux','ceint'):md=o.modifiers.new('s','SUBSURF');md.levels=md.render_levels=1 if k not in('peau','haut','cuis') else int(os.environ.get('SUB',2))
            s.ob[k]=(o,p)
        s.tmp=[]
    def look(s,o,at):
        from mathutils import Vector
        o.rotation_euler=(Vector(at)-Vector(o.location)).to_track_quat('-Z','Y').to_euler()
    def setcam(s,loc,at,lens=None):
        s.cam.location=loc;s.look(s.cam,at)
        if lens:s.cam.data.lens=lens
    def mesh(s,n,v,f,m,smooth=False):
        me=bpy.data.meshes.new(n);me.from_pydata([tuple(map(float,x)) for x in v],[],[list(map(int,q)) for q in f]);me.materials.append(s.m[m]);o=bpy.data.objects.new(n,me);s.sc.collection.objects.link(o)
        if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        return o
    def box(s,c,d,m='bois',bev=.008):
        c,d=np.array(c),np.array(d)/2;v=[c+d*np.array(q) for q in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        o=s.mesh('b',v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;return o
    def tube(s,pts,r=.008,m='ela',smooth=False):
        cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4;sp=cu.splines.new('NURBS' if smooth else 'POLY');sp.points.add(len(pts)-1)
        for q,p in zip(sp.points,pts):q.co=(*map(float,p),1)
        if smooth:sp.use_endpoint_u=True;sp.order_u=3
        cu.materials.append(s.m[m]);o=bpy.data.objects.new('t',cu);s.sc.collection.objects.link(o);return o
    def clear(s):
        for o in s.tmp:bpy.data.objects.remove(o,do_unlink=True)
        s.tmp=[]
    def pose(s,T):
        for o,p in s.ob.values():
            X=deforme(p['P'],p['W'],T);o.data.vertices.foreach_set('co',X.ravel().astype('f'));o.data.update()
    def tissu(s,X):
        o=s.ob['bas'][0];o.data.vertices.foreach_set('co',X.ravel().astype('f'));o.data.update()
    def render(s,path):
        s.sc.render.filepath=path;bpy.ops.render.render(write_still=True)
    def fit(s,pts,w=1.75,az=20,el=9):
        r=np.pi/180;d=np.array([np.sin(az*r)*np.cos(el*r),-np.cos(az*r)*np.cos(el*r),np.sin(el*r)]);rt=np.array([np.cos(az*r),np.sin(az*r),0]);up=np.cross(rt,-d)
        a,b=pts@rt,pts@up;cw=max(a.max()-a.min(),w*.8);ch=max(b.max()-b.min(),w*.55)
        half=max(cw/2,ch/2*4/3)*1.14;at=rt*(a.max()+a.min())/2+up*((b.max()+b.min())/2-.01*ch)
        f=100;dist=half/(18/f)+.25;s.setcam(tuple(at+d*dist),tuple(at),f)
