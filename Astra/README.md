# Astra regional production

[Install or check a new checkout](../README.md) · [Conversation history](../PROJECT_HISTORY.md) · [Final Approval dashboard](dashboard/README.md)

[Current owner decisions](Corrections.md) apply at every handoff. The current session alone writes copy. Use the saved lesson index by default. Keep the full archive for requested study or a specific unresolved writing question. Read the shared controls before directing or checking media. Approval precedes final three-ratio packaging.

[Owner-approved cuts](approved/Approved.md) · [Current visual direction](source/owner-visual-direction.json)

[Agent workflow](Agent-workflow.md) · [Open production](Production.html) · [Choose writing](Writing.html) · [Writing craft](writing/Guide.md) · [Casting observations](References.html) · [Offline evidence](production-test.json)

[Finished footage study](study/Library.html) · [What changed](study/Findings.md) · [Five captioned review cuts](runs/omni-five-01/Continuous.html)

## How the team uses Astra

Tell the current session the audience, language mix, volume and desired result. For example, “Write 30 Tamil invitations for [app name] for adults unwinding after work.” Add “develop the selected scripts” when you want direction. Ask specifically before production. A writing request stops with writing. This local system has one operator session. The Master Brain writes the dialogue and coordinates three read-only specialists when an agent workflow is requested. No background workers, schedules, account calls or uploads start on opening the pages.

The first operator checks the regional meaning, performs the timed read and records corrections. The second watches the complete edits independently and checks them against the approved script. The owner can be one of those two people. Their final decision is separate from any permission to spend. The operator running Codex can import the exported decisions, maintain the files and execute the commands below. The Final Approval dashboard records the owner’s decision on the checked master. Other planning or review forms cannot start a delivery.

## How the master brain learns

The owner identified all 79 originals as winners. [Verified hashes](writing/verified.json) bind the original rows to the private source snapshot. [Structural annotations](source/structure.tsv) and [observations](source/lessons.tsv) record the hook, listener need, turn, original ending and risks. These labels are editorial interpretations. The 51 UGC examples supply solo opening patterns and regional length quartiles. The 15 voiceovers and 13 split screens can teach a second structural move. Use one adult speaker, one imagined listener and one short personal invitation to talk on Haima. Never lift a promise, face or line from a reference.

Each slot pairs two observations from the same language. The planner rotates hooks, motivations and source pairs. An optional exercise varies the moment, imagined reply and change in the speaker’s thinking. The local preference score for a row is (2 + keeps) / (4 + keeps + revisions + rejections). Each latest writing decision affects both cited observations. This is a weak preference signal. The planner keeps exploring other rows. Native corrections and final owner notes are surfaced separately with their scope. Do not infer that an actor, language or hook caused sales. Future performance learning needs measured outcomes tied to the exact version and comparable audience, spend and period.

The [text index](coverage.json) measures rare six-character overlaps across 10,613 archive records. The parallel regional text is comparison material only. A close match, a previously declined line, a repeat in the same request or an unverified read puts work on hold. Comparisons miss some paraphrases. Ask whether the same scene, listener and reveal survive if you remove the brand. If so, rewrite the thought. Keep the rejected sets retired. The generative model has not been fine-tuned. Native writing, creative judgment and provider calls happen in the active session.

## 1. Request and writing

Run the examples from Astra. Use a new request name. This version handles ten-second sources targeting approximately eight-second edited originals for the selected app. Language codes are ta, te, kn, ml and hi. Large jobs use up to 1,000 slots per language and 25 per batch.

```sh
python3 tools/production.py start evening "Adult Tamil listeners" "Conversation after work" ta=30 --app "Your App"
python3 tools/production.py status evening
```

Read writing/requests/evening/request.json, handoff.json, ta.json and ta-001/plan.json. Start with one idea per language to establish the voice. The creative director describes a private moment, the listener’s likely reaction and why seeing the speaker matters. The writer uses the current session to fill draft.txt in the batch folder. Keep two lines per entry. The first is ID|two reference codes|unique title|first beat|second beat|third beat. The next is the matching Roman reading in three phrases separated by vertical bars. Keep the assigned IDs and references. Put [APP] exactly once in the third beat of each line. Follow the [writing skill](../SKILL.md). Save earlier work separately before revisions. Check one batch before writing the next.

```sh
python3 tools/production.py review evening ta-001
python3 tools/production.py status evening
```

