import os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,F=1080,1920,30
R=os.path.dirname(os.path.abspath(__file__)); D=R+'/bahan/'; O=R+'/hasil/'
os.makedirs(O,exist_ok=True)
fp='/usr/share/fonts/opentype/inter/Inter-%s.otf'
font=lambda s,w='ExtraBold':ImageFont.truetype(fp%w,s)
BLUE=(10,120,215,255); GOLD=(250,196,50,255); WHITE=(255,255,255,255)
ease=lambda t:t*t*(3-2*t)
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
def cap(a,b,y=230,size=76): return layer([(a,B),(b,GOLD)],y,size)
c1=cap('Meja billiard kami','ganti laken baru!')
c2=cap('Pertama, meja','dibongkar dulu')
c3=cap('Sisi meja dibungkus','kain baru',1340)
c4=cap('Laken dibentangkan','sampai rata',1340)
c5=cap('Ditarik kencang,','dikunci di bawah',1340)
c6=cap('Dikerjakan teliti','sampai ke kolong meja')
c7=cap('Kerataan meja dicek','pakai waterpass',1340)
c8=cap('Main makin nyaman','di Ombilliard Jogja!')
C=[('4752',.4,3.2,c1),('4751',.5,2.8,c2),('4757',3,2.4,c2),('4735',4.2,2.8,c3),('4759',14,2.6,c3),('4753',0,3,c4),
   ('4743',0,1.6,c5),('4755',2,2.6,c5),('4768',1,2.4,c6),('4733',.8,2.2,c6),('4747',1,2.8,c7),('4748',5,2.6,c7),
   ('4616',0,2.8,c8),('e4c',7,2.4,c8)]
S=[((lambda n=n,a=a,d=d:clip(n+'.mov',a,d)),t) for n,a,d,t in C]+[(lambda:endcard(3.8),endtext())]
def enc(name):
    return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-movflags','+faststart',O+name],stdin=subprocess.PIPE)
a=enc('ganti-laken-40detik.mp4'); b=enc('ganti-laken-40detik-tanpa-teks.mp4')
for k,(g,tx) in enumerate(S):
    last=k==len(S)-1; same=k>0 and S[k-1][1] is tx; al=tx.getchannel('A')
    for i,f in enumerate(g()):
        c=f.convert('RGB'); m=c.copy()
        t=1 if same else ease(min(1,max(0,i-(8 if last else 2))/8)); t=max(t,1 if k==0 else 0)
        m.paste(tx,(0,int(36*(1-t))),al if t==1 else al.point(lambda v:int(v*t)))
        a.stdin.write(m.tobytes()); b.stdin.write((m if last else c).tobytes())
for p in(a,b):
    p.stdin.close(); assert p.wait()==0
