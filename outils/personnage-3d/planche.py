"""planche.py <geste>... : 8 images réparties par geste -> /tmp/s.png ; signale aussi les sauts d'image"""
import sys,glob,numpy as np
from PIL import Image
L=sys.argv[1:];W=Image.new('RGB',(1920,360*len(L)*1))
W=Image.new('RGB',(400*5,300*2*len(L)))
for r,k in enumerate(L):
    fs=sorted(glob.glob(f'/home/user/r3d2/pret/{k}/[0-9]*.png'));n=len(fs)
    for c in range(10):W.paste(Image.open(fs[c*n//10]).resize((400,300)),(c%5*400,(r*2+c//5)*300))
    S=[np.asarray(Image.open(f).convert('L').resize((200,150)),'f') for f in fs];d=np.array([abs(S[i]-S[i-1]).mean() for i in range(n)]);v=d/(np.median([np.roll(d,j) for j in range(-3,4)],0)+.05);print(k,n,'diff max',d.max().round(2),'pics',[(int(i),float(v[i].round(1))) for i in np.where((v>2.2)&(d>.6))[0]])
W.save('/tmp/s.png')
