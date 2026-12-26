# Video menu kopi: python3 buat_video_kopi.py <narasi.mp3> <musik> <mulai musik dtk> <salinan-720p.mp4>
# Klip dari folder Drive "Mentahan Video" (bahan/kopi/); penutup logo dari video "Laken new".
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,DUR=1080,1920,31
R=os.path.dirname(os.path.abspath(__file__)); D=R+'/bahan/'; OUT=R+'/hasil/video-kopi.mp4'
nar,mus,mss,kecil=sys.argv[1:5]
MONT,PLAY=D+'font/montserrat-800.woff',D+'font/playfair-i.woff'; PUTIH,KREM,GARIS=(255,255,255),(255,214,150),(45,25,12)
# klip, mulai (dtk), panjang (dtk)
SH=[('4732',0,1.5),('4706',.5,1.5),('4659',1.2,2.2),('4663',.3,1.95),('4661',1,2.45),('4666',3,1.9),('4667',.8,3.2),('4721',1.8,1.4),('4722',2.1,1.6),
 ('4702',.5,1.95),('4704',2,1.25),('4725',.8,1.05),('4626',2.1,1.3),('4632',0,1.7),('4727',2.2,1.05)]
T0=sum(s[2] for s in SH); assert abs(T0-26)<1e-6,T0
# Kalimat barista (28.8 dtk ke atas) direkam terpisah lalu disambung di akhir berkas narasi.
SEG=[(.2,11.4,.25),(29,32.2,11.5),(14.7,25.12,14.75),(25.2,28.8,26.4)]
T=[(.3,1.42,'Sebelum','main'),(1.47,2.95,'ngopi dulu,','yuk?'),(3.1,5.65,'Di sini, kopinya','diseduh manual'),(5.7,7.05,'','pelan-pelan'),(7.2,9.65,'Airnya dituang','sedikit demi sedikit'),
 (9.7,11.45,'sampai wanginya','keluar'),(11.55,13.65,'Kata','baristanya sih...'),(13.7,14.72,'','mantap!'),(14.75,16.1,'Lebih suka yang','creamy?'),(16.15,17.6,'Ada','kopi susu dingin'),
 (17.68,19.65,'Mau yang warnanya','cantik begini?'),(19.7,20.8,'','Ada juga!'),(20.88,21.9,'Tinggal','pilih'),(21.95,23.2,'buat nemenin','main'),(23.22,25.9,'atau sekadar','nongkrong bareng'),(27.65,DUR,'Ngopinya santai,','mainnya asyik!')]
def bayang(im,bl=14,op=1.5):
    al=im.getchannel('A').filter(ImageFilter.GaussianBlur(bl)).point(lambda v:min(230,int(v*op))); sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(al); sh.alpha_composite(im); return sh
def teks(a,b,cy):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for t,s,c,y in((a,60,PUTIH,cy-52),(b,122,KREM,cy+48)):
        f=ImageFont.truetype(PLAY if c is KREM else MONT,s)
        while f.getlength(t)>W-170: s-=2; f=ImageFont.truetype(PLAY if c is KREM else MONT,s)
        d.text((W/2,y),t,font=f,fill=c,anchor='mm',stroke_width=3,stroke_fill=GARIS)
    return bayang(im)
def bingkai():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    l=Image.open(D+'logo.png').convert('RGBA'); l=l.crop(l.getbbox()); l=l.resize((320,round(l.height*320/l.width)),Image.LANCZOS); im.alpha_composite(l,((W-320)//2,70))
    return bayang(im,9,1.1)
with tempfile.TemporaryDirectory() as d:
    inp=[]; f=''; n=len(SH)
    for i,(c,s,L) in enumerate(SH):
        inp+=['-ss',str(s),'-t',str(L+.2),'-i',f'{D}kopi/{c}.mov']; k=round(L*30)
        z=f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},zoompan=z='1.0+0.05*on/{k}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps=30"
        f+=f'[{i}:v]fps=30,{z},trim=end_frame={k},eq=gamma=1.06:contrast=1.07:saturation=1.12,colorbalance=rm=.05:bm=-.06:rh=.03:bh=-.04,unsharp=5:5:0.4,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[c{i}];'
    inp+=['-ss','25.2','-i',D+'kopi/penutup.mov']; ek=round((DUR-T0)*30)
    f+=f'[{n}:v]fps=30,scale={W}:{H},tpad=stop_mode=clone:stop_duration=6,trim=end_frame={ek},setsar=1,format=yuv420p,setpts=PTS-STARTPTS[c{n}];'+''.join(f'[c{i}]' for i in range(n+1))+f'concat={n+1}:v=1:a=0[z];'
    bingkai().save(d+'/b.png'); inp+=['-loop','1','-framerate','30','-t',str(T0),'-i',d+'/b.png']; f+=f'[z][{n+1}:v]overlay=eof_action=pass[v0];'
    for i,(s,e,a,b) in enumerate(T):
        teks(a,b,1290 if s>T0 else 1430).save(f'{d}/{i}.png'); inp+=['-loop','1','-framerate','30','-t',f'{e-s:.3f}','-i',f'{d}/{i}.png']
        f+=f'[{n+2+i}:v]format=rgba,fade=in:d=0.12:alpha=1,setpts=PTS+{s}/TB[t{i}];[v{i}][t{i}]overlay=eof_action=pass[v{i+1}];'
    f+=f'[v{len(T)}]format=yuv420p,split[A][B];[B]scale=720:1280[C];'
    a=n+2+len(T); inp+=['-i',nar,'-ss',mss,'-i',mus]; f+=f'[{a}:a]aresample=48000,asplit={len(SEG)}'+''.join(f'[s{i}]' for i in range(len(SEG)))+';'
    for i,(x,y,t) in enumerate(SEG): f+=f'[s{i}]atrim={x}:{y},asetpts=PTS-STARTPTS,afade=in:d=0.02,afade=out:st={y-x-.04:.2f}:d=0.04,adelay={int(t*1000)}[w{i}];'
    f+=''.join(f'[w{i}]' for i in range(len(SEG)))+f'amix={len(SEG)}:normalize=0,apad=whole_dur={DUR},loudnorm=I=-15:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo,asplit[p][q];'
    f+=f'[{a+1}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-22:TP=-3,aresample=48000,apad=whole_dur={DUR}[m];[m][q]sidechaincompress=threshold=0.05:ratio=2.5:attack=60:release=500[r];[p][r]amix=2:normalize=0,alimiter=limit=0.84:level=0,afade=out:st={DUR-.4}:d=0.4,atrim=0:{DUR},asplit[X][Y]'
    c=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-movflags','+faststart']
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*inp,'-filter_complex',f,'-map','[A]','-map','[X]','-c:v','libx264','-crf','19','-preset','fast','-c:a','aac','-b:a','192k',*c,OUT,
      '-map','[C]','-map','[Y]','-c:v','libx264','-b:v','1350k','-maxrate','2000k','-bufsize','4M','-preset','fast','-c:a','aac','-b:a','128k',*c,kecil],check=True)
print(OUT)
