<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/visuals/hima-dark.svg">
    <img src="docs/visuals/hima-light.svg" width="452" alt="HIMA Reel Studio">
  </picture>
</p>

<p align="center"><strong>Write, edit and review short video ads in five Indian languages.</strong><br>
Tamil · Telugu · Kannada · Malayalam · Hindi</p>

<p align="center">
  <a href="#quick-start"><img src="docs/visuals/python.svg" alt="Python 3.10 or later"></a>
  <a href="#give-codex-a-brief"><img src="docs/visuals/codex.svg" alt="Runs in Codex"></a>
  <a href="Astra/tools/finish.py"><img src="docs/visuals/ffmpeg.svg" alt="Edited with FFmpeg"></a>
  <a href="Astra/tools/standard.py"><img src="docs/visuals/higgsfield.svg" alt="Generation through Higgsfield"></a>
</p>

<p align="center">
  <a href="https://hima-reel-studio.krishnan953586.chatgpt.site"><img src="docs/visuals/watch.svg" width="104" alt="Watch reels"></a>
  <a href="#how-it-works"><img src="docs/visuals/steps.svg" width="94" alt="Workflow"></a>
  <a href="#quick-start"><img src="docs/visuals/start.svg" width="103" alt="Quick start"></a>
</p>

<p align="center">
  <a href="https://hima-reel-studio.krishnan953586.chatgpt.site">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="docs/visuals/languages.jpg">
      <img src="docs/visuals/languages.gif" width="882" alt="Five HIMA previews playing side by side with captions in Tamil, Telugu, Kannada, Malayalam and Hindi">
    </picture>
  </a>
</p>

