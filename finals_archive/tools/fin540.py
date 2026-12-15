"""fin540.py DIR BED "t:cat:gain:len,..."  -> DIR/<name>_{original_540x960,1K_1080x1920,2K_1440x2560}.mp4 with captions+SFX"""
import sys,json,glob,subprocess,os
S='/tmp/claude-0/s/865554997644/scratchpad'; d=sys.argv[1]; name=os.path.basename(d.rstrip('/'))
bed=sys.argv[2]; cues=[c.split(':') for c in sys.argv[3].split(',') if c]
R={'spill':'splash_small_1','payphone':'phone_ring_1','sword':'whoosh_1','ratchet':'ratchet_2','implode':'creak_1','knife':'knife_2','metal':'creak_2','mosquito':'night_1','truck':'car_pass_1','underwater':'bubbles_2','concert':'crowd_1','steps_concrete':'run_2','buzz_shock':'buzz_shock_2','jet_wind':'wind_1','cabin':'wind_1','door':'creak_1','swamp':'swamp_1','sizzle':'sizzle_1'}
def pick(c):
    if c in R: return sorted(glob.glob(f'{S}/sfx/{R[c]}_*.mp3'))[0]
    f=sorted(glob.glob(f'{S}/sfx/{c}_1_*.mp3')) or sorted(glob.glob(f'{S}/sfx/{c}_*.mp3'))
    return f[0]
w=json.load(open(f'{d}/vo.words.json')); o=[]
for s,e,t in w:
    if t[:1] in '-,' and len(t)>1 and o: o[-1]=[o[-1][0],e,o[-1][2]+t]
    else: o.append([s,e,t])
json.dump(o,open(f'{d}/w2.json','w'))
subprocess.run(f'python3 -I {S}/tools/captions.py {d}/w2.json > {d}/c.ass',shell=True,check=True)
src=f'{d}/src.mp4'
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))
ins=['-i',src]; fl=[]; lab=[]; n=1
if bed!='-':
    ins+=['-stream_loop','-1','-i',pick(bed)]; fl.append(f'[{n}:a]atrim=0:{dur},aformat=sample_rates=48000:channel_layouts=stereo,volume=-24dB,afade=t=in:d=1,afade=t=out:st={dur-1.5}:d=1.5[c{n}]'); lab.append(f'[c{n}]'); n+=1
for t,c,g,l in cues:
    ins+=['-i',pick(c)]; l=float(l)
    fl.append(f'[{n}:a]atrim=0:{l},afade=t=out:st={max(0,l-0.3)}:d=0.3,aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(float(t)*1000)}:all=1[c{n}]'); lab.append(f'[c{n}]'); n+=1
fl.append(f"{"".join(lab)}amix=inputs={len(lab)}:normalize=0[sfx]" if lab else f"anullsrc=r=48000:cl=stereo,atrim=0:{dur}[sfx]")
fl.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=2.5dB,asplit[vo][k]")
fl.append("[sfx][k]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[dk]")
fl.append("[vo][dk]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]")
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fl),'-map','[a]','-t',str(dur),'-c:a','pcm_s16le',f'{d}/mix.wav'],check=True)
for W,H,tag in [(1440,2560,'2K_1440x2560')]:
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-i',f'{d}/mix.wav','-vf',f'scale={W}:{H}:flags=lanczos,ass={d}/c.ass'+(f",drawtext=fontfile=/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf:textfile={d}/credit.txt:fontsize={int(24*W/1080)}:fontcolor=white@0.85:shadowcolor=black@0.6:shadowx=2:shadowy=2:x=(w-tw)/2:y=h-{int(60*H/1920)}-th:enable='between(t,{dur-10:.2f},{dur-5:.2f})'" if os.path.exists(f'{d}/credit.txt') else ''),'-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf',os.environ.get('CRF','16'),'-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',f'{d}/{name}_{tag}.mp4'],check=True)
subprocess.run(f"ffmpeg -v error -y -i {d}/{name}_2K_1440x2560.mp4 -vf 'fps=1/2,scale=180:-1,tile=8x2' -frames:v 1 {d}/chk.png",shell=True)
print(subprocess.run(f"ffmpeg -i {d}/{name}_2K_1440x2560.mp4 -af volumedetect -f null - 2>&1 | grep max_vol; ls -la {d}/*.mp4",shell=True,capture_output=True,text=True).stdout)
