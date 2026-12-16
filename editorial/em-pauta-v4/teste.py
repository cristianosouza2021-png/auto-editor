import unittest,copy
from checar import *
class Regressao(unittest.TestCase):
 def setUp(self):
  self.m=json.loads(P('edit_decisions.json').read_text())
 def test_grade(self):
  self.assertGreater(plano(self.m),0)
  self.assertLessEqual(legenda(P('texto.srt').read_text()),24)
 def test_motor(self):
  self.m['render_runtime']='pillow'
  self.assertRaises(ValueError,plano,self.m)
 def test_provas(self):
  for a in self.m['cuts']:a['tipo']='foto'
  self.assertRaises(ValueError,plano,self.m)
 def test_fonte(self):
  self.m['cuts'][0]['source']=''
  self.assertRaises(ValueError,plano,self.m)
 def test_pausa(self):
  self.m['cuts'][1]['in_seconds']+=.3
  self.assertRaises(ValueError,plano,self.m)
 def test_cards(self):
  self.m['cuts']=[self.m['cuts'][0],self.m['cuts'][-1]]
  self.assertRaisesRegex(ValueError, 'Ritmo',plano,self.m)
 def test_leitura(self):
  self.assertRaises(ValueError,legenda,'1\n00:00:00,000 --> 00:00:00,100\nBreve')
  self.assertRaises(ValueError,legenda,'1\n00:00:00,000 --> 00:00:01,500\nA\nB\nC')
 def test_defasagem(self):
  v={'duration':'52.208333','r_frame_rate':'24/1'}
  self.assertRaisesRegex(ValueError,'Sincronia',sincronismo,v,{'duration':'52.300000'},52.208333)
  sincronismo(v,{'duration':'52.208333'},52.208333)
 def test_legado(self):
  p=R.parent/'drones/edit_decisions.json'
  if not p.exists():self.skipTest('Sem edição anterior')
  self.assertRaises((ValueError,KeyError),plano,json.loads(p.read_text()))
if __name__=='__main__':unittest.main()
