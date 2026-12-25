# Pakai: python3 gabung_audio_undangan.py <narasi.mp3> <musik.mp3> [nama-hasil.mp4] [volume musik dB, bawaan -7]
import os, subprocess, sys
O=os.path.dirname(os.path.abspath(__file__))+'/hasil/'
hasil=sys.argv[3] if len(sys.argv)>3 else 'undangan-laken-baru.mp4'
vol=float(sys.argv[4]) if len(sys.argv)>4 else -7
# (mulai, selesai) di narasi -> detik di video
seg=[(0,2.78,1.0),(3.35,6.24,4.9),(6.69,8.79,9.0),(9.22,12.06,13.0),(12.45,16.25,19.1),(16.6,19.16,24.3),(19.42,22.95,28.5),(23.25,29.44,32.5)]
n=len(seg); f=f"[1]aresample=48000,asplit={n}"+''.join(f'[a{i}]' for i in range(n))+';'
for i,(a,b,t) in enumerate(seg):
    f+=f"[a{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=in:d=0.02,afade=out:st={b-a-.04:.2f}:d=0.04,adelay={int(t*1000)}[b{i}];"
f+=''.join(f'[b{i}]' for i in range(n))+f"amix={n}:normalize=0,apad=whole_dur=40,loudnorm=I=-15:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo,asplit[v][k];"
f+=f"[2]aresample=48000,aformat=channel_layouts=stereo,volume={vol}dB[m];[m][k]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=600[d];"
f+="[v][d]amix=2:normalize=0,apad=whole_dur=40,alimiter=limit=0.84:level=0,afade=out:st=39.2:d=0.8,atrim=0:40[o]"
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',O+'undangan-laken-baru-bisu.mp4','-i',sys.argv[1],'-i',sys.argv[2],'-filter_complex',f,'-map','0:v','-map','[o]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',O+hasil],check=True)
