# Jalankan di folder berisi vo.mp3 (narasi) dan mus.mp3 (musik): python3 gabung_audio_laken.py <folder hasil>
import subprocess,sys
H=sys.argv[1]
seg=[(0,2.6,.2),(3.25,6.1,3.4),(6.65,9.6,8.6),(9.98,12.6,14.0),(12.85,15.95,17.0),(16.27,20.0,21.2),(20.39,24.0,25.9),(24.3,27.1,31.3),(27.3,29.28,36.6)]
f=f"[0]aresample=48000,asplit={len(seg)}"+''.join(f'[a{i}]' for i in range(len(seg)))+';'
for i,(a,b,t) in enumerate(seg):
    f+=f"[a{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=in:d=0.02,afade=out:st={b-a-.04}:d=0.04,adelay={int(t*1000)}[b{i}];"
f+=''.join(f'[b{i}]' for i in range(len(seg)))+f"amix={len(seg)}:normalize=0,apad=whole_dur=40,loudnorm=I=-15:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo,asplit[v][k];"
f+="[1]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-23:TP=-3,aresample=48000[m];[m][k]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=400[d];[v][d]amix=2:normalize=0,alimiter=limit=0.84:level=0,afade=out:st=39.3:d=0.7,atrim=0:40[o]"
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i','vo.mp3','-i','mus.mp3','-filter_complex',f,'-map','[o]','mix.wav'],check=True)
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i','mus.mp3','-af','loudnorm=I=-14:TP=-1.5,aresample=48000,apad=whole_dur=40,afade=out:st=39.3:d=0.7,atrim=0:40','mus.wav'],check=True)
for w,o in(('mix.wav','ganti-laken-40detik-suara-lagu.mp4'),('mus.wav','ganti-laken-40detik-lagu-saja.mp4')):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',H+'/ganti-laken-40detik.mp4','-i',w,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',H+'/'+o],check=True)