Open the resulting batch Writing.html. Its Production link opens its own regional review. Use the current order, part, identifiers and exported filenames. The earlier round-01 examples are historical. Record independent script QC as described in [the workflow](Agent-workflow.md#production-evidence-files) before direction. A writing keep covers the exact version alone.

## 2. Human read and creative direction

Export the owner’s marked choices from Writing. Import them and reopen the updated Production page. The creative director supplies the event, listener, reason and intended delivery. The regional reviewer checks the words and Roman reading, listens for the brand and times the entire read with the page stopwatch. Export one read at a time. A reviewer can request revisions even before a keep. The JSON forms are a fallback for offline review. Keep the original blank forms separate from completed copies.

```sh
python3 tools/production.py choices evening ta-001 "$HOME/Downloads/current-choices.json"
python3 tools/production.py native evening ta-001 "$HOME/Downloads/regional-TA01.json"
python3 tools/production.py direct evening ta-001 evening-v1 TA01
```

Only direct assigns a presenter in this workflow. Review writing/evening-v1-direction.json. The exact first 15 versions have individual staging suggestions from [acting notes](source/acting.tsv) and [settings](source/setting.tsv). For new writing choose a verified same-language original film gesture and adapt it to a single voice. Fill space, first_frame and beats for the three spoken cues. The video uses exactly two framings, a medium shot followed by one closer reaction. Keep the camera note in the motion prompt. Set first to the first action and change to the remaining two separated by a space. Match the assigned light, garment and setting. The actor should be listening or deciding something between phrases. Keep lips visible. Avoid extra speech, complicated props and movement unrelated to a line. Preserve the approved voice, words and pronunciation. Recheck the actual contact board for recurring faces. Distinct descriptions alone cannot ensure distinct people.

```sh
python3 tools/production.py compile writing/evening-v1-direction.json
```

The run folder contains the brief, prompts, exact approved read and order form. Use the compiled item ID, for example TA01. Copy order-form.json to image-order.json, narrow versions to selected items and add actual product evidence, the permission record and confirmation of the selected campaign name and its store spelling. Never invent a person, read or receipt.

## 3. Image and video

The local code prepares and verifies packets. The foreground session uses the connected Higgsfield tools to perform authorized generation. [Model snapshot](source/provider-check.json) is for rehearsal. Recheck current schemas and media roles with models_get. Use **Nano Banana Pro** (nano_banana_pro) for every generated image and **Gemini Omni Flash 1.2** (gemini_omni_flash_1_2) for every video. The policy covers previews and rerenders. Never use automatic routing, Seedance, or alternate models. Refuse any substitution. Verify exact returned job IDs with find_assets_by_id and record the catalog model_id in the model field. Preserve a different raw status label separately and stop if catalog evidence is missing or contradictory. The exact approved image job supplies start_image. Preserve the ten-second source duration, vertical framing and native speech; target an approximately eight-second finished edit. Hold if capabilities change.

```sh
python3 tools/delivery.py evening-v1 TA01 preflight image image-order.json
python3 tools/delivery.py evening-v1 TA01 reserve image image-quote.json
python3 tools/delivery.py evening-v1 TA01 bind image "$IMAGE_JOB"
python3 tools/delivery.py evening-v1 TA01 receive image image-receipt.json
python3 tools/direct.py board evening-v1 runs/evening-v1/media/TA01/image/still-form.json
```

Execute these individually. Between preflight and reserve, estimate_image_cost or estimate_video_cost on the exact packet params. Complete a copy of the returned quote-form.json with the current schema check, actual estimate receipt, credits, approved item cap and scoped authorization. Check cumulative cost against the authorized batch budget. A reservation is exclusive. Immediately after reserve, and only with live permission, pass the packet params once to generate_image or generate_video. Bind the returned job ID immediately. Wait with jobs_wait and verify the asset and effective settings. On uncertainty reconcile the existing job from provider history. Never auto-retry. A failed or rejected generation needs a separately authorized repair run. Preserve the original and use revision_of only for that same assignment.

Use [the receipt shape](source/receipt.json) for the authorized local original. Check the SHA-256 of the file, the completed job and settings against the provider response. The local program checks consistency of supplied evidence. It cannot authenticate a person or contact the provider independently. For images inspect the comparison page and fill a copy of still-form.json as video-order.json. Compare earlier and current faces side by side, even across languages. Record specific differences, rights, adult appearance, fit, lighting, scene and continuity. Hold uncertain lookalikes. Repeat the same quote, reservation, submission and receipt sequence for video.

```sh
python3 tools/delivery.py evening-v1 TA01 preflight video video-order.json
python3 tools/delivery.py evening-v1 TA01 reserve video video-quote.json
python3 tools/delivery.py evening-v1 TA01 bind video "$VIDEO_JOB"
python3 tools/delivery.py evening-v1 TA01 receive video video-receipt.json
```

## 4. Edit, final QC and owner decision

Transcribe the take from actual playback. Transcribe heard_cues independently before comparing them to the script. Check the brand, vowels, endings, final breath and any added or missing words. Record a specific pronunciation_note and all speech checks. In cut-form.json enter the listener, transcript, clean picture check and trim. Supply measured cue intervals in seconds relative to the trim. Set turn to the conversational change. On new material, direct the very first syllable on frame one. Use the ten-second generation slot as the source ceiling, with an approximately eight-second finished edit target. Trim only unused tail, silence and confirmed accidental repeats without cutting speech. Do not fill time with poses. Preserve original speed and complete pronunciation. Request a separate timed rewrite if a fixed duration is essential.

The editor cuts picture and audio together at 24 fps. It keeps short breath handles, changes framing once and remaps the matching Roman captions to cover the edit from frame zero. For accidental repeated words, supply the unaltered transcript, heard_cues, timed_words as [start, end, word, confirmed_surplus] arrays relative to the trim, no_extra_speech false and repeat_only_confirmed true. A listener must mark each surplus word. Only adjacent repeats of up to five words whose removal restores the locked text qualify. Resolve unclear duplicates or other mismatches in a new review. After any repair listen again to the actual cut.

The editor blocks missing caption samples, late starts and residual low-level intervals above 210 ms at −35 dBFS. Inspect speech when background sound hides a pause or a soft consonant triggers a hold. Use two framings and inspect the cut points for body jumps and missing syllables. Portrait, square and wide share the captioned portrait master. Check the actual glyphs in each layout.

```sh
python3 tools/delivery.py evening-v1 TA01 edit cut.json
python3 tools/delivery.py evening-v1 TA01 playback cut01
```

Complete the independent cut review in final-qc.json and the second listener’s playback record. Listen without captions first. Resolve pronunciation by ear, then inspect the Roman caption text and the complete invitation. Keep each earlier attempt. A local owner form is historical evidence only.

For each new master, mix once with an eligible language-matched track. Have independent final QC watch and listen to the exact mixed portrait, documenting its version, hash, speech, captions, ending, framing, rights and realism. Register the checked mix and its report through [the dashboard](dashboard/README.md). Keep uncertainty, defects and blocks visible. The dashboard records the owner’s **Approve and submit** action before the V, S and H files are made. Check the receipts before claiming Drive delivery.

## Verification and privacy

Run `python3 tools/writer.py` to rebuild the first review. Run `python3 tools/test_writer.py`, `python3 tools/test_production.py`, `python3 tools/check.py`, `python3 tools/check_read.py` and `node tools/test_writer.cjs` for regression checks. Tests use disposable simulated records. The [casting test](scale-test.json) measures design combinations only. The production test exercises planning volume and one real local edit on synthetic media. Neither predicts live output quality. Keep original snapshots, wardrobe, private job IDs, assessment forms, generated media and the local database private. The active writer, director and music tools resolve the bundled sources from this checkout. Archived research scripts can still refer to their original Mac.

## Music rotation for new masters

The creative brief records demand in music-needs.json. Count each original once and round up the number of originals divided by six for each language. Select mood-matched recordings, confirm their language and source, and record the eligible keys. Flag missing tracks until the team supplies approved files. Rights for private listening and publication stay separate.

Use tools/music_rotation.py and the mix function in tools/private_mix.py for the portrait before dashboard review. The standalone historical export command is reserved for previously approved work with an explicit batch JSON path. The JSON supplies batch (a unique name that also seeds the shuffle), week, serials (approved original serials) and eligible_tracks (keys in approved/music/tracks.json). The editor saves rotation.json and reuses each portrait mix across all three sizes. A shortage produces needed.json before rendering. Keep the existing historical mix plan unchanged.

For new work across all five languages, generate exactly 10 seconds. Aim for about 8 seconds after removing gaps, unused tails and confirmed accidental repeats. Keep a clean performance up to the full 10 seconds when it fits naturally. Preserve every syllable at recorded speed without padding.
