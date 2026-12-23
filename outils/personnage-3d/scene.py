import bpy,numpy as np,sys
from rig import *
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)];return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(n,c,rough=.6,sheen=0,sss=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=lin(c);b.inputs['Roughness'].default_value=rough
    if sheen:b.inputs['Sheen Weight'].default_value=sheen
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.02,.012,.008);b.inputs['Subsurface Scale'].default_value=1
    return m
Cface=np.array([V[f].mean(0) for f in F])
def armpos(c):
    out=np.full(len(c),-1.)
    for s in 'LR':
        a=B['upperarm01.'+s]['h'];d=B['wrist.'+s]['h']-a;L=np.linalg.norm(d);d/=L
        m=c[:,1]*S1[s]>.19;t=((c-a)@d)/L;out=np.where(m,t,out)
    return out
AP=armpos(Cface);ARM=np.abs(Cface[:,1])>.235
TOP=(Cface[:,2]>.125)&(~ARM|(AP<.36))&(Cface[:,2]-.25*(Cface[:,0]<0)*0<.665)
PANT=(Cface[:,2]<=.20)&(Cface[:,2]>-.70)&(np.abs(Cface[:,1])<.42)&~((AP>.3)&ARM&(Cface[:,2]>-.0))
tg=G=='helper-tights';bd=G=='body'
TOPi=(Cface[:,2]>.10)&(~ARM|(AP<.31))&(Cface[:,2]<.63);PANTi=(Cface[:,2]<=.14)&(Cface[:,2]>-.665)&~((AP>.3)&ARM&(Cface[:,2]>-.0))
parts={'peau':[i for i in np.where((bd&~TOPi&~PANTi)|(G=='helper-l-eye')|(G=='helper-r-eye'))[0]],'haut':list(np.where(tg&TOP)[0]),'bas':list(np.where(tg&PANT)[0])}
from collections import Counter
def ourlets(fi,kind):
    e=Counter(tuple(sorted((F[i][a],F[i][(a+1)%len(F[i])]))) for i in fi for a in range(len(F[i])))
    b=set(v for k,c in e.items() if c==1 for v in k)
    for v in b:
        x=V[v];done=False
        for sd in 'LR':
            a=B['upperarm01.'+sd]['h'];d=B['wrist.'+sd]['h']-a;L=np.linalg.norm(d);d=d/L
            if kind=='haut' and x[1]*S1[sd]>.24 and x[2]<.6:
                t=(x-a)@d/L;V[v]=x+d*L*(.36-t);done=True
        if done:continue
        if kind=='haut':
            if x[2]>.5:V[v][2]=.655-.12*max(0,x[0]-.0)
            else:V[v][2]=.10
        elif x[2]<0:V[v][2]=-.69
ourlets(parts['haut'],'haut');ourlets(parts['bas'],'bas')
class Studio:
    def __init__(s,w=800,h=600,spp=24,cam=(2.1,-5.6,1.25),at=(0,0,.86),lens=62,bg='#e9e8e6'):
        bpy.ops.wm.read_factory_settings(use_empty=True);sc=s.sc=bpy.context.scene
        sc.render.engine='CYCLES';c=sc.cycles;c.samples=spp;c.use_denoising=True;c.max_bounces=3;c.denoising_prefilter='FAST';c.denoising_quality='FAST';c.use_adaptive_sampling=True;c.adaptive_threshold=.05
        sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.use_persistent_data=True;sc.view_settings.view_transform='AgX' if 0 else 'Standard'
        sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=5
        wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.42
        s.m={'peau':mat('peau','#a59d93',.65),'haut':mat('haut','#242528',.85,.3),'bas':mat('bas','#17181a',.85,.3),'fond':mat('fond','#a8a7a5',1),'mur':mat('mur','#b9b8b5',1),'bois':mat('bois','#6d5d4c',.6),'noir':mat('noir','#232323',.5),'ela':mat('ela','#b08a3c',.45)}
        pr=[(-9,0)]+[(4+2.5*np.sin(i/24*np.pi/2),2.5-2.5*np.cos(i/24*np.pi/2)) for i in range(25)]+[(6.5,12)]
        s.mesh('cyclo',[(x,y,z) for y,z in pr for x in (-16,16)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pr)-1)],'fond',True)
        def area(loc,size,e,look=(0,0,.8)):
            l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=size;o=bpy.data.objects.new('a',l);sc.collection.objects.link(o);o.location=loc;s.look(o,look)
        area((2.8,-3.6,4.2),2.4,150);area((-3.0,1.6,2.8),1.4,130)
        cd=bpy.data.cameras.new('c');cd.lens=lens;s.cam=bpy.data.objects.new('c',cd);sc.collection.objects.link(s.cam);sc.camera=s.cam;s.setcam(cam,at)
        s.ob={}
        for k,fi in parts.items():
            used=np.unique(np.concatenate([F[i] for i in fi]));mp={v:i for i,v in enumerate(used)}
            o=s.mesh(k,V[used],[[mp[v] for v in F[i]] for i in fi],k,True);md=o.modifiers.new('s','SUBSURF');md.levels=md.render_levels=1
            if k!='peau':d=o.modifiers.new('d','DISPLACE');d.strength=.013 if k=='haut' else .004;d.mid_level=0
            s.ob[k]=(o,used)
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
    def pose(s,X):
        for o,u in s.ob.values():
            o.data.vertices.foreach_set('co',X[u].ravel().astype('f'));o.data.update()
    def render(s,path):
        s.sc.render.filepath=path;bpy.ops.render.render(write_still=True)

    def fit(s,pts,w=1.75,az=20,el=9):
        r=np.pi/180;d=np.array([np.sin(az*r)*np.cos(el*r),-np.cos(az*r)*np.cos(el*r),np.sin(el*r)]);rt=np.array([np.cos(az*r),np.sin(az*r),0]);up=np.cross(rt,-d)
        a,b=pts@rt,pts@up;cw=max(a.max()-a.min(),w*.8);ch=max(b.max()-b.min(),w*.55)
        half=max(cw/2,ch/2*4/3)*1.14;at=rt*(a.max()+a.min())/2+up*((b.max()+b.min())/2-.01*ch)
        f=62;dist=half/(18/f)+.25;s.setcam(tuple(at+d*dist),tuple(at),f)

    def masque(s,path):
        c=s.sc.cycles;r=s.sc.render;cy=bpy.data.objects['cyclo'];n=c.samples
        c.samples=8;c.use_denoising=False;c.use_adaptive_sampling=False;c.max_bounces=0;r.film_transparent=True;cy.hide_render=True;r.image_settings.color_mode='RGBA'
        s.render(path)
        c.samples=n;c.use_denoising=True;c.use_adaptive_sampling=True;c.max_bounces=3;r.film_transparent=False;cy.hide_render=False;r.image_settings.color_mode='RGB'
