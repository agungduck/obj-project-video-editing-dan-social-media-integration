"""Carousel feed Instagram 4 slide (1080x1350) dari hasil/ombilliard-promo-tanpa-teks.mp4."""
import os, io, subprocess
from PIL import Image, ImageDraw, ImageFont
R=os.path.dirname(os.path.abspath(__file__)); V=R+'/hasil/ombilliard-promo-tanpa-teks.mp4'; O=R+'/hasil/feed/'
os.makedirs(O,exist_ok=True)
W,H,M=1080,1350,80
NAVY=(6,20,58); GOLD=(250,196,50); WHITE=(255,255,255)
font=lambda s,w:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf'%w,s)
def frame(t,y):   # frame video pada detik t, dipotong 4:5 mulai baris y
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',V,'-frames:v','1','-f','image2pipe','-c:v','png','-'],stdout=subprocess.PIPE,check=True).stdout
    return Image.open(io.BytesIO(p)).convert('RGB').crop((0,y,W,y+H))
def slide(n,t,y,lines,sub):
    im=frame(t,y); g=Image.new('L',(1,H))
    for k in range(H): g.putpixel((0,k),int(245*min(1,max(0,(k-600)/380))**1.3))
    im.paste(NAVY,(0,0,W,H),g.resize((W,H))); d=ImageDraw.Draw(im)
    top=1165-len(lines)*98
    for k,(s,c) in enumerate(lines):
        f=font(88,'Black'); assert d.textlength(s,font=f)<=W-2*M,s
        d.text((M,top+k*98),s,font=f,fill=c)
    f=font(38,'Medium'); assert d.textlength(sub,font=f)<=W-2*M,sub
    d.text((M,1185),sub,font=f,fill=WHITE)
    d.text((M,1265),'@ombilliard.jogja',font=font(30,'SemiBold'),fill=GOLD)
    if n<4: d.text((W-M,1265),'Geser →',font=font(30,'SemiBold'),fill=WHITE,anchor='ra')
    im.save(O+f'{n}.jpg',quality=94)
slide(1,7.4,330,[('Bosan nongkrong',WHITE),('gitu-gitu aja?',GOLD)],'Main billiard yuk, di Ombilliard Jogja.')
slide(2,4.0,500,[('Pemula boleh,',WHITE),('jago juga boleh',GOLD)],'Belajar dari nol atau asah skill bareng teman.')
slide(3,12.9,330,[('Sambil ngopi',WHITE),('juga bisa',GOLD)],'Main satu gim, lanjut ngobrol santai.')
frame(16.5,265).save(O+'4.jpg',quality=94)
