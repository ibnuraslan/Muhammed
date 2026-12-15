# zipstream.py URL OUT.mp4 VO.mp3 : stream PNG frames from a remote zip into an H.264 master (1080x1920 60fps) with VO
import sys,struct,zlib,urllib.request,subprocess,time
u,out,vo=sys.argv[1:4]
def get(a,b,tries=6):
    for k in range(tries):
        try:
            r=urllib.request.Request(u,headers={'Range':f'bytes={a}-{b}'}); return urllib.request.urlopen(r,timeout=120).read()
        except Exception as e: print('retry',a,e,flush=True); time.sleep(5*(k+1))
    raise SystemExit('download failed')
h=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':'bytes=0-0'})); size=int(h.headers['Content-Range'].split('/')[1])
t=get(size-70000,size-1); i=t.rfind(b'PK\x05\x06'); n,cs,co=struct.unpack('<HII',t[i+10:i+20])
if co==0xffffffff or n==0xffff:
    j=t.rfind(b'PK\x06\x06'); n,cs,co=struct.unpack('<QQQ',t[j+32:j+56])
cd=get(co,co+cs-1); p=0; E=[]
while p<len(cd) and cd[p:p+4]==b'PK\x01\x02':
    meth,=struct.unpack('<H',cd[p+10:p+12]); csz,usz=struct.unpack('<II',cd[p+20:p+28]); fl,el,cl=struct.unpack('<HHH',cd[p+28:p+34]); lho,=struct.unpack('<I',cd[p+42:p+46])
    name=cd[p+46:p+46+fl].decode(); ex=cd[p+46+fl:p+46+fl+el]
    if 0xffffffff in (csz,usz,lho):
        q=0
        while q<len(ex):
            hid,hs=struct.unpack('<HH',ex[q:q+4]); d=ex[q+4:q+4+hs]
            if hid==1:
                vals=list(struct.unpack('<'+'Q'*(hs//8),d)); 
                if usz==0xffffffff: usz=vals.pop(0)
                if csz==0xffffffff: csz=vals.pop(0)
                if lho==0xffffffff: lho=vals.pop(0)
            q+=4+hs
    if name.lower().endswith('.png'): E.append((name,meth,csz,lho))
    p+=46+fl+el+cl
E.sort(); print('frames',len(E),flush=True)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate','60','-c:v','png','-i','-','-i',vo,'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-af','apad','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
B=40
for s in range(0,len(E),B):
    grp=E[s:s+B]; a=grp[0][3]; b=grp[-1][3]+grp[-1][2]+600
    blob=get(a,b)
    for name,meth,csz,lho in grp:
        o=lho-a; fl,el=struct.unpack('<HH',blob[o+26:o+30]); d=blob[o+30+fl+el:o+30+fl+el+csz]
        ff.stdin.write(d if meth==0 else zlib.decompress(d,-15))
    if s%400==0: print('done',s+len(grp),flush=True)
ff.stdin.close(); print('ffmpeg exit',ff.wait(),flush=True)
