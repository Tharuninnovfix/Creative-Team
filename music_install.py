"""Local-only installation for four independently obtained Pixabay originals."""
from pathlib import Path
import re
import subprocess
import tempfile

# Original download stem, SHA-256 and dialogue-friendly excerpt start in seconds.
TRACKS = {
    'romantic': ('atlasaudio-romantic-piano-625734', '323c9ca93e4d11ab9f53461bcf6b58d1a5c78138126cbb5e057863f71cf36c3d', '0.65'),
    'playful': ('atlasaudio-ukulele-518095', 'c9ee293e3e40df1912510908ff48eb956b2acd46b66be086f5469c6e63eebf10', '12'),
    'gentle': ('fidelfortune-gentle-acoustic-guitar-319483', 'b9884f12117e749fe386534641dd324bfd1fa7c7ca6e04ad957366c8b8406154', '0'),
    'festive': ('the_mountain-festive-season-622008', '4cf33d3a098c58c12e431a30bed41cf2cdb150ff8d1887546c4f6e2c8bd39a8d', '28'),
}


def originals(folder):
    from memory import sha
    found = {}
    if not folder.is_dir():
        return found
    for path in folder.iterdir():
        stem = re.sub(r' ?\([0-9]+\)$', '', path.stem.lower())
        if path.suffix.lower() != '.mp3':
            continue
        for mood, (name, digest, _) in TRACKS.items():
            if mood in found or stem not in (name, mood):
                continue
            if (not path.is_symlink() and path.is_file() and path.stat().st_size < 20000000
                    and sha(path) == digest):
                found[mood] = path
    return found


def install(folder=None):
    from music_rotation import shared_bank, install_private
    from finish import ff
    from memory import sha
    if shared_bank():
        print('Verified the existing four-track library. No files changed.')
        return True
    folder = folder or Path.home() / 'Downloads'
    found = originals(folder)
    if len(found) != len(TRACKS):
        print('Music pending. Missing or different originals:')
        for mood in TRACKS.keys() - found.keys():
            print(' ', TRACKS[mood][0] + '.mp3')
        print('Keep the original MP3s in Downloads and run python3 astra.py music.')
        return False
    with tempfile.TemporaryDirectory() as temp:
        for mood, source in found.items():
            _, digest, start = TRACKS[mood]
            subprocess.run([ff(), '-nostdin', '-v', 'error', '-n', '-ss', start, '-i',
                            str(source), '-t', '18', '-map', '0:a:0', '-c:a', 'copy',
                            '-map_metadata', '-1', str(Path(temp) / (mood + '.mp3'))], check=True)
            if sha(source) != digest:
                raise ValueError('The original changed during installation')
        install_private(Path(temp))
    return bool(shared_bank())


def try_install():
    try:
        return install()
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        print('Music installation pending:', error)
        return False
