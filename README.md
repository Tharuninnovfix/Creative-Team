# HIMA Reels Regional Studio

A Codex workflow for HIMA video production in Tamil, Telugu, Kannada, Malayalam and Hindi. The foreground session writes native dialogue, coordinates independent checks, prepares Higgsfield requests and brings the edited master to an owner dashboard.

[Project history](PROJECT_HISTORY.md) · [Operating instructions](AGENTS.md) · [Owner decisions](Astra/Corrections.md) · [Writing guide](Astra/writing/Guide.md) · [HIMA Reel Studio dashboard](Astra/dashboard/README.md) · [Preview](Astra/dashboard/dashboard-preview.png)

[Open the HIMA Reel Studio preview](https://hima-reel-studio.krishnan953586.chatgpt.site) to try the review controls without installing the project. Preview decisions reset when you reload.

## Download and run

Use **Git LFS** for the full project. GitHub’s standard ZIP can contain small pointers in place of the video, audio, database and model files. Allow about 15 GB of free disk space for the working files and LFS cache, plus space for new renders.

On a Mac with [Git](https://git-scm.com/downloads), [Git LFS](https://git-lfs.com/) and [Python 3.10 or later](https://www.python.org/downloads/) installed, run the following in a folder where you keep projects.

```sh
git lfs install
git clone https://github.com/krishnan-crypto/hima-reels-regional-studio.git
cd hima-reels-regional-studio
git lfs pull
python3 astra.py verify
python3 astra.py setup
python3 astra.py dashboard
```

Open the local address printed by the last command. Keep that process running while using the dashboard. If you see a missing asset or LFS pointer error, run `git lfs pull` in the project folder and repeat verification. The dashboard runs locally. New generation requires your own authorized Higgsfield connection and credits. Drive delivery requires your own Google Drive access.

## Production setup

Keep the clone on a local disk. Avoid a directory that automatically offloads files. The original environment ran on Apple silicon with Python 3.12. The portable controller needs Python 3.10 or later. The archived speech tools include native Apple silicon libraries and are platform-specific.

1. Complete the download and verification steps above on a clean checkout before creating your first batch.
2. Open the **repository root** in Codex. Keep the hidden `.codex/agents` folder and root `AGENTS.md` together with `Astra`. Connect your own authorized Higgsfield account in that workspace. Never put account tokens into project files.
3. The setup command checks the local assets, verifies the model controls and creates five temporary offline writing plans. If no FFmpeg is present, it installs imageio-ffmpeg in an isolated local Python environment. Supply an FFmpeg build with libass, sidechain compression, H.264 and AAC via `ASTRA_FFMPEG` if needed.
4. Install fonts covering all five scripts. The editor uses Tamil Sangam MN, Kohinoor Telugu, Noto Sans Kannada, Malayalam Sangam MN and Devanagari Sangam MN. Check the actual burned-in glyphs before release.

Use `python3 astra.py verify` against the original checkout when the final snapshot inventory is present. It detects missing files, altered content and unresolved LFS pointers. A missing inventory means the full snapshot has not been certified. A later live order can change run records, so preserve a clean checkout for comparison.

## Give the operator a brief

For writing only, ask “Write five original Haima invitations, one per language, for adults unwinding after work. Stop after independent script review.” For a production order, specify the intended count, languages and scope. State any explicit spend or retry limit. Start with a new request name. The current session follows [the active rules](Astra/Corrections.md) and [the controller guide](Astra/README.md).

An offline operator can allocate writing slots with the command below. It writes a plan and blank draft forms. It cannot generate dialogue or spend credits on its own.

```sh
python3 astra.py plan evening01 "Adults winding down after work" "Invite a personal conversation" ta=1 te=1 kn=1 ml=1 hi=1
```

The Codex session supplies the writer and the specialist roles. The saved observations and exact source records travel with the project. The writing desk plans up to 1,000 originals per language in groups of 25. A successful plan only verifies allocation. The language model, Higgsfield account, available credits and provider model weights remain external. Connecting Higgsfield makes live generation available to the operator after the required script, direction and provider checks. No worker starts on login, installation or file open.

## Production path

| Step | Implementation | Required result |
| --- | --- | --- |
| Master Brain and writer | [Planning](Astra/tools/production.py), [lessons](Astra/tools/brain.py), [writer](Astra/tools/writer.py), [guide](Astra/writing/Guide.md) | One native conversation, two verified observations, original wording and a version-bound review. |
| Regional review | [Script QC](.codex/agents/astra_script_qc.toml), [controller](Astra/tools/controller.py) | Reviews for each exact script. The foreground writer repairs rejected wording. Preserve the separate human timing gate for production. |
| Direction | [Director](.codex/agents/astra_creative_director.toml), [casting](Astra/tools/casting.py), [prompts](Astra/tools/direct.py) | Allocate an original adult presenter and eligible garment. Preserve the approved script and inspect the actual still. |
| Generation | [Model rules](Astra/tools/standard.py), [delivery](Astra/tools/delivery.py) | Only `nano_banana_pro` for images and `gemini_omni_flash_1_2` for eight-second video. Check the current quote and effective job model. Reject automatic fallback. |
| Edit and listen | [Edit](Astra/tools/finish.py), [captions](Astra/tools/captions.py), [music](Astra/tools/music_rotation.py), [playback QC](.codex/agents/astra_final_qc.toml) | One reviewed 9:16 master with native pink captions, two framings, one language-specific mix, clear speech and an unhurried invitation. |
| Final approval | [Register](Astra/dashboard/register.py), [dashboard auditor](.codex/agents/astra_dashboard.toml), [exports](Astra/dashboard/ratio.py) | Bind independent review to the exact master hash. Only **Approve and submit** starts vertical, square and landscape delivery. |

Run `python3 astra.py dashboard` for the approved collection in [HIMA Reel Studio](Astra/dashboard/README.md). Open the printed local address. Use `python3 astra.py dashboard BATCH_NAME` for a new registered batch. Review each edit, then submit one parent Drive folder for the approved videos. A native check requires a fluent listener. Holds prevent release. An authorized Drive connection is required for transfer. Without it, verified exports wait in the delivery queue. Archive decisions only apply to the original private collection.

## Where the material lives

- `Astra/source`, `Astra/writing`, `Astra/memory.sqlite` and `Astra/portable` hold policy history, saved observations, the comparison index, verified winner snapshot, reviewed originals, garment evidence and referenced datasets. Paths to the original Mac are retained in provenance records. Active lookups resolve against the local checkout.
- `Astra/looks`, `Astra/references`, `Astra/study`, `Astra/approved` and `Astra/runs` hold the styling library, study evidence, local speech model, historical editions, exports and checks. Keep approved cuts unchanged. Review music rights before commercial use.
- `studio`, `audit`, the root studio page and historic run scripts are preserved for diagnosis and provenance. Archived research and rebuilding utilities can still refer to their original research folders. New orders use the bundled database and active tools. Never run old jobs or use rejected generated sets as creative guidance.
- `Astra/study/.asr-compact` includes the local quantized Whisper weights. The original full-size research checkpoint was not in this project. The optional legacy conversion script requires that separate checkpoint. This does not affect the active generation models.
- The original workflow, approval decisions, billing distinctions and open issues are recorded in [PROJECT_HISTORY.md](PROJECT_HISTORY.md). Use your own provider accounts. Check rights for any reference asset or music track before reuse. Keep new run records, approvals and credentials out of public commits.

## Checks

```sh
python3 astra.py check
python3 Astra/tools/lock_policy.py
python3 -m unittest discover -s Astra/dashboard
```

These checks cover local planning, reference checksums, model selection and synthetic dashboard operations. Live generation, pronunciation, rights, owner approval and a real Drive transfer require evidence from their own order.
