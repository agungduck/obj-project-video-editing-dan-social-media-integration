# Dua video 40 detik yang berbeda: python3 buat_undangan_dua_gaya.py hard|soft <narasi.mp3> <musik>
# Klip dari folder Drive konten ("Mentahan Video" dan "Ganti Laken") disimpan di bahan/.
import os, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,F,DUR=1080,1920,30,40
R=os.path.dirname(os.path.abspath(__file__)); D=R+'/bahan/'; O=R+'/hasil/'
gaya,NARASI,MUSIK=sys.argv[1:4]; HARD=gaya=='hard'
ANTON,SERIF,SERIFI=(D+f'font/{n}.woff' for n in('anton','playfair','playfair-i'))
INTER='/usr/share/fonts/opentype/inter/Inter-%s.otf'
font=lambda p,s:ImageFont.truetype(p,s)
WHITE=(255,255,255,255); GOLD=(255,206,40,255); BLUE=(18,92,214,255); NAVY=(8,20,48); CREAM=(255,240,214,255)
ease=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
LOOK='eq=contrast=1.14:saturation=1.22:brightness=0.01,unsharp=5:5:0.5' if HARD else 'eq=contrast=1.04:saturation=0.92:brightness=0.02,colorbalance=rm=0.05:bm=-0.05:rh=0.04:bh=-0.05,vignette=PI/6'
def frames(n,ss,cnt,slow=1):
    q=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',str(ss),'-i',f'{D}{n}.mov','-an','-vf',f'setpts={slow}*(PTS-STARTPTS),fps={F},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{LOOK}','-frames:v',str(cnt),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    k=0
    while True:
        b=q.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        k+=1; yield Image.fromarray(np.frombuffer(b,np.uint8).reshape(H,W,3))
    q.wait(); assert k==cnt,(n,ss,k,cnt)
