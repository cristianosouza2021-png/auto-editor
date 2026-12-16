from pathlib import Path as P
from PIL import Image,ImageFont
from html import escape
import json,sys,shutil,hashlib,re
R=P(__file__).resolve().parent;f=P(sys.argv[1]).resolve();q=json.load(open(f));T=json.load(open('t.json'));shots=q['planos']
if len(T)!=len(shots)+1 or len(q['eixos'])!=3:raise ValueError('Grade incompleta')
P('film').mkdir();P('node_modules').symlink_to(R.parent/'om/node_modules');P('fontes').symlink_to(R.parent/'apresentador/fontes')
for z in ('head.ttf','b.ttf'):shutil.copy('fontes/'+z,'film/'+z)
font=ImageFont.truetype('film/head.ttf',100)
def size(s,lim):return min(lim,int(80600/font.getlength(s)))
H='<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>'+(R/'pauta.css').read_text()+f'</style></head><body><main id="news" data-composition-id="news" data-no-timeline data-width="1080" data-height="1920" data-duration="{T[-1]}" data-start="0">'
cuts=[]
for i,(k,stage,label,title,sub,src,speech) in enumerate(shots):
 a=q['midias'][k];t=T[i];d=T[i+1]-t
 if not re.fullmatch('[a-z0-9_]+',k) or not src.strip():raise ValueError(k)
 pic='<div class="grid"></div>';typ='grafico'
 if 'path' in a:
  p=f.parent/a['path']
  if a.get('aprovado') is not True or hashlib.sha256(p.read_bytes()).hexdigest()!=a['sha256']:raise ValueError('Fonte não validada')
  im=Image.open(p).convert('RGB')
  if a.get('crop'):
   typ='documento'
   im.crop(a['crop']).save('film/'+k+'.jpg',quality=98)
   im.crop(a['detail']).save('film/'+k+'zoom.jpg',quality=99)
   pic+=f'<div class="doc"><img src="{k}.jpg"></div><div class="focus"><img src="{k}zoom.jpg"><div class="marker" style="position:absolute;left:0;bottom:12%;width:100%;height:24%"></div></div>'
  else:
   typ='foto';shutil.copy(p,'film/'+k+'.jpg')
   pic+=f'<img class="photo" style="object-position:{[60,42,78,24][i%4]}% 50%" src="{k}.jpg"><div class="shade"></div>'
 elif 'dots' in a:
  pic+='<div class="plot">'+''.join(f'<i style="animation-delay:{j*.063}s"></i>' for j in range(a['dots']//25))+'</div>'
 else:
  x,y=map(escape,a['formula']);pic+=f'<div class="formula">{x}<small>{y}</small></div>'
 cuts.append(dict(id=f'shot{i}',in_seconds=t,out_seconds=t+d,asset=k if typ!='grafico' else 'graphic',title=title,source=src,tipo=typ))
 pic+=f'<div class="head"><b></b>EM PAUTA<i></i><small>{escape(q["local"])}　/　VOZ SINTÉTICA</small></div>'
 pic+=f'<div class="hero"><div class="label">{escape(label)}</div><div class="title" style="font-size:{size(title,205 if i==0 else 136)}px">{escape(title)}</div><div class="second" style="font-size:{size(sub,154 if i==0 else 122)}px">{escape(sub)}</div></div><div class="credit">{escape(src)}</div>'
 pic+='<div class="datas">'+''.join(f'<div class="{("ativa" if j==stage else "")}">{escape(x)}</div>' for j,x in enumerate(q['eixos']))+'</div>'
 H+=f'<div class="clip panel" id="shot{i}" data-track-index="1" data-start="{t:.6f}" data-duration="{d:.6f}" style="--dur:{d}s">{pic}</div>'
 if i and shots[i-1][1]!=stage:H+=f'<div class="clip band" id="band{i}" data-track-index="4" data-start="{t-.17}" data-duration=".34"></div>'
H+=f'<div class="rule" style="--dur:{T[-1]}s"><div></div></div></main></body></html>'
P('film/index.html').write_text(H)
json.dump(dict(render_runtime='hyperframes',composition_mode='atelier',cuts=cuts),open('edit_decisions.json','w'),ensure_ascii=False)
