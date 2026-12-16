import json,sys,subprocess as sp,re
from pathlib import Path as P
R=P(__file__).resolve().parent
cfg=json.load(open(R/'padrao.json'))
def exigir(ok,msg):
 if not ok:raise ValueError(msg)
def plano(data):
 exigir(data.get('render_runtime')==cfg['motor'] and bool(data.get('cuts')),'Composição ausente')
 c=data['cuts'];dur=c[-1]['out_seconds']
 exigir(data['render_runtime']==cfg['motor'] and data.get('composition_mode')=='atelier','Motor incorreto')
 exigir(len(c)*60/dur>=cfg['min_planos_por_minuto'],'Ritmo baixo')
 exigir({x['tipo'] for x in c}>={'foto','documento'},'Falta fotografia ou documento')
 exigir(len({x['source'] for x in c})>=cfg['min_fontes_distintas'] and all(x['source'].strip() for x in c),'Créditos')
 exigir(sum(x['tipo']=='documento' for x in c)>=cfg['min_blocos_documentais'],'Falta prova')
 t=0
 for x in c:
  exigir(abs(x['in_seconds']-t)<.002 and 0<x['out_seconds']-t<=cfg['max_plano_s'],'Lacuna ou duração')
  t=x['out_seconds']
 return dur
def legenda(s):
 def secs(t):
  h,m,z,l=map(int,re.findall(r'\d+',t));return h*3600+m*60+z+l/1000
 last=0;rates=[]
 for block in s.strip().split('\n\n'):
  n,t,*lines=block.splitlines();a,b=map(secs,t.split(' --> '))
  exigir(a>=last and cfg['min_legenda_s']<=b-a<=cfg['max_legenda_s'],'Tempo da legenda '+n)
  exigir(0<len(lines)<=cfg['max_linhas'],'Linhas')
  rates.append(len(' '.join(lines))/(b-a));last=b
 exigir(max(rates)<=cfg['max_caracteres_s'],'Leitura rápida')
 return max(rates)
def sincronismo(v,a,dur):
 exigir(v['r_frame_rate']=='24/1' and abs(float(v['duration'])-dur)<.045 and abs(float(v['duration'])-float(a['duration']))<cfg['max_defasagem_s'],'Sincronia')
def revisar(movie):
 dur=plano(json.load(open('edit_decisions.json')))
 exigir(json.load(open('tela.mp4.json'))['final_review_status']=='pass','OpenMontage')
 exigir(len(list(P('.').glob('cut*.wav')))==len(json.load(open('t.json')))-1,'Auto-Editor')
 html=P('film/index.html').read_text()
 exigir('class="focus"' in html and 'class="datas"' in html and 'VOZ SINTÉTICA' in html,'Template incompleto')
 cps=legenda(P('texto.srt').read_text())
 sp.run(['python',R.parent/'v3/quality.py',movie],check=True)
 qa=json.load(open('qa.json'));v=qa['video'];a=qa['audio']
 sincronismo(v,a,dur)
 log=sp.run(['ffmpeg','-nostats','-threads','2','-i',movie,'-vf','scale=270:480,blackdetect=d=0.15:pix_th=0.05,freezedetect=n=-55dB:d=2','-af','ebur128=peak=true','-f','null','-'],stderr=sp.PIPE,check=True).stderr.decode()
 P('av.log').write_text(log)
 lu=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',log)[-1]);peak=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',log)[-1])
 exigir(cfg['lufs_min']<=lu<=cfg['lufs_max'] and peak<=cfg['pico_max'],'Mixagem')
 exigir('black_start:' not in log and 'freeze_start:' not in log,'Preto ou quadro congelado')
 result=dict(lufs=lu,pico=peak,cps=round(cps,2),tempo=dur,quadros=v['nb_frames'],legendas=qa['legendas'])
 print(result);P('relatorio.json').write_text(json.dumps(result))
if __name__=='__main__':revisar(sys.argv[1])