def zoom(im,z):
    if z<=1.001: return im
    w,h=W/z,H/z; return im.resize((W,H),Image.BILINEAR,((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2))
def paste(f,layer,al,cy=None,s=1):
    if al<=0: return
    if s!=1:
        w,h=int(W*s),int(H*s); l=layer.resize((w,h),Image.BILINEAR); pos=(int(W/2-w/2),int(cy-cy*s))
    else: l,pos=layer,(0,0)
    f.paste(l,pos,l.getchannel('A') if al>=1 else l.getchannel('A').point(lambda v:int(v*al)))
def shadow(draw,blur=10,op=.8):
    im=Image.new('RGBA',(W,H)); draw(ImageDraw.Draw(im),True); a=im.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point(lambda v:int(v*op))
    im=Image.new('RGBA',(W,H),(0,0,0,0)); im.putalpha(a); draw(ImageDraw.Draw(im),False); return im
def logo(w,y):
    l=Image.open(D+'logo.png').convert('RGBA'); l=l.crop(l.getbbox()); l=l.resize((w,round(l.height*w/l.width)),Image.LANCZOS)
    im=Image.new('RGBA',(W,H)); im.alpha_composite(l,((W-w)//2,y)); return im,y+l.height
def big(rows,y=1290):      # hard: huruf besar, baris terakhir di kotak kuning
    def dr(d,sh):
        yy=y
        for i,(s,z) in enumerate(rows):
            fo=font(ANTON,z); w=d.textlength(s,font=fo); assert w<960,(s,w); last=i==len(rows)-1; h=z*1.32
            if last: d.rounded_rectangle((W/2-w/2-34,yy-h/2,W/2+w/2+34,yy+h/2),18,fill=GOLD)
            d.text((W/2,yy),s,font=fo,fill=(10,18,40,255) if last else WHITE,anchor='mm',stroke_width=0 if last else 5,stroke_fill=(10,18,40,255))
            yy+=h/2+(rows[i+1][1]*.66+16 if not last else 0)
    return shadow(dr,14,.7)
def calm(rows,y=1400):     # soft: huruf serif, tanpa kotak
    def dr(d,sh):
        for i,(s,p,z) in enumerate(rows):
            fo=font(p,z); assert d.textlength(s,font=fo)<940,s; d.text((W/2,y+i*92),s,font=fo,fill=CREAM,anchor='mm')
    im=shadow(dr,12,1); a=Image.new('L',(1,H)); a.putdata([int(150*ease((q-1050)/330)*(1-.25*ease((q-1600)/320))) for q in range(H)])
    g=Image.new('RGBA',(W,H),(18,11,6,0)); g.putalpha(a.resize((W,H))); g.alpha_composite(im); return g
if HARD:
    B=.46875; g=lambda b:round((b*B+.02)*F) if b else 0
    # klip, mulai (dtk), panjang (ketukan)
    SH=[('4443',.2,2),('4516',2.6,2),('4627',1.6,3),('4441',.5,3),
        ('4746',.2,3),('4747',.5,2),('4476',.3,3),
        ('4444',1.6,3),('4616',.1,3),
        ('4628',3,2),('4626',.2,2),('4482',.1,2),('4641',7.3,1),
        ('4517',4.6,3),('4495',.2,2),('4706',.3,2),('4702',.4,2),
        ('4469',3.1,3),('4443',5,3),('4471',.6,2),('4516',3.3,3),
        ('4630',1,2),('4667',2.3,2),('4444',5.4,2),('4482',2.1,2),('4616',2,2),
        ('4627',6.3,12)]
    CARD=73
    assert sum(s[2] for s in SH)==CARD,sum(s[2] for s in SH)
    seg=[(.06,3.72,.3),(3.8,7.66,4.6),(7.72,9.66,8.9),(9.72,12.82,11.2),(12.84,16.5,14.8),(16.58,20.58,19.),(20.62,24.84,23.9),(24.86,29.96,28.6),(29.98,34.96,34.45)]
    T=[(.3,1.35,[('STOP DULU!',190)]),(1.35,4.4,[('KABAR SERU DARI',104),('OMBILLIARD JOGJA',124)]),
       (4.6,5.55,[('LAKEN BARU!',190)]),(5.55,6.85,[('MEJA MAKIN',120),('MULUS',170)]),(6.85,8.75,[('MAIN MAKIN',120),('NYAMAN',170)]),
       (8.9,9.85,[('MAU LATIHAN?',160)]),(9.85,11.05,[('BISA!',210)]),(11.2,12.8,[('MAU SERU-SERUAN',112),('BARENG TEMAN?',130)]),(12.8,14.6,[('BISA BANGET!',170)]),
       (14.8,15.6,[('HAUS?',210)]),(15.6,17.05,[('TENANG, ADA',110),('KOPI',190)]),(17.05,18.8,[('DAN MINUMAN',110),('SEGAR',190)]),
       (19.,20.15,[('MEJANYA',120),('BANYAK',180)]),(20.15,21.3,[('TEMPATNYA',120),('LUAS',180)]),(21.3,23.7,[('SUASANANYA',120),('ASYIK',180)]),
       (23.9,25.65,[('JADI, TUNGGU',120),('APA LAGI?',170)]),(25.65,26.6,[('AJAK TEMANMU',150)]),(26.6,28.4,[('PESAN MEJAMU',130),('SEKARANG!',170)])]
    T=[(round(a*F),round(b*F),big(r)) for a,b,r in T]
    top,_=logo(300,120)
    def wa(d,sh):
        d.text((W/2,700),'PESAN MEJA LEWAT',font=font(ANTON,92),fill=WHITE,anchor='mm'); d.text((W/2,830),'WHATSAPP',font=font(ANTON,150),fill=GOLD,anchor='mm')
        d.rounded_rectangle((70,960,1010,1160),40,fill=GOLD); d.text((W/2,1060),'0813-1312-0813',font=font(ANTON,130),fill=(10,18,40,255),anchor='mm')
    wa=shadow(wa,16,.8); WA0=round(28.45*F)
    end=Image.new('RGB',(W,H),NAVY); gr=Image.new('L',(W,H)); ImageDraw.Draw(gr).ellipse((-200,150,1280,1500),fill=210); end.paste(Image.new('RGB',(W,H),(20,84,196)),(0,0),gr.filter(ImageFilter.GaussianBlur(220)))
    lg,yb=logo(900,360)
    def e2(d,sh):
        d.rounded_rectangle((110,960,970,1140),36,fill=GOLD); d.text((W/2,1050),'YUK, MAIN HARI INI!',font=font(ANTON,108),fill=(10,18,40,255),anchor='mm')
        d.text((W/2,1240),'WA 0813-1312-0813',font=font(ANTON,82),fill=WHITE,anchor='mm')
        d.text((W/2,1345),'Jl. Laksda Adisucipto No. 17',font=font(INTER%'Bold',50),fill=WHITE,anchor='mm'); d.text((W/2,1412),'Demangan, Yogyakarta',font=font(INTER%'Bold',50),fill=WHITE,anchor='mm')
        d.text((W/2,1500),'@ombilliard.jogja',font=font(INTER%'SemiBold',46),fill=GOLD,anchor='mm')
    e2=shadow(e2,12,.5)
    def video():
        i=0; b=0
        for k,(n,ss,L) in enumerate(SH):
            a,z=g(b),g(b+L); b+=L; cnt=z-a
            for j,f in enumerate(frames(n,ss,cnt)):
                t=j/F
                f=zoom(f,1+.13*np.exp(-t*11)+.03*t)          # hentakan zoom di tiap potongan
                if j<2 and k and a/F>23: f=Image.blend(f,Image.new('RGB',(W,H),'white'),.45-.2*j)
                c=f.copy()
                if i>=WA0:
                    c=Image.blend(c,Image.new('RGB',(W,H),NAVY),.62*ease((i-WA0)/8)); u=(i-WA0)/F
                    beat=((i/F-.02)/B)%1; paste(c,wa,1,1000,(1+.25*np.exp(-u*12))*(1+.022*np.exp(-beat*5)))
                else:
                    paste(c,top,1)
                    for s,e,l in T:
                        if s<=i<e: u=(i-s)/F; paste(c,l,min(1,.4+(i-s)*.3),1330,1+.35*np.exp(-u*16)); break
                yield c; i+=1
        s0=i
        while i<DUR*F:
            u=(i-s0)/F; c=zoom(end.copy(),1.0)
            if i-s0<3: c=Image.blend(c,Image.new('RGB',(W,H),'white'),.7-.2*(i-s0))
            beat=((i/F-.02)/B)%1
            paste(c,lg,1,(360+yb)/2,1+.4*np.exp(-u*11)); 
            if u>.25: paste(c,e2,min(1,(u-.25)*8),1050,(1+.2*np.exp(-(u-.25)*12))*(1+.012*np.exp(-beat*5)))
            yield c; i+=1
    ss_musik,vol,thr=0,-5,.03
else:
    X=18   # frame larut antaradegan
    SH=[('4658',2,5.8,1),('4666',.2,5.4,1),('4732',0,3.6,1.25),('4610',2,3.9,1),('4626',0,3.9,1.12),('4746',.1,2.6,1.1),('4748',7.6,3.3,1.1),('4476',0,5.1,1),('4727',.1,6.4,1.1)]
    assert abs(sum(s[2] for s in SH)-DUR)<1e-6,sum(s[2] for s in SH)
    seg=[(.05,3.62,1.6),(3.66,7.7,6.4),(7.74,9.47,12.),(9.5,11.74,15.4),(11.79,14.58,19.2),(14.62,19.4,23.2),(19.43,22.84,29.3),(22.86,26.72,34.7)]
    T=[(1.6,5.5,[('Ada hari yang rasanya',SERIF,66),('panjang sekali.',SERIFI,78)]),(6.4,10.9,[('Kadang, kita cuma butuh tempat',SERIF,62),('untuk berhenti sebentar.',SERIFI,74)]),
       (12.,14.5,[('Secangkir kopi hangat.',SERIFI,78)]),(15.4,18.3,[('Obrolan yang',SERIF,66),('nggak buru-buru.',SERIFI,78)]),(19.2,22.3,[('Dan satu meja,',SERIF,66),('untuk tertawa bersama.',SERIFI,78)]),
       (23.2,24.95,[('Laken kami baru diganti,',SERIF,70)]),(25.05,28.3,[('supaya waktumu di sini',SERIF,66),('terasa lebih nyaman.',SERIFI,78)]),
       (29.3,30.65,[('Nggak harus jago.',SERIF,74)]),(30.7,33.3,[('Yang penting,',SERIF,66),('bareng siapa.',SERIFI,84)])]
    T=[(round(a*F),round(b*F),calm(r)) for a,b,r in T]
    lg,yb=logo(620,430)
    def e2(d,sh):
        d.text((W/2,900),'Kami tunggu,',font=font(SERIF,76),fill=CREAM,anchor='mm'); d.text((W/2,1000),'kapan pun kamu siap.',font=font(SERIFI,84),fill=CREAM,anchor='mm')
        d.line((W/2-90,1100,W/2+90,1100),fill=CREAM,width=3)
        for s,y,z in(('Jl. Laksda Adisucipto No. 17',1180,46),('Demangan, Yogyakarta',1244,46),('WA 0813-1312-0813',1330,50),('@ombilliard.jogja',1410,44)): d.text((W/2,y),s,font=font(INTER%'Medium',z),fill=WHITE,anchor='mm')
    e2=shadow(e2,14,1); black=Image.new('RGB',(W,H))
    def video():
        i=0; tail=[]; st=0
        for k,(n,ss,L,slow) in enumerate(SH):
            a=round(st*F); st+=L; z=round(st*F); cnt=z-a; lastk=k==len(SH)-1; ex=0 if lastk else X; new=[]
            for j,f in enumerate(frames(n,ss,cnt+ex,slow)):
                f=zoom(f,1.01+.05*j/(cnt+ex) if k%2==0 else 1.06-.05*j/(cnt+ex))
                if j>=cnt: new.append(f); continue
                if j<len(tail): f=Image.blend(tail[j],f,ease((j+1)/(X+1)))
                if lastk:
                    f=Image.blend(f,Image.new('RGB',(W,H),(24,15,8)),.74*ease(j/30)); paste(f,lg,ease((j-14)/22)); paste(f,e2,ease((j-34)/24))
                for s,e,l in T:
                    if s<=i<e: paste(f,l,ease((i-s+1)/14)*ease((e-i)/12)); break
                if i<24: f=Image.blend(black,f,ease(i/24))
                if i>DUR*F-22: f=Image.blend(black,f,(DUR*F-1-i)/21)
                yield f; i+=1
            tail=new
    vol=-9
OUT=O+f'undangan-laken-{gaya}-selling.mp4'; TMP=O+f'.{gaya}-bisu.mp4'
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',TMP],stdin=subprocess.PIPE)
n=0
for f in video(): p.stdin.write(f.tobytes()); n+=1
p.stdin.close(); assert p.wait()==0 and n==DUR*F,n
for (a,b,t),(_,_,t2) in zip(seg,seg[1:]): assert t+b-a<t2,(t,b-a,t2)
assert seg[-1][2]+seg[-1][1]-seg[-1][0]<DUR
m=len(seg); fl=f'[1]aresample=48000,asplit={m}'+''.join(f'[a{i}]' for i in range(m))+';'
for i,(a,b,t) in enumerate(seg): fl+=f'[a{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=in:d=0.02,afade=out:st={b-a-.04:.2f}:d=0.04,adelay={int(t*1000)}[b{i}];'
fl+=''.join(f'[b{i}]' for i in range(m))+f'amix={m}:normalize=0,apad=whole_dur=40,loudnorm=I=-15:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo,asplit[v][k];'
fl+=f'[2]aresample=48000,aformat=channel_layouts=stereo,volume={vol}dB[m];[m][k]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=600[d];[v][d]amix=2:normalize=0,apad=whole_dur=40,alimiter=limit=0.84:level=0,afade=out:st=39.2:d=0.8,atrim=0:40[o]'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',TMP,'-i',NARASI,'-i',MUSIK,'-filter_complex',fl,'-map','0:v','-map','[o]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],check=True); os.remove(TMP); print(OUT)
