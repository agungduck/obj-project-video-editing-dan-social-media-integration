# Menambah dubbing ke video yang sudah jadi; musik aslinya dipertahankan dengan volume lebih kecil.
# Pakai: python3 tambah_dubbing.py <video> <narasi.mp3> <hasil.mp4> <volume musik dB> "mulai-selesai@detik,..."
import subprocess, sys
vid,nar,out,vol,s=sys.argv[1:6]
seg=[(*map(float,x.split('@')[0].split('-')),float(x.split('@')[1])) for x in s.split(',')]
dur=float(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration','-of','csv=p=0',vid],capture_output=True,text=True,check=True).stdout.strip(' ,\n'))
for i,(a,b,t) in enumerate(seg): assert t+b-a<=(seg[i+1][2] if i+1<len(seg) else dur),(i,t+b-a)
m=len(seg); f=f'[1:a]aresample=48000,asplit={m}'+''.join(f'[a{i}]' for i in range(m))+';'
for i,(a,b,t) in enumerate(seg): f+=f'[a{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=in:d=0.02,afade=out:st={b-a-.04:.2f}:d=0.04,adelay={int(t*1000)}[b{i}];'
f+=''.join(f'[b{i}]' for i in range(m))+f'amix={m}:normalize=0,apad=whole_dur={dur},loudnorm=I=-15:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo,asplit[v][k];'
f+=f'[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol}dB,apad=whole_dur={dur}[m];[m][k]sidechaincompress=threshold=0.05:ratio=2:attack=80:release=700[d];'
f+=f'[v][d]amix=2:normalize=0,alimiter=limit=0.84:level=0,atrim=0:{dur}[o]'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',vid,'-i',nar,'-filter_complex',f,'-map','0:v','-map','[o]','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
