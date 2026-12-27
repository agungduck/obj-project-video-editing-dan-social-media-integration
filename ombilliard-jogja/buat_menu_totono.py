# Video menu Totono (animasi): python3 buat_menu_totono.py <narasi.mp3> <musik> <mulai musik dtk> <salinan-720p.mp4>
# Foto makanan: gambar berlatar transparan dari PDF "Buku Menu" (bahan/menu/ramen-racik.png dan cNNN.png, NNN = nomor gambar pdfimages).
import math, os, random, subprocess, sys, tempfile
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS,T0,DUR=1080,1920,30,33.2,38.2
R=os.path.dirname(os.path.abspath(__file__)); D=R+'/bahan/'; OUT=R+'/hasil/menu-totono.mp4'
F=lambda n,s:ImageFont.truetype(f'{D}font/{n}.woff',s)
MERAH,KREM,HITAM,EMAS,PUTIH=(174,16,11),(247,243,232),(45,42,40),(255,205,90),(255,255,255)
# tema: latar, garis pola, lingkaran, judul, papan nama, teks papan
TEMA={'awal':(KREM,(226,216,196),(240,178,72),HITAM,MERAH,PUTIH),'krem':(KREM,(226,216,196),MERAH,HITAM,MERAH,PUTIH),'merah':(MERAH,(192,44,36),KREM,KREM,KREM,MERAH),
 'emas':((240,178,72),(228,160,52),KREM,HITAM,MERAH,PUTIH),'hijau':((92,122,70),(108,138,86),KREM,KREM,KREM,(60,86,42)),'biru':((38,84,110),(52,100,128),KREM,KREM,EMAS,HITAM)}
