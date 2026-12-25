import os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
W,H,F=1080,1920,30
R=os.path.dirname(os.path.abspath(__file__)); D=R+'/bahan/'; O=R+'/hasil/'
os.makedirs(O,exist_ok=True)
fp='/usr/share/fonts/opentype/inter/Inter-%s.otf'
font=lambda s,w='ExtraBold':ImageFont.truetype(fp%w,s)
BLUE=(10,120,215,255); GOLD=(250,196,50,255); WHITE=(255,255,255,255)
K=3024/1659
ease=lambda t:t*t*(3-2*t)
def photo(n,a,b,dur):   # a,b=(x,y,w) in displayed px
    im=ImageOps.exif_transpose(Image.open(D+n)).convert('RGB'); N=int(dur*F)
    for i in range(N):
        t=i/(N-1); x,y,w=[(p+(q-p)*t)*K for p,q in zip(a,b)]
        yield im.resize((W,H),Image.LANCZOS,box=(x,y,min(x+w,im.width),min(y+w*16/9,im.height)))
def clip(n,ss,dur,slow=1):
    N=int(dur*F)
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',D+n,'-an','-vf',f'setpts={slow}*PTS,fps={F},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}','-frames:v',str(N),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,check=True).stdout
    fr=np.frombuffer(p,np.uint8).reshape(-1,H,W,3); assert len(fr)==N,(n,len(fr),N)
    for f in fr: yield Image.fromarray(f)
def endcard(dur):
    N=int(dur*F); yy=np.linspace(0,1,H)[:,None]; xx=np.linspace(-1,1,W)[None]
    g=np.exp(-((yy-.36)**2*14+xx**2*1.6))[...,None]
    bg=Image.fromarray((np.array([6,20,58])*(1-g)+np.array([24,92,170])*g).astype(np.uint8))
    lg=Image.open(D+'logo.png').convert('RGBA'); lg=lg.crop(lg.getchannel('A').point(lambda v:255*(v>20)).getbbox())
    for i in range(N):
        t=ease(min(1,i/12)); w=int(960*(.88+.12*t)); l=lg.resize((w,int(w*lg.height/lg.width)),Image.LANCZOS)
        l.putalpha(l.getchannel('A').point(lambda v:int(v*t))); f=bg.copy(); f.paste(l,((W-w)//2,690-l.height//2),l); yield f
def layer(lines,y,size):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); f=font(size); h=int(size*1.55)
    for k,(s,c) in enumerate(lines):
        w=d.textlength(s,font=f); assert w<960,(s,w); x=(W-w)/2; top=y+k*h
        d.rounded_rectangle((x-34,top,x+w+34,top+h-10),22,fill=c)
        d.text((W/2,top+(h-10)/2),s,font=f,fill=(10,20,45,255) if c==GOLD else WHITE,anchor='mm')
    return im
def endtext():
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((130,1040,950,1170),65,fill=GOLD)
    d.text((W/2,1105),'WA 0813-1312-0813',font=font(62),fill=(10,20,45,255),anchor='mm')
    d.text((W/2,1255),'Jl. Laksda Adisucipto No. 17',font=font(50,'Bold'),fill=WHITE,anchor='mm')
    d.text((W/2,1325),'Demangan, Yogyakarta',font=font(50,'Bold'),fill=WHITE,anchor='mm')
    d.text((W/2,1425),'@ombilliard.jogja',font=font(46,'SemiBold'),fill=GOLD,anchor='mm')
    return im
B=(10,90,180,240)
S=[(lambda:clip('e4c.mov',0,2.2,1.5),layer([('Bosan nongkrong',B),('gitu-gitu aja?',GOLD)],215,78)),
 (lambda:clip('4627.mov',0.2,2.8),layer([('Main billiard yuk,',B),('di Ombilliard Jogja!',GOLD)],300,80)),
 (lambda:clip('4443.mov',4.6,2.9),layer([('Tempatnya nyaman',B),('buat teman & keluarga',GOLD)],300,74)),
 (lambda:clip('e4c.mov',10.6,2.5),layer([('Suka tantangan?',B),('Adu skill di sini!',GOLD)],1330,80)),
 (lambda:clip('4517.mov',5.6,1.7),layer([('Sambil ngopi',B),('juga bisa',GOLD)],1230,82)),
 (lambda:clip('4732.mov',.5,1.4),layer([('Sambil ngopi',B),('juga bisa',GOLD)],1230,82)),
 (lambda:endcard(3.8),endtext())]
def enc(name):
    return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-movflags','+faststart',O+name],stdin=subprocess.PIPE)
a=enc('ombilliard-promo.mp4'); b=enc('ombilliard-promo-tanpa-teks.mp4')
for k,(g,tx) in enumerate(S):
    last=k==6; al=tx.getchannel('A')
    for i,f in enumerate(g()):
        c=f.convert('RGB'); m=c.copy()
        t=1 if k==5 else ease(min(1,max(0,i-(8 if last else 2))/8)); t=max(t,1 if k==0 else 0)
        m.paste(tx,(0,int(36*(1-t))),al if t==1 else al.point(lambda v:int(v*t)))
        a.stdin.write(m.tobytes()); b.stdin.write((m if last else c).tobytes())
for p in(a,b):
    p.stdin.close(); assert p.wait()==0
