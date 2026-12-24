#!/usr/bin/env python3
"""Private checkout entry point. No login, paid action, approval, or upload on import."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
APP = ROOT / "Astra"
TOOLS = APP / "tools"
RUNTIME = ROOT / ".astra-local"
MODELS = {"image": "nano_banana_pro", "video": "gemini_omni_flash_1_2"}
LANGS = ("ta", "te", "kn", "ml", "hi")
sys.path.insert(0, str(TOOLS))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(path, digest=None, size=None):
    if not path.is_file():
        raise ValueError(f"Missing file {path.relative_to(ROOT)}")
    h = hashlib.sha256()
    with path.open("rb") as fp:
        head = fp.read(128)
        require(not head.startswith(b"version https://git-lfs.github.com/spec/v1"),
                f"Git LFS pointer at {path.relative_to(ROOT)}. Restore verified assets with studio_setup.py --restore-from.")
        if digest:
            h.update(head)
            for block in iter(lambda: fp.read(1024 * 1024), b""):
                h.update(block)
    if size is not None:
        require(path.stat().st_size == size, f"Size mismatch in {path}")
    if digest:
        require(h.hexdigest() == digest, f"Checksum mismatch in {path}")


def ffmpeg(install=False):
    from finish import ff
    try:
        exe = ff()
    except ValueError:
        if not install:
            raise ValueError("Install FFmpeg with libass or run python3 astra.py setup.")
        subprocess.run([sys.executable, "-m", "venv", str(RUNTIME)], check=True)
        python = RUNTIME / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        subprocess.run([str(python), "-m", "pip", "install", "--disable-pip-version-check",
                        "imageio-ffmpeg==0.6.0"], check=True)
        binary = subprocess.check_output([str(python), "-c",
            "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())"], text=True).strip()
        dest = RUNTIME / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
        shutil.copy2(binary, dest)
        exe = str(dest)
    filters = subprocess.check_output([exe, "-hide_banner", "-filters"], text=True)
    require(" subtitles " in filters and " sidechaincompress " in filters,
            "FFmpeg needs libass and sidechain compression. Set ASTRA_FFMPEG.")
    encoders = subprocess.check_output([exe, "-hide_banner", "-encoders"], text=True)
    require("libx264" in encoders and " aac " in encoders, "FFmpeg needs x264 and AAC.")
    print("FFmpeg has libass, sidechain compression, x264 and AAC.")


def check(install=False, *, core=False):
    require(sys.version_info >= (3, 10), "Use Python 3.10 or later.")
    from memory import DB
    import studio_setup
    verify(DB, studio_setup.FILES['Astra/memory.sqlite'][1])
    from memory import asset_path, connect, read, sha
    import casting, direct, lock_policy, production, standard, writer
    policy = lock_policy.check_current()
    require(standard.MODELS == MODELS and standard.SECONDS == 10 and standard.EDIT_TARGET_SECONDS == 8, "Incorrect model or duration.")
    for kind, model in MODELS.items():
        require(standard.select(kind) == model, "Model mismatch")
        try:
            standard.select(kind, "auto")
        except ValueError:
            pass
        else:
            raise ValueError("Unexpected automatic model selection")
    for role in ("regional_writer", "script_qc", "creative_director", "final_qc", "dashboard"):
        path = f".codex/agents/astra_{role}.toml"
        verify(ROOT / path, read(ROOT / "agent-checksums.json")[path])
    print("Policy", policy["file"], "· 10-second source / 8-second edit target ·", *MODELS.values())
    sources = read(APP / "portable/sources.json")
    require(len(sources) >= 136, "Incomplete source manifest")
    for item in sources:
        verify(APP / "portable" / item["file"], item["sha256"], item["bytes"])
    by_id = read(APP / "writing/verified.json")["row_hashes"]
    snapshot = read(APP / "portable/CREATIVE AUTOMATION/work/weekly-winners-20261207/source-snapshot.json")
    for tab in snapshot["tabs"][1:]:
        rows = tab["head"]["values"][3:] + tab["rest"]["values"]
        hashes = {row[0]: hashlib.sha256(json.dumps(row, ensure_ascii=False).encode()).hexdigest() for row in rows}
        require(hashes == by_id[tab["name"]], f"Changed source rows for {tab['name']}")
    profile, _ = writer.fit()
    require(len(profile["moves"]) == 79 and len(by_id) == 5, "Check winner index")
    db = connect()
    try:
        require(db.execute("pragma quick_check").fetchone()[0] == "ok", "Invalid memory database")
        require(db.execute("select count(*) from sample").fetchone()[0] == 10613, "Check comparison index")
        for table, count in (("film", 26), ("wardrobe", 185)):
            keys = list(db.execute("select id from " + table))
            require(len(keys) == count, f"Incomplete {table} index")
            for key, in keys:
                row = direct.choose(db, table, key)
                verify(Path(row["path"]), row["checksum"])
    finally:
        db.close()
    for row in casting.catalog().values():
        verify(Path(row["path"]), row["checksum"])
    missing_music = []
    from music_rotation import shared_bank
    shared = shared_bank()
    if shared:
        print("Verified four shared tracks for independent rotation in all five languages.")
    for song in (shared or read(APP / "approved/music/tracks.json")).values():
        track = asset_path(song["file"])
        if not track.is_file() or studio_setup.pointer(track):
            missing_music.append(track.name)
        else:
            verify(track, song["sha256"])
    weights = "Astra/study/.asr-compact/weights.safetensors"
    verify(ROOT / weights, studio_setup.FILES[weights][1], 463463032)
    print("Verified 79 winners, 10,613 comparisons, 26 films and 185 wardrobe records.")
    references = read(APP / "source/casting-library.json")
    require(len(references) == 1000, "Incomplete casting library")
    for item in references:
        verify(APP / "references" / (item["id"] + ".webp"), item["checksum"])
    print("Verified 1,000 casting references. Individual selections remain a separate decision.")
    with tempfile.TemporaryDirectory() as td:
        previous = production.REQUESTS
        try:
            production.REQUESTS = Path(td)
            run = production.start("install-check", "Test listeners", "Offline check", dict.fromkeys(LANGS, 1), app="Check Studio")
            require(len(list(run.glob("*/plan.json"))) == 5, "Five-language planning failed")
            require(read(run/"handoff.json")["app"]=="Check Studio", "Missing specialist handoff")
            for f in run.glob("*/plan.json"):
                require("Haima" not in f.read_text(), "An archived app is still in the plan.")
        finally:
            production.REQUESTS = previous
    print("Planning passed for Tamil, Telugu, Kannada, Malayalam and Hindi.")
    if not install:
        ffmpeg()
    if missing_music:
        message = "Music unavailable for " + str(len(missing_music)) + " catalog entries. Run python3 astra.py music for the shared set or restore the authorized legacy originals before mixing."
        if not core:
            raise ValueError(message)
        print(message)
    print("Core checks passed. Check actual pronunciation and live provider access separately.")
    print("No provider call, media order, spending, approval or upload occurred.")


def inventory():
    manifest = ROOT / "SNAPSHOT.json"
    require(manifest.exists(), "The final snapshot manifest is missing. Finish syncing the repository.")
    data = json.loads(manifest.read_text())
    for path, size, digest in data["files"]:
        p = (ROOT / path).resolve()
        require(p.is_relative_to(ROOT), "Invalid inventory path")
        verify(p, digest, size)
    from memory import asset_path
    catalog = json.loads((APP / "runs/wardrobe-review-01/inventory.json").read_text())
    require(len(catalog) == 2218, "Check the wardrobe evidence inventory")
    for row in catalog:
        verify(asset_path(row["path"]), row["sha"])
    print("Verified", len(data["files"]), "files and 2,218 wardrobe inventory links.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for op in ("setup", "check", "verify"):
        command = sub.add_parser(op)
        if op in ("setup","check"):
            command.add_argument("--core",action="store_true",help="Check planning and editing separately from the music archive")
    music = sub.add_parser("music", help="Verify or install four local music downloads")
    music.add_argument("--from-folder", type=Path, help="Use a different folder containing the original MP3s")
    plan = sub.add_parser("plan", help="Allocate writing slots only")
    plan.add_argument("name")
    plan.add_argument("--app", required=True, help="Exact campaign name for this order only")
    plan.add_argument("audience")
    plan.add_argument("objective")
    plan.add_argument("languages", nargs="+", help="For example ta=1 te=1")
    review = sub.add_parser("dashboard")
    review.add_argument("batch", nargs="?", default="approved-35")
    args = parser.parse_args()
    if args.action == "verify":
        return inventory()
    if args.action == "music":
        from music_install import install
        if not install(args.from_folder):
            raise SystemExit(1)
        return
    if args.action in ("setup", "plan"):
        from music_install import try_install
        if args.action == "setup":
            ffmpeg(install=True)
        try_install()
    if args.action in ("setup", "check"):
        return check(args.action == "setup", core=args.core)
    if args.action == "plan":
        return subprocess.run([sys.executable, str(TOOLS / "production.py"), "start", args.name,
                               args.audience, args.objective, *args.languages, "--app", args.app], check=True)
    if args.action == "dashboard":
        require(args.batch and all(ch.isalnum() or ch in "-_" for ch in args.batch), "Invalid batch")
        require(args.batch == "approved-35" or (APP / "runs" / args.batch / "review.json").is_file(), "No registered review for this batch")
        subprocess.run([sys.executable, str(APP / "dashboard/server.py"), args.batch], check=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"Astra check stopped. {error}")
