"""Run offline. The optional integration test uses only the four verified local MP3s."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import astra
import music_install as installer
import music_rotation as rotation
from memory import sha


class InstallTests(unittest.TestCase):
    def test_missing_modified_and_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            sample = folder / 'source.mp3'
            sample.write_bytes(b'fixture')
            catalog = {mood: (mood, sha(sample), start)
                       for mood, (_, _, start) in installer.TRACKS.items()}
            (folder / 'romantic (1).mp3').write_bytes(b'fixture')
            (folder / 'gentle.mp3').symlink_to(sample)
            (folder / 'playful.mp3').write_bytes(b'changed')
            with patch.object(installer, 'TRACKS', catalog), patch.object(rotation, 'ROOT', folder):
                self.assertEqual(set(installer.originals(folder)), {'romantic'})
                self.assertFalse(installer.install(folder))
                self.assertFalse((folder / '.astra-local/shared-music').exists())

    def test_existing_set_is_preserved(self):
        with patch.object(rotation, 'shared_bank', return_value={'valid': True}), \
             patch.object(installer, 'originals', side_effect=AssertionError):
            self.assertTrue(installer.install())

    def test_local_originals(self):
        import os
        if 'ASTRA_TEST_MUSIC' not in os.environ:
            self.skipTest('Set ASTRA_TEST_MUSIC to an authorized local folder')
        src = Path(os.environ['ASTRA_TEST_MUSIC'])
        before = installer.originals(src)
        self.assertEqual(set(before), set(installer.TRACKS))
        with tempfile.TemporaryDirectory() as tmp, patch.object(rotation, 'ROOT', Path(tmp).resolve()):
            self.assertTrue(installer.install(src))
            self.assertEqual({r['mood'] for r in rotation.shared_bank().values()}, set(before))
            self.assertTrue(installer.install(src))
        self.assertEqual(installer.originals(src), before)


if __name__ == '__main__':
    unittest.main()
