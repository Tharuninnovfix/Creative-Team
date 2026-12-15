# How the finished ads keep moving

[Search videos](Library.html) · [Five captioned edits](../runs/omni-five-01/Continuous.html) · [Weekly and language results](pace.csv) · [Draft scripts](scripts.csv) · [Team writing](team-writing.csv)

## What changed

The three lines used to act like three separate performances. A look, a held smile and a fresh start between lines left the viewer waiting. All five source takes began late. The new writer and director start on a meaningful syllable. The first action takes place under that syllable. One everyday observation produces a change of mind, then the invitation follows from that change. The second framing appears once, where that thought turns. A small head movement or the change in expression can do the rest.

For the short format, the biggest gain is to **leave the last few seconds unused**. In 958 short UGC recordings from 12 weeks, median duration was 7.08 seconds, median detected voice start was 98 ms and median speech activity covered 96.4% of the file. 81.1% started within 250 ms, 94.1% within 500 ms and 87.9% had no detected internal gap above 400 ms. Activity measures include some breaths and background sound. The owner’s immediate-start target is stricter than most of these medians.

A useful longer story has a concrete payoff. In [Telugu W48](https://drive.google.com/file/d/1PuSqXGFy45yDKcGoZPRWNCD5QPgzxkok/view), the coffee going cold reveals how long the chat ran. That single detail earns the transition. The last word is clipped. In [Malayalam W49](https://drive.google.com/file/d/19LEOyX0Tlka97bHG-tP_ipQQPfYBgp04/view), the speaker begins the solo-date line, pauses, then restarts it. A good editor keeps the complete thought once. The source library includes mistakes worth learning to catch.

## Writing notes for the five regions

| Language | Short clips | Median length | Voice start | Creative direction |
|---|---:|---:|---:|---|
| Tamil | 96 | 7.06 s | 98 ms | Start in the exchange. Let the reaction to one object expose what the speaker means. Keep the address and verb ending consistent. |
| Telugu | 314 | 6.86 s | 98 ms | Ask what the listener is waiting for. A small consequence can answer it. Keep the final verb clear. |
| Kannada | 191 | 7.74 s | 258 ms | Let a slight turn to the lens happen mid-sentence. Several originals open with a sound effect. Skip that lead for this brief. |
| Malayalam | 183 | 7.01 s | 98 ms | A small daily ritual can carry a personal admission. Preserve the complete verb and the brand suffix. |
| Hindi | 174 | 6.27 s | 66 ms | Give the listener a specific time or place immediately. Leave space for natural emphasis inside the sentence. |

These are examples to vary. The planner reads [regional craft observations](../source/finished-craft.json) alongside the verified original 79-script study. It can use a technique without copying the speaker, words or claims. The source footage is evidence of technique only. None of the rejected generated batches supplied a creative example.

## Why the image can feel artificial

All 958 short references were 1080 × 1920. In 955 with usable face measurements, the median face width was about 37% of the frame. Starting too tight leaves little room for movement or a closer reaction. The Tamil example has a hand moving beside a braid, the Telugu one has irregular leaf shadows and the Malayalam one has window light and blanket folds. Each gives the viewer evidence of a place and an action. A fixed smile, repeated perfect lighting and a motionless presenter undermine this effect.

Use Nano Banana Pro at 2K for a new portrait. Inspect both planned crops at normal scale, then at 100% for skin, eyes, teeth, fingers, fabric edges and the direction of the shadows. Reject waxy smoothing and missing detail before motion. Use the verified still for OmniFlash 1.2 only. Production requests 1080p. Check the new quote each time. Keep each adult presenter distinct. The existing previews remain 720p. Cropping a lower-resolution picture cannot restore detail. A new generation would need its own spend authorization.

## Recuts and QC

The editor preserves native speed and pitch, cuts both channels of the performance together and changes framing once. All five have burned-in text on frame zero and across the dialogue. Each export was decoded and compared with its uncaptioned picture at the opening and each phrase midpoint. That checks 25 frame samples across 20 caption phrases. Glyphs and audio were also inspected. Word-level pronunciation still requires native review.

| Language | Cut | First sound | Longest low interval | Check before release |
|---|---:|---:|---:|---|
| Tamil | 5.88 s | 50 ms | 130 ms | Spoken contraction of தடவை and the soft ending of சொல்லேன் |
| Telugu | 6.63 s | 60 ms | 160 ms | Reduced endings in సొట్టలు పడతాయి |
| Kannada | 5.63 s | 50 ms | 150 ms | Vowel reductions in ನಿಮಿಷದ and ಐದು |
| Malayalam | 4.92 s | 60 ms | 160 ms | Unclear brand inflection and ചെയ്താലോ. Hold for a corrected take if confirmed. |
| Hindi | 5.25 s | 80 ms | 200 ms | ज़ in पोज़. Verify against the intended word. |

First sound and internal quiet use 10 ms RMS windows at −35 dBFS on the decoded master. A separate peak-based silence test also runs. Noise can hide pauses. A quiet fricative can resemble silence. Always check by ear. The first syllable follows a short protective handle. No unintended repeated words were heard in the five. [Per-cut evidence](../runs/omni-five-01/continuous-validation.json) includes retained source frames and proof counts.

## Coverage and limits

- Checked 2,722 archived exports from [Finished Videos](https://drive.google.com/drive/folders/1LhUq0hfqWNCrxPFUmEcWsrRyFifwHaGu) and [Hima Creatives](https://drive.google.com/drive/folders/11fYZQEa5z5qKwD3L0211U3okNAE59eIy). Rechecked source hashes and decoded sound and picture samples. Four damaged H.264 keyframe reads needed a full-decode fallback. Reused the matching regional transcript, voice-activity intervals, visual records and timing where available. This is machine analysis with selective listening and visual review.
- Grouped 891 additional live files by filename, choosing 284 representatives. Checked samples and audio for all 284. Of these, 123 were Week 48, 141 Week 49 and 20 older files matched archived file hashes. The [607 linked relatives](live-links.csv) are unverified alternatives. A similar name does not establish identical audio. Separately identified 118 Week 21 links and 100 numbered creator files outside the principal roots. They are [inventory only](other-drive-links.jsonl). 108 of the Week 21 sizes overlap archived files. No missing week was filled with generated footage.
- The combined index has 3,006 exports and 2,952 distinct file hashes across 35 numbered weeks, with additional unnumbered entries. Weeks 24 and 31 are absent from this numbered index. One recording can appear in several files. The short-form comparison uses one recording per archived audio hash among named UGC entries in the five languages with usable voice activity, draft text and duration of 4–15 seconds. Its 12 represented weeks are 34–43, 45 and 46. Excluded other apps, music groups, host campaigns, guidance, general, festival and scripted presenter collections from this comparison.
- Live files used offline Whisper Turbo and a separate Silero VAD pass. Median detected onset was 322 ms in both new weeks. Median activity among detected clips was 72.3% in Week 48 and 76.6% in Week 49. These longer, mixed formats include music, graphics and spoken end tags. The results stay separate from the historical detector.
- 2,996 transcript drafts include 18 marked low confidence. Ten clips had music or effects without spoken ad copy. Reviewed 104 records individually by listening for repairs or classification. Automatic spelling and code-switching can still be wrong. [Timed evidence](transcripts.jsonl) preserves machine segments and the original readings when corrected. The opening and closing fragments in the CSV are five-word excerpts for search. Segment and word timestamps correspond to the automatic pass. Verify before editing.
- The separate [417 authored scripts](team-writing.csv) come from the [team document](https://docs.google.com/document/d/15rQ-0M4rbbcecHWGRmC5gN6LIhAndRfUaGET162vaWk/edit). No clip-to-document match is implied. Historical promises, prices, earnings and product claims have no current clearance. Keep all evidence private. This work changes local rules and reference retrieval. No model weights were trained on private material.
