from pathlib import Path
from unittest.mock import patch
import tempfile,os,hashlib,unittest
import drive,ratio
class DriveTest(unittest.TestCase):
 def test_copy_and_retry(self):
  with tempfile.TemporaryDirectory() as td:
   base=Path(td);files=[];data={};created=[]
   for i,k in enumerate(('9x16','1x1','16x9')):
    f=base/k/('TEST_'+str(i)+'.mp4');f.parent.mkdir();f.write_bytes(bytes([i])*128)
    data[k]=f;files.append(dict(file=str(f.relative_to(base)),sha256=ratio.digest(f)))
   job=dict(language='Tamil',approval=dict(action='approve_and_submit',qc_clear=True),destination='https://drive.google.com/drive/folders/testonly',verified=files)
   ratio.save(base/'verified.json',dict(approval=job['approval'],files=files))
   folder={'mimeType':'application/vnd.google-apps.folder','capabilities':dict(canAddChildren=True)}
   def fake(url,body=None,ctype=None):
    if '/testonly?' in url:return folder
    if '?q=' in url:
     q=drive.urllib.parse.parse_qs(drive.urllib.parse.urlsplit(url).query)['q'][0]
     name=q.split("name='")[1].split("'")[0]
     if name=='Tamil':
      self.assertIn("'testonly' in parents",q)
      return dict(files=[dict(folder,id='Tamil')])
     if name in data:
      self.assertIn("'Tamil' in parents",q)
      return dict(files=[dict(folder,id=name)])
     return dict(files=[dict(id=name)] if name in created else [])
    if '/upload/' in url:
     name=next(f.name for f in data.values() if f.name.encode() in body)
     created.append(name);return dict(id=name)
    name=url.split('?')[0].split('/')[-1]
    parent=next(k for k,f in data.items() if f.name==name)
    return dict(id=name,name=name,parents=[parent],md5Checksum=hashlib.md5(data[parent].read_bytes()).hexdigest())
   with patch.dict(os.environ,{'ASTRA_DRIVE_ACCESS_TOKEN':'TEST_ONLY'}),patch.object(drive,'request',fake):
    self.assertTrue(drive.transfer(base,job))
    self.assertTrue(drive.transfer(base,job));self.assertEqual(len(created),3)
    data['9x16'].write_bytes(b'modified')
    with self.assertRaises(ValueError):drive.transfer(base,job)
if __name__=='__main__':unittest.main()
