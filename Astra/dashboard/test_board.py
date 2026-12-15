"""Exercise the actual review actions with isolated storage and no live transfers."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import board
import ratio
import server

URL = 'https://drive.google.com/drive/folders/testonly'


def submission():
    data = board.listing()
    choices = [{k: x[k] for k in ('id', 'hash', 'decision')} for x in data['items']]
    return dict(action='submit', revision=data['revision'], items=choices, destination=URL)


class BoardTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        for module, key, value in [(board, 'ROOT', self.path), (board, 'STORAGE', self.path),
                                   (board, 'ARCHIVE', True), (server, 'RUNS', self.path),
                                   (server, 'BATCH', self.path / 'demo')]:
            field = patch.object(module, key, value)
            field.start()
            self.addCleanup(field.stop)

    def test_private_collection(self):
        board.configure(board.ARCHIVE_NAME)
        original = board.listing()
        self.assertEqual(len(original['items']), 35)
        self.assertEqual(sum(x['uploads'] for x in board.history()['catalog']), 105)
        item = original['items'][0]
        vote = dict(id=item['id'], hash=item['hash'], decision='reject', revision=0, action='vote')
        with self.assertRaises(ValueError):
            board.save(dict(vote, hash='wrong'))
        board.save(vote)
        with self.assertRaises(ValueError):
            board.save(vote)
        self.assertEqual(board.listing()['items'][0]['decision'], 'reject')
        with patch.object(board, 'source'), patch.object(server, 'apply') as apply:
            with self.assertRaises(ValueError):
                board.save(dict(submission(), destination='https://example.com'))
            board.save(submission())
            apply.assert_not_called()
        job = board.read(next((board.STORAGE / 'requests').glob('*.json')))
        self.assertNotIn(item['id'], {x['id'] for x in job['accepted']})

    def test_current_batch(self):
        batch = server.BATCH
        batch.mkdir()
        master = batch / 'test.mp4'
        master.write_bytes(b'test')
        sha = ratio.digest(master)
        x = dict(id='T1', lang='Tamil', seconds=7.8, hash=sha, gate='Native check', master=master.name, stem='TEST')
        rows = [x, dict(x, id='T2', gate='Hold', stem='HELD')]
        ratio.save(batch / 'review.json', dict(items=rows))
        board.configure('demo')
        vote = dict(action='vote', decision='approve', id='T1', hash=sha, revision=0)
        with self.assertRaises(ValueError):
            board.save(vote)
        board.save(dict(vote, native=True))
        with self.assertRaises(ValueError):
            board.save(submission())
        board.save(dict(vote, revision=1, id='T2'))
        with patch.object(server, 'apply', return_value=[object()]) as apply, patch.object(board.threading, 'Thread') as thread:
            board.save(submission())
            apply.assert_called_once_with(dict(action='approve_and_submit', destination=URL,
                                              items=[dict(id='T1', hash=sha, native=True)]))
            thread.return_value.start.assert_called_once()
        master.write_bytes(b'new edit')
        with self.assertRaises(ValueError):
            board.save(submission())
        rows[0]['hash'] = ratio.digest(master)
        ratio.save(batch / 'review.json', dict(items=rows))
        self.assertEqual(board.listing()['items'][0]['decision'], 'pending')


if __name__ == '__main__':
    unittest.main()
