import unittest, tempfile, copy
from desk import *
class Desk(unittest.TestCase):
 def setUp(self):
  self.b=new('Demo',{'ta':1},10,'Local test')
  s=self.s=self.b['slots'][0]
  s.update(premise='tell a friend',reply='listen',action='look up',writer='writer',native='இன்னைக்கு என்ன ஆச்சு? சொல்லுங்க.',roman='Innaikku enna aachu? Sollunga.',cta='சொல்லுங்க.',captions=['இன்னைக்கு என்ன ஆச்சு?','சொல்லுங்க.'])
  h=lock(self.b,s)
  s.update(text_review=dict(lock=h,by='A',heard_meaning='tell me about today',register=True,logic=True,claims=True,parity=True,one_action=True,read_aloud=True,seconds=3.5),approval=dict(receipt='mock',approved=True,lock=h))
 def check(self,x):self.assertEqual(status(self.b)[0]['status'],x)
 def test_one_language(self):self.assertEqual(len(status(new('X',{'ta':30},10,'Test'))),30)
 def test_split(self):self.assertEqual(Counter(x['status'] for x in status(get(base/'batches/example.json'))),{'WRITE':30})
 def test_reference(self):self.s['study']='BANK-TA-12';self.check('HOLD_REFERENCE')
 def test_wrong_language(self):self.s['study']='108';self.check('HOLD_REFERENCE')
 def test_missing(self):self.s['native']='';self.check('WRITE')
 def test_review(self):self.s['text_review']['by']='writer';self.check('HOLD_COPY')
 def test_revise(self):self.s['roman']+='!';self.check('TEXT_REVIEW')
 def test_approval(self):self.s['approval']={};self.check('OWNER_TEXT')
 def test_no_order(self):self.check('AWAIT_SEPARATE_PRODUCTION_ORDER')
 def test_caption(self):self.s['captions'].pop();self.check('HOLD_CAPTIONS')
 def test_cta(self):self.s['native']+=' சொல்லுங்க.';self.check('HOLD_CTA')
 def test_read(self):self.s['text_review']['seconds']=11;self.check('HOLD_TIMING')
 def test_duplicate(self):
  self.b['split']['ta']=2;self.b['slots'].append(dict(self.s,id='TA-002'));self.check('HOLD_DUPLICATE')
 def test_media(self):
  with tempfile.TemporaryDirectory() as p:
   f=Path(p)/'fixture.mp4';f.write_bytes(b'only a hash fixture')
   t=self.s['take']=dict(file=str(f),sha256=digest(f.read_bytes()),job='fixture',lock=lock(self.b,self.s))
   self.check('MEDIA_REVIEW')
   self.s['media_review']=dict(take_key=digest(t),by='B',evidence='test',seconds=3.5)
   self.check('HOLD_MEDIA')
   f.write_bytes(b'changed');self.check('HOLD_MASTER')
if __name__=='__main__':unittest.main()
