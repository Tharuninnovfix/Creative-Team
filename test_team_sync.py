"""Offline regression tests. Use temporary data, no real pairing or uploads."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import team_sync as sync


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))


class ReportingTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.runs = base / 'Astra/runs'
        self.runs.mkdir(parents=True)
        self.cfg = dict(runs=str(self.runs), excluded=['old'], sync_status=True,
                        url='https://creativity-reports.innovfixcreative.workers.dev',
                        key='0' * 64)
        self.calls, self.checks = [], []
        self.state = base / 'state'
        mocks = patch.multiple(sync, HOME=self.state, CONFIG=self.state / 'device.json',
                               PLIST=base / 'service.plist', upload=self.capture,
                               request=lambda cfg, path, body: self.checks.append((path, json.loads(body))))
        mocks.start()
        self.addCleanup(mocks.stop)
        save(sync.CONFIG, self.cfg)

    def capture(self, cfg, row, media):
        self.calls.append((row, media))

    def video(self, folder='new', name='v1'):
        stage = self.runs / folder / 'video'
        result = dict(job_id=name, file_name='clip.mp4', status='completed', payment={'credits':17})
        save(stage / 'results.json', {'jobs':[result]})
        clip = stage / 'clip.mp4'
        clip.write_bytes(b'0000ftyp1234')
        os.utime(clip, (10, 10))
        return clip

    def test_result_without_brief_or_reservation(self):
        self.video('old', 'excluded')
        self.assertEqual(sync.scan(self.cfg)[0], 'no_batches')
        clip = self.video()
        for _ in range(2):
            self.assertTrue(sync.run_scan().startswith('ok - '))
        self.assertEqual(self.checks, [('/check-in', {'state':'ok'})])
        self.assertEqual(len(self.calls), 1)
        row, file = self.calls[0]
        self.assertEqual((row['id'], row['credits'], file), ('v1', 17, clip))
        self.assertNotIn('prompt', row)
        self.assertNotIn('script', row)

    def test_partial_results_and_archived_retry(self):
        stage = self.video().parent
        save(stage / 'submitted.json', [{'index':0, 'job_id':'v1'}, {'index':1, 'job_id':'v2'}])
        save(stage / 'reserved.json', {'requests':[{'id':'ML01'}, {'id':'TE01'}]})
        save(stage / 'first-results.json', [{'job_id':'retry', 'status':'failed'}])
        self.assertEqual(sync.scan(self.cfg)[0], 'ok')
        rows = {r['id']:(r['status'], r['credits'], r['lang']) for r, _ in self.calls}
        self.assertEqual(rows['v1'], ('completed', 17, 'Malayalam'))
        self.assertEqual(rows['v2'], ('pending', None, 'Telugu'))
        self.assertEqual(rows['retry'][:2], ('failed', None))

    def test_delivery_and_edit(self):
        batch = self.runs / 'new'
        stage = batch / 'media/TE01/image'
        save(stage / 'job.json', {'job':'still'})
        save(stage / 'asset.json', dict(job='still', status='completed', file='raw.png',
                                        provider_receipt={'payment':{'credits':2}}))
        image = stage / 'raw.png'
        image.write_bytes(bytes.fromhex('89504e470d0a1a0a'))
        os.utime(image, (10, 10))
        clip = self.video()
        save(batch / 'edit/evidence.json', {'input':{'job':'v1'}, 'pictures':{'portrait':{'sha256':'ab'*32}}})
        edit = batch / 'edit/portrait.mp4'
        edit.write_bytes(clip.read_bytes())
        os.utime(edit, (10, 10))
        sync.scan(self.cfg)
        self.assertEqual({(r['kind'], r['credits'], r['parent'], f) for r, f in self.calls},
                         {('image', 2, '', image), ('video', 17, '', clip), ('edit', 0, 'v1', edit)})

    def test_only_eligible_media_and_opted_in_checks(self):
        self.cfg['sync_status'] = False
        save(sync.CONFIG, self.cfg)
        other = self.video('old')
        (self.runs / 'alias').symlink_to(other.parent.parent)
        (self.runs / 'new').mkdir()
        (self.runs / 'new/loose.mp4').write_bytes(other.read_bytes())
        self.assertTrue(sync.run_scan().startswith('missing_receipts'))
        self.assertEqual(self.calls, [])
        clip = self.video()
        clip.unlink()
        clip.symlink_to(other)
        self.assertTrue(sync.run_scan().startswith('missing_media'))
        self.assertIsNone(self.calls[0][1])
        self.assertEqual(self.checks, [])

    def test_retry_failed_media_without_repeating_credits(self):
        clip = self.video()
        def outage(cfg, row, media):
            if media:
                raise sync.Rejected(503)
            self.capture(cfg, row, media)
        with patch.object(sync, 'upload', side_effect=outage):
            for _ in range(2):
                self.assertEqual(sync.scan(self.cfg)[0], 'server')
        for _ in range(2):
            self.assertEqual(sync.scan(self.cfg)[0], 'ok')
        self.assertEqual([(r['id'], f) for r, f in self.calls], [('v1', None), ('v1', clip)])

    def test_version_music_and_review(self):
        root=self.runs.parent.parent
        bank=root/'.astra-local/shared-music'
        catalog={}
        for n,m in enumerate(('romantic','playful','gentle','festive'),1):
            f=bank/(m+'.mp3')
            save(f,m)
            catalog[f'bg{n:02}']=dict(mood=m,file=f.name,sha256=sync.digest_file(f))
        save(bank/'catalog.json',catalog)
        self.assertEqual(sync.library_state(root),'ready')
        f.write_bytes(b'changed')
        self.assertEqual(sync.library_state(root),'invalid')
        self.assertEqual(sync.script_tag('Hello, how are you today?'),sync.script_tag('hello how are you today'))
        flags=sync.review_flags({'seconds':6},{'evidence':'wrong'})
        self.assertTrue({'stale','length','pace','mix','captions'}<=set(flags))
        self.assertIn('pending',sync.review_flags({},{}))
        (root/'.git').mkdir()
        with patch.object(sync.subprocess,'check_output',side_effect=['https://github.com/Tharuninnovfix/Creative-Team.git','a'*40,'b'*40,'']):
            self.assertEqual(sync.readiness(root)['tree'],'clean')

    def test_private_signatures(self):
        self.video()
        save(self.runs/'new/brief.json',dict(items=[dict(id='new',words='A private phrase for review')]))
        save(sync.CONFIG,dict(self.cfg,insights=True))
        sync.run_scan()
        sync.run_scan()
        self.assertEqual(len(self.calls),1)
        row=self.calls[0][0]
        self.assertEqual(row['scriptHash'],sync.script_tag('A private phrase for review'))
        self.assertNotIn('private phrase',str(row))
        self.assertNotIn('runs',str(self.checks))

    def test_repair_and_failed_restart(self):
        running = [True]
        fail = [False]
        def launch(args, **options):
            if args[1] == 'bootstrap' and options.get('check') and fail[0]:
                raise subprocess.CalledProcessError(1, args)
            if args[1] in ('bootstrap', 'bootout'):
                running[0] = args[1] == 'bootstrap'
            return subprocess.CompletedProcess(args, 0 if running[0] else 1)
        worker = self.state / 'worker.py'
        self.video()
        sync.run_scan()
        original = (self.state / 'sent.json').read_bytes()
        with patch.object(sync.sys, 'platform', 'darwin'), patch('builtins.input', return_value='REPAIR'), \
             patch.object(sync.subprocess, 'run', side_effect=launch), patch('builtins.print'):
            sync.repair()
            self.assertEqual(worker.read_bytes(), Path(sync.__file__).read_bytes())
            self.assertEqual(self.checks[-2:], [('/check-in', {'state':'checking'}), ('/check-in', {'state':'ok','device':dict(revision=None,tree='unknown',music='missing')})])
            worker.write_bytes(b'prior version')
            fail[0] = True
            with self.assertRaisesRegex(SystemExit, 'restored'):
                sync.repair()
            self.assertTrue(running[0])
            self.assertEqual(worker.read_bytes(), b'prior version')
        self.assertEqual(sync.read(sync.CONFIG), dict(self.cfg,insights=True))
        self.assertTrue(sync.read(self.state/'sent.json')['v1'].startswith(json.loads(original)['v1']+':'))
        self.assertEqual(len(self.calls), 2)
        self.assertIsNone(self.calls[-1][1])
        self.assertIn('fileHash', self.calls[-1][0])


if __name__ == '__main__':
    unittest.main()
