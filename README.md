# Creative Team

**One script, multiple apps.** Give ChatGPT the app name and the languages. It writes the conversation once, places the name in the closing invitation, and prepares matching captions in Latin letters.

[Writing skill](SKILL.md) · [Regional guide](Astra/writing/Guide.md) · [Workflow](Astra/Agent-workflow.md) · [Review dashboard](Astra/dashboard/README.md) · [Setup](#local-workflow)

## Start in ChatGPT

Share this private repository with a teammate who has access. Their ChatGPT session needs permission to read the repository. For writing alone, attaching [SKILL.md](SKILL.md) also works. Replace the brackets below with the app name.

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

| Language | Code | On screen |
| --- | --- | --- |
| Telugu | TE | Tenglish with an outlined pink keyword |
| Tamil | TA | Tanglish with a pink opening bar and moving emphasis |
| Kannada | KN | Roman Kannada with a mint accent on charcoal |
| Malayalam | ML | Roman Malayalam with teal emphasis on cream |
| Hindi | HI | Hinglish with an italic face and pink underline |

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

The original [five agent definitions](.codex/agents) and [operator instructions](AGENTS.md) are preserved. For a new order, explicitly request the current app and Roman captions as in the example above. Older examples and archived batches refer to the original campaign. Keep their historical decisions separate.

1. Complete independent script review and the timed native read. Verify the current app name, product facts and scope.
2. Follow the [production steps](Astra/README.md) for casting, still review, the eight-second take and provider checks. Use the chosen campaign name in the closing direction. A link or script request never authorizes spending.
3. Compare the actual speech with the script. Check the first frame, continuity, lip sync and complete ending. Render the Roman captions locally, then review the finished master.
4. Use the [dashboard](Astra/dashboard/README.md) for the owner's decision. The approved master produces portrait 1080×1920, square 1080×1080 and landscape 1920×1080. Each set counts as one original. Verify delivery at the authorized destination.

### Large files

GitHub imported the source and history. The original Git LFS archive is separate. The team needs its authorized local assets for full production and historical playback. With a complete local copy of the original project, restore matching pointers only. The tool checks every copied file against the manifest and leaves the source alone.

```sh
python3 studio_setup.py --restore-from "/path/to/complete/team-checkout"
python3 astra.py check
python3 astra.py verify
python3 Astra/tools/test_regional.py --render
```

The render test uses temporary synthetic frames and noise. It cannot certify spoken pronunciation, live account access or a real upload. Use a connected provider and a verified destination for live orders.

---

Built on the team's [original workflow at revision 3433613](https://github.com/krishnan-crypto/hima-reels-regional-studio/tree/3433613f1993bd15acb03e0839afd87588f3b5e0). The [agent checksums](agent-checksums.json) cover all five role files and AGENTS.md.
