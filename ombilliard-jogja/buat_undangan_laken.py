# Video undangan 40 detik: hanya memakai klip dari folder Drive "Ganti Laken".
import os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,F=1080,1920,30
R=os.path.dirname(os.path.abspath(__file__)); D=R+'/bahan/'; O=R+'/hasil/'; os.makedirs(O,exist_ok=True)
font=lambda s,w:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
WHITE=(255,255,255,255); GOLD=(255,206,84,255)
ease=lambda t:t*t*(3-2*t)
LOOK='eq=contrast=1.10:brightness=0.015:saturation=1.06,colorbalance=rs=-0.02:bs=0.05:rh=0.04:bh=-0.04,vignette=PI/6.5'
def clip(n,ss,dur,slow=1):
    N=round(dur*F)
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',f'{D}{n}.mov','-an','-vf',f'setpts={slow}*PTS,fps={F},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{LOOK}','-frames:v',str(N),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,check=True).stdout
    fr=np.frombuffer(p,np.uint8).reshape(-1,H,W,3); assert len(fr)==N,(n,len(fr),N)
    return [Image.fromarray(f) for f in fr]
def text(rows):   # (teks, y, ukuran, tebal, warna)
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    for s,y,z,w,c in rows:
        assert d.textlength(s,font=font(z,w))<980,s
        d.text((W/2,y),s,font=font(z,w),fill=(0,0,0,255),anchor='mm',stroke_width=5)
    sh=im.filter(ImageFilter.GaussianBlur(9)); d=ImageDraw.Draw(sh)
    for s,y,z,w,c in rows: d.text((W/2,y),s,font=font(z,w),fill=c,anchor='mm',stroke_width=2,stroke_fill=(0,0,0,150))
    return sh
sub=lambda a,b:text([(a,1370,64,'SemiBold',WHITE),(b,1458,74,'ExtraBold',GOLD)])
# klip per adegan, teks, jeda teks (detik)
S=[([('4752',.6,4.2)],sub('Ada yang baru','di Ombilliard Jogja'),1.0),
   ([('4753',0,3.6)],sub('Meja kami berganti','laken baru'),.3),
   ([('4751',.5,2.6),('4757',3,1.8)],sub('Dibongkar','dengan hati-hati'),.6),
   ([('4735',4.2,2.4),('4759',14,2.0)],sub('Dipasang dengan tangan','penuh ketelitian'),.4),
   ([('4743',0,1.6),('4755',2,2.0)],sub('Ditarik kencang','sampai rata'),.4),
   ([('4747',1,2.4),('4746',8.2,2.2)],sub('Diperiksa lagi, supaya','mainmu makin nyaman'),.4),
   ([('4738',3.2,4.4,1.4)],sub('Sekarang, giliran kamu','yang mencobanya'),.5),
   ([('4770',.2,3.2)],sub('Ajak teman,','ajak keluarga'),.5)]
END=7.6
def card():
    im=text([('OMBILLIARD',650,128,'Black',WHITE),('JOGJA',790,128,'Black',GOLD),('Laken baru, main makin nyaman',930,56,'SemiBold',WHITE),
      ('Jl. Laksda Adisucipto No. 17',1265,54,'Bold',WHITE),('Demangan, Yogyakarta',1340,54,'Bold',WHITE),('@ombilliard.jogja',1440,50,'SemiBold',GOLD)])
    d=ImageDraw.Draw(im); d.rounded_rectangle((130,1040,950,1170),65,fill=GOLD)
    d.text((W/2,1105),'WA 0813-1312-0813',font=font(62,'ExtraBold'),fill=(15,20,35,255),anchor='mm'); return im
def enc(n): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',O+n],stdin=subprocess.PIPE)
fade=lambda al,t:al.point(lambda v:int(v*t))
a=enc('undangan-laken-baru-bisu.mp4'); b=enc('undangan-laken-baru-tanpa-teks.mp4'); black=Image.new('RGB',(W,H)); total=0
def put(f,g):
    global total; a.stdin.write(f.tobytes()); b.stdin.write(g.tobytes()); total+=1
for k,(cs,tx,dl) in enumerate(S):
    n=round(sum(c[2] for c in cs)*F); al=tx.getchannel('A'); i=0
    for c in cs:
        for f in clip(*c):
            if k==0 and i<18: f=Image.blend(black,f,ease(i/18))
            m=f.copy(); t=ease(min(1,max(0,(i-dl*F)/10)))*ease(min(1,(n-1-i)/6))
            if t>0: m.paste(tx,(0,0),al if t==1 else fade(al,t))
            put(m,f); i+=1; last=f
bg=Image.blend(last.filter(ImageFilter.GaussianBlur(28)),Image.new('RGB',(W,H),(6,14,34)),.66); cd=card(); al=cd.getchannel('A'); N=round(END*F)
for i in range(N):
    f=Image.blend(last,bg,ease(min(1,i/15))); t=ease(min(1,max(0,(i-8)/14)))
    if t>0: f.paste(cd,(0,0),al if t==1 else fade(al,t))
    if i>N-13: f=Image.blend(black,f,(N-1-i)/12)
    put(f,f)
assert total==40*F,total
for p in(a,b): p.stdin.close(); assert p.wait()==0
