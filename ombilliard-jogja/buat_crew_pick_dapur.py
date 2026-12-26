# Crew Pick episode dapur: python3 buat_crew_pick_dapur.py <narasi.mp3> <musik> <mulai musik dtk> <salinan-720p.mp4>
# Klip dari folder Drive "Footage Crew Pick" (bahan/crew/); penutup logo dari video "Laken new".
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,DUR=1080,1920,33.4
R=os.path.dirname(os.path.abspath(__file__)); D=R+'/bahan/'; OUT=R+'/hasil/crew-pick-dapur.mp4'
nar,mus,mss,kecil=sys.argv[1:5]
MONT,KAU=D+'font/montserrat-800.woff',D+'font/kaushan.woff'; PUTIH,KUNING,GARIS=(255,255,255),(255,200,40),(15,15,20)
# klip, mulai (dtk), panjang (dtk)
SH=[('4854',0,1.5),('4843',12,1.5),('4837',1,1.6),('4838',1.5,1.7),('4839',13.5,2.1),('4845',2.5,1.7),('4845',8.6,1.2),('4840',1,1.6),
 ('4843',3.5,1.4),('4844',1,.8),('4850',25.6,.8),('4851',5,1.4),('4851',9.5,1.6),('4851',22.2,1.6),('4853',1,2.4),('4854',.9,2.1),('4855',1.5,3)]
T0=sum(s[2] for s in SH); assert abs(T0-28)<1e-6,T0
SEG=[(.06,26.98,.26),(27.02,30.8,28.3)]
T=[(.25,1.6,'Pernah','penasaran?'),(1.7,4.5,'siapa yang masak camilanmu','pas lagi main?'),(4.65,5.62,'Kenalan','dulu!'),(5.7,8.3,'sama kru dapur','Om Billiard Jogja'),
 (8.45,9.65,'Dicelup','adonan'),(9.7,11.2,'terus dibalur','tepung'),(11.3,12.8,'langsung pakai','tangan'),(12.95,14.04,'Harus','rata!'),(14.08,15.8,'nggak boleh ada yang','kelewat!'),
 (15.98,18.08,'Jamur enoki juga','dapat giliran'),(18.12,20.4,'sampai semua helainya','kebalut'),(20.55,21.65,'Sentuhan','terakhir'),(21.7,22.95,'taburan','bumbu!'),
 (23.05,24.5,'Dan,','jadi deh!'),(24.6,27.6,'Teman paling pas buat','nemenin kamu main'),(29.75,DUR,'Mainnya seru,','perut pun happy!')]
def bayang(im,bl=14,op=1.5):
    al=im.getchannel('A').filter(ImageFilter.GaussianBlur(bl)).point(lambda v:min(230,int(v*op))); sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(al); sh.alpha_composite(im); return sh
def teks(a,b,cy):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for t,s,c,y in((a,62,PUTIH,cy-46),(b,88,KUNING,cy+44)):
        f=ImageFont.truetype(MONT,s)
        while f.getlength(t)>W-170: s-=2; f=ImageFont.truetype(MONT,s)
        d.text((W/2,y),t,font=f,fill=c,anchor='mm',stroke_width=3,stroke_fill=GARIS)
    return bayang(im)
def bingkai():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    l=Image.open(D+'logo.png').convert('RGBA'); l=l.crop(l.getbbox()); l=l.resize((320,round(l.height*320/l.width)),Image.LANCZOS); im.alpha_composite(l,((W-320)//2,70))
    d.text((60,1560),'CREW',font=ImageFont.truetype(MONT,64),fill=PUTIH,anchor='lm'); d.text((150,1622),'Pick',font=ImageFont.truetype(KAU,72),fill=KUNING,anchor='lm')
    d.rectangle((690,1530,695,1650),fill=PUTIH); d.text((715,1558),'Kru Dapur',font=ImageFont.truetype(MONT,50),fill=PUTIH,anchor='lm')
    d.rectangle((715,1594,1000,1598),fill=PUTIH); d.text((715,1628),'Kitchen',font=ImageFont.truetype(MONT,34),fill=PUTIH,anchor='lm')
    return bayang(im,9,1.1)
with tempfile.TemporaryDirectory() as d:
    inp=[]; f=''; n=len(SH)
    for i,(c,s,L) in enumerate(SH):
        inp+=['-ss',str(s),'-t',str(L+.2),'-i',f'{D}crew/{c}.mov']; k=round(L*30)
        z=f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},zoompan=z='1.0+0.05*on/{k}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps=30"
        f+=f'[{i}:v]fps=30,{z},trim=end_frame={k},eq=gamma=1.12:contrast=1.08:saturation=1.16,unsharp=5:5:0.4,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[c{i}];'
    inp+=['-ss','25.2','-i',D+'crew/penutup.mov']; ek=round((DUR-T0)*30)
    f+=f'[{n}:v]fps=30,scale={W}:{H},tpad=stop_mode=clone:stop_duration=6,trim=end_frame={ek},setsar=1,format=yuv420p,setpts=PTS-STARTPTS[c{n}];'+''.join(f'[c{i}]' for i in range(n+1))+f'concat={n+1}:v=1:a=0[z];'
    bingkai().save(d+'/b.png'); inp+=['-loop','1','-framerate','30','-t',str(T0),'-i',d+'/b.png']; f+=f'[z][{n+1}:v]overlay=eof_action=pass[v0];'
    for i,(s,e,a,b) in enumerate(T):
        teks(a,b,1290 if s>T0 else 1370).save(f'{d}/{i}.png'); inp+=['-loop','1','-framerate','30','-t',f'{e-s:.3f}','-i',f'{d}/{i}.png']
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