# mulai, tema, judul
BAB=[(0,'merah',''),(1.78,'awal',''),(6.0,'merah','Yang mau kenyang'),(12.26,'krem','Mau ngemil bareng?'),(16.98,'emas','Yang manis'),(20.32,'hijau','Minumnya'),(25.6,'biru','Mau yang segar?'),(31.28,'krem','')]
# mulai, selesai, gambar, x, y, lebar maks, tinggi maks, arah masuk (derajat)
def tiga(a,b,n): return [(a+.1*i,b,c,[270,810,540][i],[760,760,1060][i],470,440,[180,0,90][i]) for i,c in enumerate(n)]
S=[(.05,1.78,'racik',540,900,900,760,90)]+[(1.83,6.0,'003',540,880,470,470,90)]+[(2.2+.12*i,6.0,c,x,y,w,h,a) for i,(c,x,y,w,h,a) in enumerate([('019',210,560,330,330,200),('083',860,560,360,340,340),('143',200,1170,300,300,160),('129',880,1170,330,310,20)])]
S+=tiga(6.03,7.44,['019','037','racik'])+[(7.47,9.05,'019',540,880,800,740,0),(9.07,10.38,'037',540,880,790,740,180),(10.41,12.26,'racik',540,880,900,740,90)]
S+=tiga(12.3,13.68,['069','107','083'])+[(13.71,14.65,'069',540,880,800,740,0),(14.67,15.5,'083',540,880,900,740,180),(15.53,16.98,'107',540,880,830,740,90)]
S+=[(17.03,20.32,'089',540,880,620,640,90)]
S+=[(20.36+.08*i,21.44,c,[290,790][i%2],[680,1090][i//2],380,390,[180,0][i%2]) for i,c in enumerate(['147','143','129','133'])]
S+=[(21.47,22.08,'147',540,880,680,740,0),(22.1,23.04,'143',540,880,660,740,180),(23.06,24.36,'129',540,880,640,770,0),(24.38,25.6,'133',540,880,640,770,90)]
S+=[(25.64,27.1,'151',340,900,400,680,180),(25.74,27.1,'159',740,900,400,680,0),(27.13,28.38,'151',540,880,560,800,0),(28.4,31.28,'159',540,880,560,800,180)]
G=['019','037','racik','143','089','147','069','083','159']
S+=[(31.32+.06*i,T0,c,[210,540,870][i%3],[500,785,1070][i//3],290,245,[180,90,0][i%3]) for i,c in enumerate(G)]
# papan nama / teks: mulai, selesai, atas, bawah
N=[(.12,1.78,'Laper','pas lagi main?'),(1.86,3.86,'Tenang, ada','Totono'),(3.9,6.0,'kafe di','Om Billiard Jogja'),(7.5,9.05,'','Chicken Karaage BBQ'),(9.12,10.38,'','Katsu Curry Rice'),(10.46,12.26,'','Ramen Racik Totono'),
 (13.76,14.65,'','French Fries'),(14.72,15.5,'','Mix Snack'),(15.58,16.98,'','Tahu Cabe Garam'),(18.15,20.32,'Sweet Potato','Crème Brûlée'),(21.52,22.08,'','Comet'),(22.14,23.04,'','Taro Latte'),(23.1,24.36,'','Osaka Palm Sugar'),(24.55,25.6,'','Vallate'),
 (27.18,28.38,'','Yuzu Momo Cha'),(28.5,31.28,'Soda lemon','Ale'),(31.38,T0,'Kamu mau pesan','yang mana dulu?')]
SEG=[(.06,33.24,.1),(33.29,36.8,33.8)]
def back(t): t=min(1,max(0,t))-1; return 1+2.4*t**3+1.4*t*t
def halus(t): t=min(1,max(0,t)); return t*t*(3-2*t)
@lru_cache(None)
def latar(n):
    bg,g,*_=TEMA[n]; im=Image.new('RGB',(W+240,H+240),bg); d=ImageDraw.Draw(im); r=120
    for j,y in enumerate(range(0,H+500,60)):
        for x in range(-240 if j%2 else -120,W+400,240):
            d.ellipse((x-r,y-r,x+r,y+r),fill=bg)
            for q in(118,88,58,28): d.ellipse((x-q,y-q,x+q,y+q),outline=g,width=5)
    return im
@lru_cache(None)
def foto(c,w,h):
    im=Image.open(f'{D}menu/{"ramen-racik" if c=="racik" else "c"+c}.png').convert('RGBA'); s=min(w/im.width,h/im.height); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    a=im.getchannel('A'); im=im.filter(ImageFilter.UnsharpMask(2,70,2)); im.putalpha(a)
    P=60; o=Image.new('RGBA',(im.width+2*P,im.height+2*P),(0,0,0,0)); m=Image.new('L',o.size); m.paste(a.point(lambda v:v*95//255),(P,P+24)); o.putalpha(m.filter(ImageFilter.GaussianBlur(18))); o.alpha_composite(im,(P,P)); return o
@lru_cache(None)
def logo(n,w):
    im=Image.open(D+'logo.png' if n=='om' else D+'menu/c003.png').convert('RGBA'); im=im.crop(im.getbbox()); return im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
@lru_cache(None)
def judul(t,n):
    im=Image.new('RGBA',(W,200),(0,0,0,0)); s=118
    while F('kaushan',s).getlength(t)>W-120: s-=2
    ImageDraw.Draw(im).text((W/2,100),t,font=F('kaushan',s),fill=TEMA[n][3],anchor='mm'); return im
@lru_cache(None)
def papan(a,b,n):
    *_,p,t=TEMA[n]; s=84
    while F('montserrat-800',s).getlength(b)>W-230: s-=2
    f,g=F('montserrat-800',s),F('kaushan',70); w=int(max(f.getlength(b),g.getlength(a) if a else 0))+110; h=250 if a else 160
    im=Image.new('RGBA',(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((20,28,w+20,h+28),34,fill=(0,0,0,70)); im=im.filter(ImageFilter.GaussianBlur(6)); d=ImageDraw.Draw(im); d.rounded_rectangle((20,14,w+20,h+14),34,fill=p)
    if a: d.text((w/2+20,74),a,font=g,fill=t,anchor='mm')
    d.text((w/2+20,h+14-82),b,font=f,fill=t,anchor='mm'); return im
random.seed(4); KEL=[(random.random()*W,random.random()*H,random.uniform(60,130),random.uniform(9,17),random.random()*6) for _ in range(16)]
def taruh(im,s,x,y,sc=1,rot=0,al=1):
    if sc<.02: return
    if sc!=1: s=s.resize((max(1,round(s.width*sc)),max(1,round(s.height*sc))),Image.BILINEAR)
    if rot: s=s.rotate(rot,Image.BICUBIC,expand=True)
    if al<1: s=s.copy(); s.putalpha(s.getchannel('A').point(lambda v:int(v*al)))
    im.paste(s,(round(x-s.width/2),round(y-s.height/2)),s)
def dasar(n,t):
    o=round(t*22)%120; im=latar(n).crop((o,o,o+W,o+H)); d=ImageDraw.Draw(im); r=430+8*math.sin(t*3); d.ellipse((540-r,880-r,540+r,880+r),fill=TEMA[n][2]); return im
def bingkai(i):
    t=i/FPS; k=max(j for j,b in enumerate(BAB) if b[0]<=t+1e-6); b0,n,jd=BAB[k]; im=dasar(n,t); u=(t-b0)/.35
    if k and u<1:
        m=Image.new('L',(W//4,H//4)); r=halus(u)*290; ImageDraw.Draw(m).ellipse((135-r,220-r,135+r,220+r),fill=255); im=Image.composite(im,dasar(BAB[k-1][1],t),m.resize((W,H),Image.BILINEAR))
    d=ImageDraw.Draw(im,'RGBA')
    for x,y,v,z,p in KEL:
        yy=(y+v*t)%(H+60)-30; xx=x+40*math.sin(t*1.3+p); q=abs(math.sin(t*2+p))*.6+.4; d.ellipse((xx-z,yy-z*q*.6,xx+z,yy+z*q*.6),fill=(255,183,197,210))
    for a,e,c,x,y,w,h,ar in S:
        if a<=t<e:
            v=back((t-a)/.38); x0=x+math.cos(math.radians(ar))*900*(1-v); y0=y+math.sin(math.radians(ar))*900*(1-v)+9*math.sin((t-a)*3.4); out=halus((t-e+.12)/.12)
            taruh(im,foto(c,w,h),x0,y0,(.96+.05*min(1,(t-a)/2))*(1-.35*out),(1-v)*18+2.2*math.sin((t-a)*2.2),1-out)
    if jd: taruh(im,judul(jd,n),W/2,345+(1-back((t-b0-.1)/.35))*-120,1,0,halus((t-b0-.1)/.2))
    for a,e,x,y in N:
        if a<=t<e: taruh(im,papan(x,y,n),W/2,1435,.6+.4*back((t-a)/.25),0,halus((t-a)/.12))
    o=logo('om',300); d=ImageDraw.Draw(im,'RGBA'); d.rounded_rectangle((W/2-300,62,W/2+300,232),50,fill=(255,255,255,235)); taruh(im,o,W/2-95,147); taruh(im,logo('to',140),W/2+200,147); return im
def potong(a):
    p,i,j=a; q=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-c:v','libx264','-threads','1','-crf','12','-preset','ultrafast',p],stdin=subprocess.PIPE)
    for f in range(i,j): q.stdin.write(bingkai(f).tobytes())
    q.stdin.close(); assert q.wait()==0; return p
def akhir():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for t,s,c,y in(('Main seru,',62,PUTIH,1244),('makan pun puas!',88,EMAS,1334)): d.text((W/2,y),t,font=F('montserrat-800',s),fill=c,anchor='mm',stroke_width=3,stroke_fill=(15,15,20))
    return im
if __name__=='__main__':
    if sys.argv[1]=='cek':
        L=[float(x) for x in sys.argv[3:]]; s=Image.new('RGB',(270*6,480*-(-len(L)//6)))
        for k,x in enumerate(L): s.paste(bingkai(round(x*FPS)).resize((270,480)),(k%6*270,k//6*480))
        s.save(sys.argv[2]); sys.exit()
    nar,mus,mss,kecil=sys.argv[1:5]; n=round(T0*FPS); K=os.cpu_count()
    with tempfile.TemporaryDirectory() as d, Pool(K) as P:
        ps=P.map(potong,[(f'{d}/{k:02d}.mp4',n*k//(K*2),n*(k+1)//(K*2)) for k in range(K*2)],1); open(d+'/l.txt','w').write(''.join(f"file '{p}'\n" for p in ps)); akhir().save(d+'/e.png'); ek=round((DUR-T0)*FPS)
        f=f'[0:v]setsar=1,setpts=PTS-STARTPTS[a];[1:v]fps={FPS},scale={W}:{H},tpad=stop_mode=clone:stop_duration=6,trim=end_frame={ek},setsar=1,format=yuv420p,setpts=PTS-STARTPTS[b];[a][b]concat=2:v=1:a=0[z];[2:v]format=rgba,fade=in:d=0.15:alpha=1,setpts=PTS+35.2/TB[e];[z][e]overlay=eof_action=pass,format=yuv420p,split[A][B];[B]scale=720:1280[C];[3:a]aresample=48000,asplit={len(SEG)}'+''.join(f'[s{i}]' for i in range(len(SEG)))+';'
        for i,(x,y,t) in enumerate(SEG): f+=f'[s{i}]atrim={x}:{y},asetpts=PTS-STARTPTS,afade=in:d=0.02,afade=out:st={y-x-.04:.2f}:d=0.04,adelay={int(t*1000)}[w{i}];'
        f+=''.join(f'[w{i}]' for i in range(len(SEG)))+f'amix={len(SEG)}:normalize=0,apad=whole_dur={DUR},loudnorm=I=-15:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo,asplit[p][q];[4:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-22:TP=-3,aresample=48000,apad=whole_dur={DUR}[m];[m][q]sidechaincompress=threshold=0.05:ratio=2.5:attack=60:release=500[r];[p][r]amix=2:normalize=0,alimiter=limit=0.84:level=0,afade=out:st={DUR-.4}:d=0.4,atrim=0:{DUR},asplit[X][Y]'
        c=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-movflags','+faststart']
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',d+'/l.txt','-ss','25.2','-i',D+'menu/penutup.mov','-loop','1','-framerate',str(FPS),'-t',str(DUR-35.2),'-i',d+'/e.png','-i',nar,'-ss',mss,'-i',mus,'-filter_complex',f,'-map','[A]','-map','[X]','-c:v','libx264','-crf','19','-preset','fast','-c:a','aac','-b:a','192k',*c,OUT,'-map','[C]','-map','[Y]','-c:v','libx264','-b:v','1250k','-maxrate','1800k','-bufsize','4M','-preset','fast','-c:a','aac','-b:a','128k',*c,kecil],check=True)
    print(OUT)
