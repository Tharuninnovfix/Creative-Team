import unittest, tempfile, json, hashlib
from pathlib import Path
import server,ratio,drive
class ApprovalTest(unittest.TestCase):
 def test_flow(self):
  with tempfile.TemporaryDirectory() as td:
   server.RUNS=Path(td)
   server.BATCH=root=Path(td)/'demo';root.mkdir()
   source=root/'master.mp4'
   ratio.ff('-f','lavfi','-i','testsrc2=s=1080x1920:r=24:d=7.25','-f','lavfi','-i','sine=frequency=220:sample_rate=48000:duration=7.25','-c:v','libx264','-preset','ultrafast','-threads','3','-c:a','aac',source)
   sha=ratio.digest(source)
   x=dict(id='KN01',version='abc',master=source.name,hash=sha,report='qc.json',gate='Native check',stem='TEST_001_WEEK_51',seconds=7.25)
   checks='seen heard clean_ending full_script_reviewed lip_sync brand_ok two_framings all_captions_visible continuous_voice no_extra_speech immediate_hook'.split()
   q=dict(id=x['id'],version=x['version'],mix_hash=sha,decision='hold',pronunciation_ok=None,**dict.fromkeys(checks,True))
   ratio.save(root/'review.json',dict(items=[x]))
   ratio.save(root/'qc.json',dict(agent=dict(role='astra_final_qc'),reviews=[q]))
   req=dict(action='approve_and_submit',items=[dict(id=x['id'],hash=sha)])
   with self.assertRaises(ValueError):server.apply(req)
   req['items'][0]['native']=True
   req['items'][0]['hash']='changed'
   with self.assertRaises(ValueError):server.apply(req)
   req['items'][0]['hash']=sha
   self.assertFalse((root/'delivery').exists())
   jobs=server.apply(req)
   with self.assertRaises(ValueError):server.apply(req)
   server.process(jobs)
   state=server.listing()['items'][0]
   self.assertEqual(state['status'],'Folder needed',state)
   target=root/'delivery'/x['id']/sha
   files=json.loads((target/'verified.json').read_text())['files']
   self.assertEqual([f['frames'] for f in files],[174]*3)
   self.assertEqual(len(set(f['audio'] for f in files)),1)
   self.assertEqual(files[0]['sha256'],sha)
   self.assertEqual(len(list(target.glob('*/*.mp4'))),3)
   print('Verified three canvases, identical audio and 174 frames each')
   rows=[dict(x,id='X%03d'%i,gate='Hold') for i in range(100)]
   ratio.save(root/'review.json',dict(items=rows))
   self.assertEqual(len(server.listing()['items']),100)
   with self.assertRaises(ValueError):server.apply(dict(action='approve_and_submit',items=[dict(id='X000',hash=sha)]))
   server.apply(dict(action='rework',items=[dict(id='X001',hash=sha)],note='Edit the gap'))
   self.assertEqual(server.listing()['items'][1]['status'],'Rework requested')
if __name__=='__main__':unittest.main()
