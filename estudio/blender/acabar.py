# junta os quadros do bosque: brilho, leve vinheta, 1080p e som sintetizado. uso: acabar.py <pasta> <q0> <q1> <toques> <saida.mp4>
import sys,subprocess as sp,numpy as np,wave
pasta,q0,q1,toq,sai=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),[int(x) for x in sys.argv[4].split(',')],sys.argv[5]
sr=48000; T=(q1-q0+1)/24; n=int(T*sr); t=np.arange(n)/sr; g=np.random.default_rng(3)
def lp(x,fc): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr); return np.fft.irfft(X/(1+(f/fc)**4),len(x))
def bp(x,a,b): return lp(x,b)-lp(x,a)
v=lp(g.normal(size=n),420); v/=abs(v).max(); L=v*.10*(.7+.3*np.sin(t*1.3)); R=np.roll(v,900)*.10*(.7+.3*np.cos(t*1.1))
for f,p,o in((4300,.25,0),(3900,.75,.37)):
    c=np.sin(6.283*f*t)*np.maximum(0,np.sin(6.283*17*t))**3*(np.sin(6.283*.9*(t+o))>.1); c=lp(c,6000)*.016; L+=c*(1-p); R+=c*p
def som(x,q,pan=.5):
    i=int((q-q0)/24*sr)
    if 0<=i<n: m=min(len(x),n-i); L[i:i+m]+=x[:m]*(1-pan)*1.4; R[i:i+m]+=x[:m]*pan*1.4
u=np.arange(int(.16*sr))/sr
for k,q in enumerate(toq): som((np.sin(6.283*(95-160*u)*u)*np.exp(-u*42)*.30+bp(g.normal(size=len(u)),500,3200)*np.exp(-u*38)*.20)*g.uniform(.85,1.1),q,.47+.06*(k%2))
w=np.arange(int(2.4*sr))/sr
def sino(f,a): return a*sum(np.sin(6.283*f*r*w)*np.exp(-w*d)*b for r,d,b in((1,2.2,1),(2.76,4.5,.35),(5.4,8,.15)))
for f,q,a,p in((1318.5,62,.05,.7),(1568,76,.05,.68),(1760,88,.06,.65),(2093,96,.10,.6),(2637,102,.09,.58),(3136,108,.06,.55)): som(sino(f,a),q,p)
for f,a in((196,.05),(246.9,.04),(293.7,.045),(392,.03)):
    e=np.clip((t-1.0)/1.6,0,1)**2; x=a*e*(np.sin(6.283*f*t)+np.sin(6.283*f*1.004*t)); L+=x; R+=x
y=np.stack([L,R],1); fd=np.minimum(1,np.minimum(t/.15,(T-t)/.35))[:,None]; y=y*fd; y*=.7/abs(y).max(); w_=wave.open(sai+'.wav','wb'); w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes((y*32767).astype('<i2').tobytes()); w_.close()
vf="[0:v]format=gbrp,scale=1920:1080:flags=lanczos,split=2[a][b];[b]curves=all='0/0 0.62/0 1/1',scale=480:270,gblur=sigma=9,scale=1920:1080:flags=bicubic[c];[a][c]blend=all_mode=screen:all_opacity=0.75,unsharp=5:5:0.35,vignette=PI/5.5,format=yuv420p[v]"
sp.run(['ffmpeg','-v','error','-y','-framerate','24','-start_number',str(q0),'-i',pasta+'/%04d.png','-i',sai+'.wav','-filter_complex',vf,'-map','[v]','-map','1:a','-frames:v',str(q1-q0+1),'-af','loudnorm=I=-16:TP=-3:LRA=9','-ar','48000','-c:v','libx264','-crf','15','-preset','slow','-c:a','aac','-b:a','192k','-movflags','+faststart',sai],check=True)
