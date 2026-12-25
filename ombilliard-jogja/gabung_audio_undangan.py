# Pakai: python3 gabung_audio_undangan.py <narasi.mp3> <musik.mp3>
import os, subprocess, sys
O=os.path.dirname(os.path.abspath(__file__))+'/hasil/'
# (mulai, selesai) di narasi -> detik di video
seg=[(0,2.4,1.0),(2.62,5.6,4.5),(5.8,7.95,8.4),(8.12,11.05,12.6),(11.18,13.6,17.0),(13.72,17.15,20.6),(17.26,19.8,25.3),(19.94,22.0,29.7),(22.1,26.88,33.0)]
n=len(seg); f=f"[1]aresample=48000,asplit={n}"+''.join(f'[a{i}]' for i in range(n))+';'
for i,(a,b,t) in enumerate(seg):
    f+=f"[a{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=in:d=0.02,afade=out:st={b-a-.04:.2f}:d=0.04,adelay={int(t*1000)}[b{i}];"
f+=''.join(f'[b{i}]' for i in range(n))+f"amix={n}:normalize=0,apad=whole_dur=40,loudnorm=I=-15:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo,asplit[v][k];"
f+="[2]aresample=48000,aformat=channel_layouts=stereo,volume=-7dB[m];[m][k]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=600[d];"
f+="[v][d]amix=2:normalize=0,apad=whole_dur=40,alimiter=limit=0.84:level=0,afade=out:st=39.2:d=0.8,atrim=0:40[o]"
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',O+'undangan-laken-baru-bisu.mp4','-i',sys.argv[1],'-i',sys.argv[2],'-filter_complex',f,'-map','0:v','-map','[o]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',O+'undangan-laken-baru.mp4'],check=True)
