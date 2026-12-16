import wave,sys,json,subprocess as sp,numpy as np
from pathlib import Path as P
R=P(__file__).resolve().parents[1];T=json.load(open('t.json'));D=T[-1];N=round(48000*D)
y=np.zeros(N)
for j,t in enumerate(T[:-1]):
 u=np.arange(min(N-round(t*48000),19000))/48000
 sig=np.sin(6.283*((91 if j%3==0 else 158)*u+2.2*(1-np.exp(-55*u))))
 sig+=.06*np.random.default_rng(j).normal(size=len(u))
 y[round(t*48000):round(t*48000)+len(u)]+=(.07 if j%3==0 else .028)*sig*np.exp(-17*u)*np.minimum(400*u,1)
with wave.open('efeitos.wav','wb') as w:w.setparams((1,2,48000,0,'NONE',''));w.writeframes((y*32767).astype('<i2').tobytes())
fx=f'[1:a]aresample=48000,highpass=f=75,equalizer=f=3000:t=q:w=1.3:g=1.6,acompressor=threshold=0.15:ratio=2:attack=16:release=150,asplit[vo][k];[2:a]aresample=48000,volume=0.46,afade=in:d=0.3,afade=out:st={D-.9}:d=0.83[m];[m][k]sidechaincompress=threshold=0.018:ratio=5:attack=14:release=220[bed];[vo][bed][3:a]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,apad,atrim=end_sample={N},asetpts=N/SR/TB[a]'
from PIL import Image,ImageOps
extra=[];vid='0:v';vf=''
for i,shot in enumerate(json.load(open('edit_decisions.json'))['cuts']):
 if shot['tipo']=='grafico' and 'class="formula"' in P('film/index.html').read_text().split(f'id="shot{i}"')[1].split('class="clip')[0]:
  t=shot['in_seconds'];e=shot['out_seconds']
  vf+=f"[{vid}]drawbox=x=100:y=738:w=780:h=16:c=0x425468:t=fill:enable='between(t,{t},{e-.005})'[base{i}];"
  vf+=f"color=c=0xffbc56:s=780x16:r=24:d={D}[bar{i}];" 
  vf+=f"[base{i}][bar{i}]overlay=x='100-780*(1-(t-{t})/{e-t})':y=738:enable='between(t,{t},{e-.005})'[chart{i}];"
  vid=f'chart{i}'
  continue
 if shot['tipo']!='foto':continue
 # Faixa panorâmica no espaço entre a marca e o título.
 width=1330 if i%2 else 1210
 pic=ImageOps.fit(Image.open('film/'+shot['asset']+'.jpg').convert('RGB'),(width,658),centering=(.5,.67))
 yy=np.arange(658)
 mask=np.minimum(np.clip(yy/92,0,1),np.clip((657-yy)/186,0,1))
 pic.putalpha(Image.fromarray(np.repeat((mask*255).astype('uint8')[:,None],width,axis=1)))
 path=f'pan{i}.png';pic.save(path);idx=4+len(extra)//2;extra.extend(['-i',path])
 t=shot['in_seconds'];e=shot['out_seconds']
 u=f'(t-{t})/{e-t}'
 if i%2:u='1-'+u
 vf+=f"[{vid}][{idx}:v]overlay=x='-{width-1080}*({u})':y=230:enable='gte(t,{t-.001})*lt(t,{e-.001})'[v{i}];"
 vid=f'v{i}'
vf+=f'[{vid}]ass=texto.ass:fontsdir=fontes,format=yuv420p[outv]'
sp.run(['ffmpeg' ,'-v','error','-n','-threads','2','-i','tela.mp4','-i','voz.wav','-stream_loop','-1','-i',R/'editor2/trilha.wav','-i','efeitos.wav',*extra,'-filter_complex_threads','2','-filter_complex',fx+';'+vf,'-map','[outv]','-map','[a]','-preset','veryfast','-crf','17','-threads','2','-c:v','libx264','-c:a','aac','-b:a','192k','-ac','2','-metadata','comment=Em Pauta V4 • Narração sintética Piper','-movflags','+faststart',sys.argv[1]],check=True)
