# som, brilho, legenda e 1080p da cena da Luma. uso: acabar_luma.py <pasta> <saida.mp4>
import sys,subprocess as sp,numpy as np,wave
pasta,sai=sys.argv[1:3]; sr=48000; N=204; T=N/24; n=int(T*sr); t=np.arange(n)/sr; g=np.random.default_rng(5); FALA=98
def lp(x,fc): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr); return np.fft.irfft(X/(1+(f/fc)**4),len(x))
bp=lambda x,a,b:lp(x,b)-lp(x,a); L=np.zeros(n); R=np.zeros(n)
def som(x,q,pan=.5,to=None):
    i=int(q/24*sr); m=min(len(x),n-i)
    if m>0: L[i:i+m]+=x[:m]*(1-pan)*1.41; R[i:i+m]+=x[:m]*pan*1.41
v=lp(g.normal(size=n),500); v/=abs(v).max(); cala=1-.45*np.clip((t-60/24)/.6,0,1)      # o vento também baixa quando a melodia para
L+=v*.07*(.7+.3*np.sin(t*1.1))*cala; R+=np.roll(v,1300)*.07*(.7+.3*np.cos(t*.9))*cala
for q,f,p in((14,3100,.2),(44,2700,.8)):   # passarinho, só enquanto há música
    u=np.arange(int(.16*sr))/sr; som(np.sin(6.283*(f*u+900*u*u))*np.sin(np.pi*u/.16)**2*.022,q,p); som(np.sin(6.283*(f*1.15*u-700*u*u))*np.sin(np.pi*u/.16)**2*.018,q+5,p)
u=np.arange(int(.2*sr))/sr
for i,q in enumerate((0,12,24,36,48,63)): som(np.sin(6.283*(88-130*u)*u)*np.exp(-u*36)*.20+bp(g.normal(size=len(u)),900,5200)*np.exp(-u*26)*.13*g.uniform(.8,1.15),q,.47+.06*(i%2))
w=np.arange(int(3*sr))/sr
sino=lambda f,a,d=1:a*sum(np.sin(6.283*f*r*w)*np.exp(-w*k*d)*b for r,k,b in((1,1.7,1),(2.0,3.2,.30),(3.01,5,.12)))*np.clip(w/.006,0,1)
MEL=(659.3,784.0,880.0)       # três notas e falta a quarta
for f,q in zip(MEL,(4,20,36)): som(sino(f,.15),q,.5); som(sino(f*2,.035),q+3,.62); som(sino(f/2,.05,.8),q,.45)
for f,q in zip(MEL,(186,193,198)): x=sino(f,.085); x=lp(x,2600); som(x,q,.14)                      # o cristal responde, longe, à esquerda
fv=np.frombuffer(sp.run(['ffmpeg','-v','error','-i','serie/ep01/curta/assets/falta-uma.mp3','-f','f32le','-ac','1','-ar',str(sr),'-'],capture_output=True,check=True).stdout,'f4').astype(float); fv*=.62/np.percentile(abs(fv),99.9)
env=np.zeros(n); i=int(FALA/24*sr); m=min(len(fv),n-i); env[i:i+m]=abs(fv[:m]); env=np.clip(lp(env,4)*9,0,1); dk=1-.55*env; fundo=np.sqrt(np.mean(((L*dk+R*dk)/2)[i:i+m]**2)); L*=dk; R*=dk; print('voz acima do fundo %.1f dB'%(20*np.log10(np.sqrt(np.mean(fv[abs(fv)>.03]**2))/fundo))); som(fv/1.41*2*.7,FALA)
y=np.stack([L,R],1)*np.minimum(1,np.minimum(t/.12,(T-t)/.3))[:,None]; y*=.8/abs(y).max(); a=wave.open(sai+'.wav','wb'); a.setnchannels(2); a.setsampwidth(2); a.setframerate(sr); a.writeframes((y*32767).astype('<i2').tobytes()); a.close()
def leg(x,a,b): return f"drawtext=fontfile=/usr/share/fonts/opentype/inter/Inter-Bold.otf:fontsize=60:fontcolor=white:borderw=4:bordercolor=black@0.75:text='{x}':x=(w-tw)/2:y=h-120:enable='between(n,{a},{b})'"
vf="[0:v]format=gbrp,scale=1920:1080:flags=lanczos,split=2[a][b];[b]curves=all='0/0 0.70/0 1/1',scale=480:270,gblur=sigma=10,scale=1920:1080:flags=bicubic[c];[a][c]blend=all_mode=screen:all_opacity=0.55,unsharp=5:5:0.35,eq=gamma=1.10,vignette=PI/11,"+leg('Ué... parou no meio?',FALA+1,FALA+45)+','+leg('Falta uma nota.',FALA+55,FALA+88)+",format=yuv420p[v]"
sp.run(['ffmpeg','-v','error','-y','-framerate','24','-i',pasta+'/%04d.png','-i',sai+'.wav','-filter_complex',vf,'-map','[v]','-map','1:a','-frames:v',str(N),'-af','loudnorm=I=-15:TP=-3:LRA=9','-ar','48000','-c:v','libx264','-crf','15','-preset','slow','-c:a','aac','-b:a','192k','-movflags','+faststart',sai],check=True)
