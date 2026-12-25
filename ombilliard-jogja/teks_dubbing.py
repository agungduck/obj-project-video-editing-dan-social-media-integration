# Memasang teks yang mengikuti dubbing pada video "Laken new".
# Pakai: python3 teks_dubbing.py <video asli> <video ber-dubbing> <hasil.mp4> <salinan-720p.mp4>
import subprocess, sys, tempfile, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src,dub,out,kecil=sys.argv[1:5]
W,H=1080,1920; F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'bahan/font/montserrat-800.woff')
PUTIH,KUNING=(255,255,255),(255,210,46)
# mulai, selesai, baris putih, baris kuning, posisi tengah y ("Saatnya ganti laken" sudah tertulis di video asli)
T=[(3.14,5.75,'Laken barunya','sudah siap dipasang',1400),
(6.95,8.95,'Dikencangkan','satu per satu',1400),(9.0,10.6,'langsung','dengan tangan',1400),
(10.72,12.68,'Setiap sisi','dirapikan',1400),(12.72,14.5,'nggak ada yang','buru-buru',1400),
(14.62,16.16,'Dikerjakan','teliti',1400),(16.22,17.85,'sampai ke','detailnya',1400),
(17.94,19.58,'Supaya mejanya','rata',1400),(19.62,21.6,'dan mainmu','makin nyaman',1400),
(21.94,23.16,'Selamat','liburan!',1400),(23.22,24.7,'Kami tunggu,','ya!',1400),
(26.75,28.6,'Yuk,','main bareng!',1290)]
def gambar(a,b,cy):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for t,s,c,y in((a,64,PUTIH,cy-46),(b,84,KUNING,cy+42)):
        f=ImageFont.truetype(F,s)
        while f.getlength(t)>W-160: s-=2; f=ImageFont.truetype(F,s)
        d.text((W/2,y),t,font=f,fill=c,anchor='mm',stroke_width=3,stroke_fill=(15,15,20))
    al=im.getchannel('A').filter(ImageFilter.GaussianBlur(14)).point(lambda v:min(230,int(v*1.5)))
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(al); sh.alpha_composite(im); return sh
with tempfile.TemporaryDirectory() as d:
    inp=[]; f=''; last='0:v'
    for i,(s,e,a,b,y) in enumerate(T):
        gambar(a,b,y).save(f'{d}/{i}.png'); n=e-s
        inp+=['-loop','1','-framerate','30','-t',f'{n:.3f}','-i',f'{d}/{i}.png']
        out_f='' if i==len(T)-1 else f',fade=out:st={n-.12:.3f}:d=0.12:alpha=1'
        f+=f"[{i+2}:v]format=rgba,fade=in:d=0.15:alpha=1{out_f},setpts=PTS+{s}/TB[t{i}];[{last}][t{i}]overlay=0:0:eof_action=pass[v{i}];"; last=f'v{i}'
    f+=f'[{last}]format=yuv420p,split[A][B];[B]scale=720:1280[C]'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',src,'-i',dub,*inp,'-filter_complex',f,
     '-map','[A]','-map','1:a','-c:v','libx264','-crf','17','-preset','fast','-c:a','copy','-t','28.4667','-movflags','+faststart',out,
     '-map','[C]','-map','1:a','-c:v','libx264','-b:v','1500k','-maxrate','2200k','-bufsize','4M','-preset','fast','-c:a','aac','-b:a','128k','-t','28.4667','-movflags','+faststart',kecil],check=True)
