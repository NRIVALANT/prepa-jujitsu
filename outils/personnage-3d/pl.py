import sys,glob
from PIL import Image
r=[];
for k in sys.argv[2:]:
    fs=sorted(glob.glob(f'{sys.argv[1]}/{k}/[0-9]*.png'));r.append(fs)
im=Image.open(r[0][0]);w,h=440,330;c=max(map(len,r));W=Image.new('RGB',(w*c,h*len(r)),'white')
for y,fs in enumerate(r):
    for x,f in enumerate(fs):
        i=Image.open(f).convert('RGBA').resize((w,h));W.paste(i,(x*w,y*h),i)
W.save('/tmp/t.png')