**Listen to a reel.** Choose a language in the [interactive preview](https://hima-reel-studio.krishnan953586.chatgpt.site) and press play. Approve or reject a cut, then check **History**. Your demo choices reset when you reload.

## How it works

A brief gives the writer an audience, a reason to speak and a language mix. Each script starts with a situation the listener can recognize, follows with a response and ends with one short invitation. A fluent speaker checks the timing before production.

![Six stages of production. The writer drafts each conversation, a reviewer checks it, the director prepares the shot, the editor and independent reviewer check playback, the owner approves the exact edit, and the exporter verifies each format.](docs/visuals/workflow.svg)

| Who handles the handoff | What they check |
| --- | --- |
| [Production manager and writer](Astra/writing/Guide.md) | The current Codex session plans the batch. Each draft draws on two observations in its language from the [library of 79 winning scripts](Astra/writing/verified.json). |
| [Regional script reviewer](.codex/agents/astra_script_qc.toml) | Check the hook, spoken phrasing and connection to the invitation. A human reads the chosen version aloud and records the timing. |
| [Creative director](.codex/agents/astra_creative_director.toml) | Plan the setting, wardrobe, camera movement and performance. Inspect the Nano Banana Pro still before using it for an eight-second Gemini Omni Flash 1.2 take. |
| [Editor](Astra/tools/finish.py) and [playback reviewer](.codex/agents/astra_final_qc.toml) | Cut gaps and accidental repeats, add the framing change, time the captions and mix regional music. A second reviewer compares the recording with the script and checks pronunciation, lip sync and the ending. |
| [Owner and dashboard](Astra/dashboard/README.md) | Review the exact edit. **Approve and submit** starts exports for eligible videos. A replacement needs a new review. A QC hold still blocks delivery. |

## One edit, three formats

![The same frame of an approved Tamil reel in 9:16, 1:1 and 16:9. The portrait stays intact, with soft sidebars on the wider canvases.](docs/visuals/exports.jpg)

The Tamil example above uses **the same 177 frames and audio track** in every version. The vertical file is an exact copy of the approved master. The [exporter](Astra/dashboard/ratio.py) fills the extra space in the square and landscape versions with a blurred background so the face and captions stay visible.

| Vertical · 9:16 | Square · 1:1 | Landscape · 16:9 |
| --- | --- | --- |
| 1080 × 1920 | 1080 × 1080 | 1920 × 1080 |
| `Tamil/9x16/` | `Tamil/1x1/` | `Tamil/16x9/` |

For new orders the owner submits one parent Drive folder. [Delivery](Astra/dashboard/drive.py) groups files by language and shape, then verifies each filename, folder and checksum. Without an authorized Drive connection, verified files wait in the local queue.

## Quick start

Install [Git](https://git-scm.com/downloads), [Git LFS](https://git-lfs.com/) and [Python 3.10 or later](https://www.python.org/downloads/). Allow about 15 GB on a local disk for the checkout and LFS cache, plus room for new renders. GitHub’s standard ZIP may contain pointers in place of the videos, audio, databases and model weights.

```sh
git lfs install
git clone https://github.com/krishnan-crypto/hima-reels-regional-studio.git
cd hima-reels-regional-studio
git lfs pull
python3 astra.py verify
python3 astra.py setup
python3 astra.py dashboard
```

Open the local address printed by the last command. Keep that process running while you use the dashboard. The default view shows the approved collection. Use `python3 astra.py dashboard BATCH_NAME` to review a registered batch of your own.

## Give Codex a brief

Open the repository root in Codex. Keep `AGENTS.md`, `.codex/agents` and `Astra` together. For a first writing test, send this request in the project chat.

> Write one original HIMA invitation in each of Tamil, Telugu, Kannada, Malayalam and Hindi for adults winding down after work. Give each speaker a different reason to start the conversation. Stop after independent script review.

To allocate the same five writing slots offline, use a fresh request name.

```sh
python3 astra.py plan evening01 "Adults winding down after work" "Invite a personal conversation" ta=1 te=1 kn=1 ml=1 hi=1
```

The command creates a plan and blank forms. The foreground Codex session writes the dialogue. The planner supports up to 1,000 slots per language in groups of 25. Planning and setup do not spend generation credits.

## Production guide

For live production, connect your own authorized Higgsfield account in Codex. Specify the languages, number of originals, spending limit and retry scope. The [controller](Astra/tools/controller.py) and [provider checks](Astra/tools/delivery.py) keep the quote, model and exact edit tied to the order. The hosted models and provider credits are external to this repository.

| Task | Start here |
| --- | --- |
| Run an order | [Operator instructions](AGENTS.md) · [Production steps](Astra/README.md) · [Owner decisions](Astra/Corrections.md) |
| Plan and write | [Production manager](Astra/tools/production.py) · [Lessons](Astra/tools/brain.py) · [Writer](Astra/tools/writer.py) |
| Prepare a shot | [Casting](Astra/tools/casting.py) · [Direction](Astra/tools/direct.py) · [Model controls](Astra/tools/standard.py) |
| Finish a reel | [Captions](Astra/tools/captions.py) · [Music rotation](Astra/tools/music_rotation.py) · [Register a cut](Astra/dashboard/register.py) |
| Review the decisions | [Dashboard audit](.codex/agents/astra_dashboard.toml) · [Project history](PROJECT_HISTORY.md) |

<details>
<summary><strong>Setup checks, fonts and troubleshooting</strong></summary>

The original environment used Apple silicon and Python 3.12. Some archived speech tools include Apple-specific native libraries. Use a local folder that will keep files on disk.

- Run `python3 astra.py verify` on a clean checkout. It checks file sizes, checksums and the wardrobe inventory. For missing assets or LFS pointers, run `git lfs pull` and repeat verification. Later orders can change local records.
- Setup checks the writing library, model rules and five temporary plans. If FFmpeg is absent, setup installs imageio-ffmpeg in an isolated environment. Set `ASTRA_FFMPEG` to supply a build with libass, sidechain compression, H.264 and AAC.
- Install fonts for all five scripts. The original editor used Tamil Sangam MN, Kohinoor Telugu, Noto Sans Kannada, Malayalam Sangam MN and Devanagari Sangam MN. Inspect caption glyphs on the encoded output.
- The only generation model IDs are `nano_banana_pro` for images and `gemini_omni_flash_1_2` for video. Verify availability and price in the connected account before submitting.

```sh
python3 astra.py check
python3 Astra/tools/lock_policy.py
python3 -m unittest discover -s Astra/dashboard
```

These offline checks cover planning, model controls and simulated approvals. Live generation, pronunciation, owner approval and a Drive transfer require separate checks on each order.

</details>

<details>
<summary><strong>Reference material and archived runs</strong></summary>

- `Astra/source`, `Astra/writing`, `Astra/memory.sqlite` and `Astra/portable` contain the source observations, comparison index and verified writing snapshot. Active lookups resolve against the local checkout.
- `Astra/looks`, `Astra/references`, `Astra/study`, `Astra/approved` and `Astra/runs` contain the visual libraries, historical edits and checks. The examples on this page come from the owner-selected preview collection. Archive decisions apply only to those versions.
- `Astra/study/.asr-compact` includes the local quantized Whisper weights. The optional legacy converter needs a separate full-size checkpoint.
- `studio`, `audit` and the original studio page preserve diagnostic history. Keep historical jobs and rejected batches out of new creative work.
- Check usage rights before reusing music or reference assets. Keep credentials, private approvals and new production records out of public commits.

</details>
