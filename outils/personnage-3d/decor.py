"""Le dojo : tatamis, cloisons éclairées par l'arrière, boiseries, lumière rasante. dojo(S) remplace le fond vide de Studio."""
import bpy,numpy as np
from scene import lin,base,bruit
def _tatami(n,c,c2):
    m,t,b=base(n,.62);L=t.links.new;co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(260,26,1);w=t.nodes.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=1;w.inputs['Detail'].default_value=3
    L(co.outputs['Object'],mp.inputs['Vector']);L(mp.outputs[0],w.inputs['Vector']);g=bruit(t,2.2,4,'Object');mu=t.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY_ADD';mu.inputs[1].default_value=.55;L(w.outputs[0],mu.inputs[0]);ad=t.nodes.new('ShaderNodeMath');ad.operation='MULTIPLY';ad.inputs[1].default_value=.45;L(g.outputs[0],ad.inputs[0]);L(ad.outputs[0],mu.inputs[2])
    mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs['A'].default_value=lin(c);mx.inputs['B'].default_value=lin(c2);L(mu.outputs[0],mx.inputs['Factor']);L([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color'])
    bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.002;L(w.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal']);return m
def _bois(n,c,c2,axe=2,r=.45):
    m,t,b=base(n,r);L=t.links.new;co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');s=[38,38,38];s[axe]=1.6;mp.inputs['Scale'].default_value=s;w=t.nodes.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=1;w.inputs['Detail'].default_value=6;w.inputs['Distortion'].default_value=1.2
    L(co.outputs['Object'],mp.inputs['Vector']);L(mp.outputs[0],w.inputs['Vector']);mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs['A'].default_value=lin(c);mx.inputs['B'].default_value=lin(c2);L(w.outputs[0],mx.inputs['Factor']);L([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color'])
    bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.2;bp.inputs['Distance'].default_value=.002;L(w.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal']);return m
def _lum(n,c,f):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=lin(c);e.inputs[1].default_value=f;o=t.nodes.new('ShaderNodeOutputMaterial')
    g=bruit(t,1.1,2,'Object');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=.55*f;mr.inputs['To Max'].default_value=1.35*f;t.links.new(g.outputs[0],mr.inputs['Value']);t.links.new(mr.outputs[0],e.inputs[1]);t.links.new(e.outputs[0],o.inputs['Surface']);return m
def dojo(S,chaise=False):
    sc=S.sc;sc.render.film_transparent=False;sc.render.image_settings.color_mode='RGB';bpy.data.objects.remove(S.sol,do_unlink=True)
    for o in [o for o in sc.collection.objects if o.type=='LIGHT']:bpy.data.objects.remove(o,do_unlink=True)
    bg=sc.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.55,.68,1,1);bg.inputs[1].default_value=.06
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.15
    S.m.update(tat=_tatami('tat','#8d8f72','#6f7459'),tat2=_tatami('tat2','#7f8468','#656b52'),bord=base('bord',.8,'#1b2438')[0],boisf=_bois('boisf','#3a2618','#1f130b'),boisc=_bois('boisc','#8a5f3c','#5d3c22'),bois=_bois('boism','#7d5636','#53361f'),papier=_lum('papier','#ffdcae',.95),mur=S.m['mur'],ela=S.m['ela'])
    b=S.m['ela'].node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=lin('#c4211f');b.inputs['Roughness'].default_value=.42
    # tatamis d'un mètre sur deux, joints décalés, liserés bleus
    for i in range(-3,5):
        for j in range(-3,4):
            y=j*2+(i%2)*1.;S.box((i*1.+.35,y+.4,-.02),(.994,1.994,.04),'tat' if (i+j)%2 else 'tat2',.004)
    S.box((0,0,-.06),(30,30,.02),'bord')
    # fond : soubassement en bois, cloisons de papier éclairées, montants et traverses
    y=3.6;S.box((0,y,.42),(14,.08,.84),'boisf',.004);S.box((0,y-.05,.87),(14,.14,.07),'boisc',.006);S.box((0,y+.06,2.0),(14,.01,2.4),'papier');S.box((0,y-.04,2.62),(14,.13,.12),'boisf',.006)
    for k in range(-12,13):
        S.box((k*.56,y,1.75),(.028 if k%4 else .13,.05 if k%4 else .15,1.75),'boisf' ,.003)
    for z in (1.25,1.62,1.99,2.36):S.box((0,y+.01,z),(14,.035,.022),'boisf',.002)
    # panneaux verticaux du soubassement
    for k in range(-20,21):S.box((k*.34,y-.045,.42),(.012,.01,.8),'bord')
    def area(loc,size,e,look,col,sy=None):
        l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=size;l.color=col
        if sy:l.shape='RECTANGLE';l.size_y=sy
        o=bpy.data.objects.new('a',l);sc.collection.objects.link(o);o.location=loc;S.look(o,look)
    area((2.6,-2.6,3.0),1.1,250,(0,0,.9),(1,.90,.78),1.6)      # lumière principale, chaude
    area((-2.8,2.4,2.6),.7,230,(0,0,1.1),(.62,.78,1),1.8)       # contre-jour froid, détache la silhouette
    area((2.4,2.6,2.4),.6,90,(0,0,1.1),(1,.82,.62),1.4)         # liseré chaud
    area((-3.0,-3.0,1.4),2.4,24,(0,0,.9),(.75,.85,1))           # débouchage doux
def optique(S,cible,f=2.2):
    d=S.cam.data;d.dof.use_dof=True;d.dof.focus_distance=float(np.linalg.norm(np.array(S.cam.location)-np.array(cible)));d.dof.aperture_fstop=f
