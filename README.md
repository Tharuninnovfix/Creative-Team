# Creative Team

**One script, multiple apps.** Give ChatGPT the app name and the languages. It writes the conversation once, places the name in the closing invitation, and prepares matching captions in Latin letters.

[Writing skill](SKILL.md) · [Regional guide](Astra/writing/Guide.md) · [Workflow](Astra/Agent-workflow.md) · [Review dashboard](Astra/dashboard/README.md) · [Setup](#local-workflow)

## Optional Creativity Team reporting on a Mac

A clone alone sends nothing. **Already paired?** [Update this Mac](#update-an-already-paired-mac) without using another invitation.

For a new team installation, use Python 3.10+ and run `python3 team_sync.py pair` in Terminal at the checkout root **before creating a new batch**. Paste your own private device invitation at the hidden prompt, verify the destination and type PAIR. For hosted reporting, you can also type `YES` to share the last check time, sync status, Git revision, tracked-change status and music readiness with the two managers. Never put a code in ChatGPT, a commit or a shared channel. Ask the owner to approve your device. A local test invitation only works on the owner's Mac.

After approval, use this checkout for Astra jobs. Keep the run's brief, provider receipts (including actual payment credits), images, videos and edits together under a new `Astra/runs/<batch>` directory. Files saved outside that batch are excluded. Each new batch is reported automatically to management while you are signed in. The reporter skips pre-existing batches. It sends the generated files, job IDs, app, language, model, timestamps, status and recorded charges. It does not read chat history. Estimates are not charges.

Use `python3 team_sync.py status` to check reporting, `python3 team_sync.py sync` to retry and `python3 team_sync.py stop` to stop this Mac's LaunchAgent. Unsent files must remain available until the server confirms them. Keep this checkout in place. If the checkout was moved, restore its original location before repairing. A Git pull alone leaves the installed reporter unchanged. Ask the owner to revoke a disconnected device. The reporting key cannot open the management dashboard.

### Update an already paired Mac

On an approved Mac using hosted reporting, open Terminal in the **same Creative-Team folder your automation chat uses**. Run these commands one at a time. Stop if a command fails.

```sh
git pull --ff-only
python3 team_sync.py repair
python3 astra.py music
```

Check the displayed folder. If it differs, stop and contact the owner. If it matches and you agree to the reporting notice below, type `REPAIR`. This refreshes the background copy and retries eligible unsent reports. It keeps your pairing, upload history and original exclusions. No new generation is needed. Do not stop or pair again for an update.

**Reporting notice.** Updated paired reporters send file and normalized script fingerprints, a visual fingerprint of the opening frame when available and edit check flags for eligible jobs. This includes a one-time metadata refresh of eligible historical reports. The original exclusions stay in place. No raw script, prompt, chat history, music library, credentials or local paths are added to the reports. A repair enables device checks for the Git revision, tracked changes and the four installed music files. A health check normally arrives every 15 minutes. This is separate from the per-update chat confirmation.

The private Overview shows Mac readiness against GitHub main, advisory final QC and potential cross-creator duplicates. Reports older than an hour are stale. An unknown or different version needs investigation. An exact file match, normalized script match or similar opening frame is a reason to compare the assets. It is never an automatic rejection or a face identity check.

After a minute run `python3 team_sync.py status`. Check for **Background service: loaded** and **Worker: up to date**, then read the status. If you need help, share only the Background service and Status lines. Never send a device code, local path, configuration file or screenshot containing private data. A successful check-in is separate from a job upload.

- **no_batches** means the paired folder contains no eligible new run. Check which checkout your automation chat is using.
- **missing_receipts** means a run has no recognized provider records. Preserve the real Astra `media/<slot>/<image or video>/job.json` and `asset.json` or the controller's `image/` and `video/` receipt files. Keep the actual job IDs. An exported MP4 or Slack ZIP alone does not prove the generation or its charges.
- **missing_media** means the completed job could be reported but the local PNG, JPEG or MP4 could not. Keep the actual file inside the run and check folder permissions.
- **permission**, **folder** or **network** means check the original project location, access or connection. Do not disable TLS or share credentials. On a blocked or failed check ask the owner for help.

## Start in ChatGPT

Paste this public repository link and the request below in a ChatGPT session that can read GitHub. Running the full workflow requires a local checkout, the team assets, a connected provider and the normal reviews. For writing alone, attaching [SKILL.md](SKILL.md) also works. Replace the brackets below with the app name.

> Use Creative Team and read SKILL.md. My app is [your app name]. Write one fresh script per language for adult listeners. Give me the spoken lines and Roman captions. Use the app name only in the final CTA. Stop at scripts.

To keep a script and change its closing name, keep the master in the same conversation or attach it.

> Reuse this master for [new app name]. Change only the CTA name in speech and captions. Keep everything else exactly as written.

### What changes between apps

| Part | Rule |
| --- | --- |
| Hook | Open on a recognizable moment. Start on the first frame. |
| Turn | Give the viewer a reason to respond. Keep the original wording on reuse. |
| CTA | Substitute the supplied name once, preserving case, particles and punctuation. |
| Review | Check the new pronunciation and timing. Every version gets its own decision. |

## Five caption styles

For Haima or HIMA orders, the speaker says **Haima** (HIGH-maa) and the closing caption shows **HIMA** in every language. The handoff records the spoken name in `app` and the display name in `caption_app`. Use outlined text and word highlights only. No background boxes, bars or underlines appear at any point.

| Language | Code | On screen |
| --- | --- | --- |
| Telugu | TE | Tenglish with an outlined pink keyword |
| Tamil | TA | Tanglish with moving pink emphasis |
| Kannada | KN | Roman Kannada with mint word highlights |
| Malayalam | ML | Roman Malayalam with teal word highlights |
| Hindi | HI | Hinglish with italic text and pink word highlights |

The [caption renderer](Astra/tools/commercial.py) uses the three reviewed Roman phrases. Measured speech determines phrase boundaries. Word emphasis within a phrase is approximate. The native script remains available for pronunciation checks. The closing caption carries the invitation once.

## Local workflow

Use Python 3.10 or later, Git and curl. For rendering, use FFmpeg 7.1 with libass, x264 and AAC. Set ASTRA_FFMPEG to the executable path if it is outside PATH. Start without downloading the historical media archive.

```sh
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/Tharuninnovfix/Creative-Team.git
cd Creative-Team
python3 studio_setup.py --writing
python3 Astra/tools/test_regional.py
```

The writing setup verifies the 10,613-entry comparison index. If absent, it fetches only that index from the pinned source revision and verifies its SHA-256. The plan uses 79 reference observations. A fresh order name keeps each brief separate.

```sh
python3 astra.py plan first01 "Adult listeners" "Invite a conversation" te=1 ta=1 kn=1 ml=1 hi=1 --app "Your App"
```

The plan creates blank writing forms. Have the foreground ChatGPT session use [the skill](SKILL.md) and fill each two-line entry in `Astra/writing/requests/first01/<part>/draft.txt`. Review each part. Run the reuse command only after all parts have cleared the writing checks.

```sh
for part in te-001 ta-001 kn-001 ml-001 hi-001
do
  python3 Astra/tools/production.py review first01 "$part"
done
python3 Astra/tools/production.py status first01
python3 Astra/tools/reuse.py first01 second01 --app "Another App"
```

Reuse copies the master text into a fresh order. It rejects changes to the master, rechecks the result, and carries over no approvals or media.

## Production and delivery

All [five original agent files](.codex/agents) are unchanged. The [operator guide](AGENTS.md) applies the current writing and caption rules. Each order includes a handoff.json file with the app, role definitions, campaign voice and caption palette. It records instructions, never an approval. For a new order, explicitly request the current app and Roman captions as in the example above. Older examples and archived batches refer to the original campaign. Keep their historical decisions separate.

1. Complete independent script review and the timed native read. Verify the current app name, product facts and scope.
2. Follow the [production steps](Astra/README.md) for casting, still review, the ten-second source, approximately eight-second edit target and provider checks. Use the chosen campaign name in the closing direction. A link or script request never authorizes spending.
3. Compare the actual speech with the script. Check the first frame, continuity, lip sync and complete ending. Render the Roman captions locally, then review the finished master.
4. Use the [dashboard](Astra/dashboard/README.md) for the owner's decision. The approved master produces portrait 1080×1920, square 1080×1080 and landscape 1920×1080. Each set counts as one original. Verify delivery at the authorized destination.

### Large files

GitHub imported the source and history. Git LFS pointers identify the original large assets. The public checkout does not contain those file bodies. Keep a verified team copy available for restoration. The team needs its authorized local assets for full production and historical playback. With a complete local copy of the original project, restore matching pointers only. The tool checks every copied file against the manifest and leaves the source alone.

```sh
python3 studio_setup.py --restore-from "/path/to/complete/team-checkout"
python3 studio_setup.py --software
python3 astra.py check --core
python3 Astra/tools/test_regional.py --render
python3 Astra/tools/test_handoff.py
python3 studio_setup.py --audit
```

The restore command reads matching files, a local Git LFS object cache and a cached writing index. Use a team checkout containing the 26 reference video files. The optional `--software` step checks the Apple Silicon speech dependencies, model weights and wardrobe images. It downloads only missing entries from the pinned code revision and verifies each SHA-256 checksum. It does not retrieve music or videos. The archived speech toolchain targets Apple Silicon and Python 3.12. Only verified pointers are replaced. Run it again with a second authorized source if needed. Keep restored assets local. Use `python3 astra.py setup --core` to install the editor when FFmpeg is unavailable.

The core check verifies five roles, source hashes, the database, reference clips, wardrobe, model weights, casting, planning and FFmpeg. It reports missing music separately. The default `python3 astra.py check` requires the music catalog too. The audit writes `.astra-local/asset-audit.json` and returns a failure status for any missing or changed files. Use `python3 astra.py verify` for the complete historical snapshot. A core pass alone cannot clear a missing soundtrack, speech runtime or historical preview.

The handoff test uses temporary synthetic frames and noise, test decisions and simulated provider receipts. It checks all five languages through dashboard registration and three ratios per language. No historical music or account is required for the test. It cannot certify spoken pronunciation, live account access or a real upload. Use a connected provider and a verified destination for live orders.

---

Built on the team's [original workflow at revision 3433613](https://github.com/krishnan-crypto/hima-reels-regional-studio/tree/3433613f1993bd15acb03e0839afd87588f3b5e0). The [agent checksums](agent-checksums.json) cover all five role files and AGENTS.md.

For new work across all five languages, generate exactly 10 seconds. Aim for about 8 seconds after removing gaps, unused tails and confirmed accidental repeats. Keep a clean performance up to the full 10 seconds when it fits naturally. Preserve every syllable at recorded speed without padding.

### Restore the original music privately

Run `python3 studio_setup.py --restore-music "/path/to/authorized-folder"` followed by `python3 astra.py check`. Use a complete team backup or put the original files together in a folder with their original names. The command verifies size and SHA-256 against the catalog, replaces only matching placeholders and lists any missing recordings. Keep licensed audio out of public commits. A core check alone does not clear music for mixing.

### Shared background music for new batches

Each teammate obtains their own authorized Pixabay MP3s once. Keep the original filenames in Downloads and retain license records. Match the title, artist and numeric ID.

| Mood | Search on Pixabay | Artist | ID |
| --- | --- | --- | --- |
| Romantic | [Romantic Piano](https://pixabay.com/music/search/romantic%20piano/) | AtlasAudio | 625734 |
| Playful | [Ukulele](https://pixabay.com/music/search/ukulele/) | AtlasAudio | 518095 |
| Gentle | [Gentle Acoustic Guitar](https://pixabay.com/music/search/gentle%20acoustic%20guitar/) | fidelfortune | 319483 |
| Festive | [Festive Season](https://pixabay.com/music/search/festive%20season/) | The_Mountain | 622008 |

Automation chat updates run `python3 astra.py music`. Setup and `astra.py plan` also check automatically. A plain Git pull only updates the files. For another location use `python3 astra.py music --from-folder "/path/to/downloads"`. Run setup first on a fresh Mac for FFmpeg. No music is downloaded or published by these commands.

The installer verifies the four exact originals by SHA-256, trims the same 18-second selections as the owner library and installs them under the ignored .astra-local directory. It accepts browser duplicate suffixes and mood filenames. It leaves Downloads and existing libraries intact. Missing originals do not block planning. Prepare a fresh batch after installation for automatic mixing. `python3 astra.py check` verifies readiness without installing anything.


With a verified shared library, each language draws from the same four instrumentals. Use the emotional turn of the dialogue to choose romantic, playful, gentle or festive. Set music_moods by creative ID in preview scope or music_mood on a production item. Explicit direction takes priority over keyword hints. When no hint matches, rotate evenly within the language. A fitting track can repeat. Check the choice at playback. Three ratios keep one mix.

To install private tracks, use a folder containing four distinct authorized audio files named romantic, playful, gentle and festive (MP3, WAV, M4A, FLAC or OGG) with at least ten seconds of usable audio each. Keep license records separately. Run `python3 Astra/tools/music_rotation.py --install-private "/path/to/folder"` and `python3 astra.py check`. The installer keeps the recordings under the ignored local settings directory. Do not commit licensed third-party recordings.

New preview and production runs save assignments in `music-plan.json` when the library is available. The preview and production editors automatically apply the planned track once before final playback review and record the mix in evidence.json. Do not add a second music layer. Verify the voice, mood and complete ending on the mixed portrait. This shared mode takes precedence over the older language-specific selection rules for new work. Without a shared set, legacy catalog checks remain in effect. Do not mix missing tracks or change an approved master.

### Optional final edit check

Run `python3 team_sync.py audit Astra/runs/BATCH/CUT` in this checkout on the directory containing evidence.json. This reads the local MP4, edit evidence and final reviewer record without uploading or changing files. It checks integrity, decoding, audio levels, black or frozen frames, timing, caption evidence, mix evidence and the existing independent reviewer’s lip-sync, transcript, pronunciation and brand decisions. Pending or stale review evidence stays flagged. The report is advisory. Watch and listen to the actual cut before deciding.
