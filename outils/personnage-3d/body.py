import json, numpy as np
D='/home/user/r3d2/'
def load():
    V=[];F=[];G=[];g=None
    for l in open(D+'base.obj'):
        if l[:2]=='v ':V.append([float(x) for x in l.split()[1:4]])
        elif l[:2]=='g ':g=l.split()[1]
        elif l[:2]=='f ':F.append([int(t.split('/')[0])-1 for t in l.split()[1:]]);G.append(g)
    V=np.array(V)
    def tgt(n,w):
        for l in open(D+n):
            if l[0]!='#' and l.strip():
                a=l.split();V[int(a[0])]+=w*np.array([float(x) for x in a[1:4]])
    tgt('caucasian-male-young.target',1.0)
    tgt('universal-male-young-maxmuscle-averageweight.target',.62)
    tgt('male-young-averagemuscle-averageweight-idealproportions.target',.7)
    R=json.load(open(D+'default.mhskel'));W=json.load(open(D+'default_weights.mhw'))['weights']
    # repère : x avant, y gauche, z haut, en mètres
    V=np.stack([V[:,2],V[:,0],V[:,1]],1)/10
    J={k:V[v].mean(0) for k,v in R['joints'].items()}
    bones={k:dict(p=b['parent'],h=J[b['head']],t=J[b['tail']]) for k,b in R['bones'].items()}
    # épaule un peu moins volumineuse (elle gonflait bras fléchis)
    for s_,g in (('L',1),('R',-1)):
        a=bones['upperarm01.'+s_]['h'];d=bones['lowerarm01.'+s_]['h']-a;L=np.linalg.norm(d);d=d/L
        t=(V-a)@d/L;q=V-a-np.outer((V-a)@d,d);r=np.linalg.norm(q,axis=1)
        k=.17*np.exp(-((t-.12)/.28)**2)*np.clip((V[:,1]*g-.20)/.05,0,1)*(r<.14)*(np.abs(V[:,1])<.42)
        V-=q*k[:,None]
    return V,F,np.array(G),bones,W
if __name__=='__main__':
    V,F,G,b,W=load()
    print(V.min(0),V.max(0))
    for k in ['root','spine05','spine03','spine01','neck01','head','clavicle.L','shoulder01.L','upperarm01.L','upperarm02.L','lowerarm01.L','lowerarm02.L','wrist.L','pelvis.L','upperleg01.L','upperleg02.L','lowerleg01.L','lowerleg02.L','foot.L','finger3-1.L','finger3-2.L','finger1-1.L','toe1-1.L']:
        print(k,b[k]['p'],b[k]['h'].round(3),b[k]['t'].round(3))
    t=[f for f,g in zip(F,G) if g=='helper-tights'];vi=np.unique(np.concatenate(t));w=set(i for x in W.values() for i,_ in x);print('tights',len(t),V[vi].min(0),V[vi].max(0),len(set(vi)-w))
    bd=[f for f,g in zip(F,G) if g=='body'];print('body',len(bd))
