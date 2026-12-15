# Astra regional studio · Project history and decisions

This handover covers the conversation from the first request to rebuild the automation through the request for a private, installable GitHub project on 15 December 2026. It summarizes the decisions, experiments, failures and unfinished work. The [current corrections](Astra/Corrections.md), [active policy](Astra/source/active-policy.json) and signed-off version of each item govern a new order. Earlier approvals and rejected experiments are historical evidence.

## 1. Why the studio was rebuilt

The owner had tried Creative Automation and Innovfix Reels Studio, also called Fix Reel or Fixer Studio. The videos often departed from the script, the presentation felt artificial, and extra agents could start unexpectedly. The request was to study the old projects, original manually made Drive campaigns, winning spreadsheet, reference books, script libraries, styling, prompt techniques and Higgsfield history. The owner mentioned the Bell regional writing project for context and then explicitly chose an independent rebuild. Old agents and automation should never initiate work here.

The intended experience is a short request giving the app, audience, language mix, count and purpose. Two people can refine the result. A typical order might ask for 30 Tamil videos. The owner also asked about 1,000 scripts and then 1,000 videos. Astra separates planning capacity, writing quality, rendering cost and actual delivery. An allocation test cannot establish that a thousand videos were generated or approved.

A public GitHub skill was initially proposed, then deferred while the work was rebuilt. The latest direction is a private, transferable project with its working assets, roles, prompts, policies and setup included. The owner named the GitHub account associated with the Krishnan browser profile. Confirm the authenticated GitHub login before sending private material. Do not publish or invite collaborators automatically.

## 2. Evidence and what “training” means

The old generated sets were rejected as a model of good creative work. Later praise of individual techniques was recorded narrowly. Never reuse rejected drafts to generate new ideas. Keep historical wording for overlap detection and operational diagnosis. The original human-made work supplies technique, provided the source is verified.

| Evidence | What the records establish | How to use it |
| --- | --- | --- |
| [Writing guide](Astra/writing/Guide.md) and [verified rows](Astra/writing/verified.json) | 79 owner-designated winners. Tamil, Telugu, Kannada and Malayalam have 16 each. Hindi has 15. The set contains 51 solo UGC examples, 15 voiceovers and 13 split screens. | Learn how an opening earns its reply. Pair two observations from the same language. Keep claims and phrasing original. |
| [Coverage](Astra/coverage.json) and [lesson index](Astra/writing/lessons-index.json) | 10,613 archive records, 9,734 distinct texts and 612,919 comparison fragments. This larger pool includes previous drafts, bank material and machine transcripts. | Prefer the lesson index. Revisit full originals when requested or when a writing problem remains unresolved. A text match can flag repetition but cannot prove originality. |
| [Finished-video study](Astra/study/Findings.md) | 2,722 archived exports plus 284 representatives from later Drive checks. 3,006 entries, 2,952 distinct file hashes and 35 numbered weeks. There are 2,996 transcript drafts, 18 marked low confidence, and 417 separately authored texts. | This was machine analysis with selective listening. The study records 104 individual listening checks. Other links and alternate exports were catalogued separately. It is unsafe to assume every alternate was watched, matched or saved locally. |
| [Short-form timing](Astra/study/pace.csv) | 958 short recordings across 12 sampled weeks. Median duration 7.08 s, onset 98 ms and detected voice activity 96.4%. | Use these as craft observations. Noise and breaths can trigger a detector. A fluent human must resolve uncertainty. |
| [Visual policy](Astra/source/owner-visual-direction.json) and [styling review](Astra/source/Styling-review.md) | The first selector held 500 options. The owner approved 55 and left 445 unmarked. A separate facial review had 20 approvals among 138 options, including 11 video-linked and nine other stills. | These are selection counts across two reviews, with possible overlap. Unmarked items have no negative label. Learn expression, styling and fit without reproducing identities. |

Astra learns through saved observations, indexed source material, versioned decisions, prompts, feedback and tests. The planner gives reviewed observations a mild preference while continuing to explore alternatives. No generative model was fine-tuned on the private data. The included local speech-recognition weights help analyze audio. The image and video models run on Higgsfield.

## 3. How the writing changed

1. Early drafts sounded generic. The owner repeatedly asked to reconstruct the writer first and questioned whether the 79 winners had actually influenced the writing. Tamil was the weakest area. Random objects, food, a book or an unsupported opening such as “சும்மான்னு சொன்னேன் தெரியுமா?” left the invitation unrelated to the premise.
2. Write like one regional speaker addressing one listener. Start inside a real exchange. A concrete question or observation leads to a reply, admission or turn that makes the invitation feel earned. Preserve the relationship, register and verb endings. Draft in the spoken language and record a natural Roman reading. Do not translate one master line five times.
3. The owner wanted the closing to mean “come talk to me on Haima.” Keep it personal and short. Naming a call feature is optional. Avoid extra instructions, unverified promises, irrelevant annotations and a rushed list of actions at the end.
4. Begin on the first frame. The original ten-second experiments gave way to exactly eight-second takes. Aim for 7.3–7.9 seconds of connected native speech. Let the opening move quickly and leave roughly the last two seconds for a relaxed closing. A fast Tamil take with 16 words once retained only six seconds. That was a timing lesson, never a universal word quota. Add a relevant thought at writing time when needed.
5. Use one first idea per language before scaling. Check the listener, scene, surprise, language, source observations and overlap. A changed line gets a new version and fresh independent review. The current foreground session writes and revises every original. The stored regional-writer role cannot self-start or take over authorship.

## 4. Direction, casting and the model decision

The owner asked for a creative director who could write precise prompts and an editor responsible for the visual turn. Direction begins with the conversation and the imagined response. Lock the exact words before composing still and motion instructions. Retain each approved presenter's appearance within that concept and its repairs. Give the next original a distinct fictional adult presenter.

- Early multilingual drafts exposed speech problems with Seedance. The owner rejected those results and prohibited further use of that model. Use only **Nano Banana Pro** (`nano_banana_pro`) for stills and **Gemini Omni Flash 1.2** (`gemini_omni_flash_1_2`) for motion. No automatic routing or model substitution. Verify the live request, quote, canonical returned model and actual job ID. Hold any unresolved mismatch. Historical provider records confer no permission.
- Inspect a 2K vertical still in both intended crops before using its verified job ID to start one 9:16, eight-second motion take. Target 1080p for the current workflow. Check eyes, mouth, hands, fabric, skin texture, shadows and stability. Block damaged or plastic-looking results.
- The owner liked the natural ease of a seated daylight shot and disliked fake warmth, incongruous backgrounds and a chapati prop. Use believable Indian homes, neutral or cool light and ordinary phone exposure. Start the conversation directly. Use a small reaction instead of a staged task.
- The owner preferred evening conversation, a soft husky delivery where appropriate, natural eye-level handheld movement, and a mix of younger and mature adults. Plan roughly 60–70% night scenes, with 65% as the working target. Keep a clear, attractive face, long hair and fresh styling. Retire the disliked Kannada look and the weak Telugu costume treatment. Do not transfer anyone's identity.
- The owner asked for more glamorous, fitted styling and more consistent coverage of the waist and hips in the wider shot. The current brief specifies a broad open neckline, visible natural cleavage, secure opaque tailoring and natural proportions. Keep hair, drape, hands and captions clear of the intended fit. The editorial starting mix per ten originals is five defined fuller-bust looks, three leaner moderate looks and two softer rounded looks. Vary the frame independently of the neckline. Inspect motion as well as the still.
- The owner requested at least 500 references, then a selectable gallery. When one browser showed zero selections, exporting from the original gallery preserved the actual marks. Whole looks, facial styling and garment approvals have separate scopes. The wardrobe catalog records 65 selected garments and 20 suggestions. Suggestions remain pending.
- The Tamil opening, handheld feel and music in the later night example were well received. Its invitation sounded rushed. Preserve those craft lessons only. No generated clip becomes a new identity, script template or source of factual claims.

## 5. Editing and independent checks

The first tests exposed delayed starts, gaps, repeated words, captions on only one file, yellow highlights, then overlapping Telugu and Hindi captions. The owner liked the stronger editing and asked for a quick visual emphasis at the change of thought.

- Listen to the take before captioning. Aim for sound within 100 ms and investigate gaps longer than 210 ms. Cut confirmed dead air and accidental repeats from picture and sound together. Preserve intentional regional emphasis, natural speed, pitch and complete syllables. Keep a clean take intact. Hold cuts shorter than seven seconds for writing or performance repair. Never use filler or a freeze to stretch them.
- Keep two framings. Capture one naturally moving medium master. The editor makes one small four-frame punch-in at the turn and holds the tighter reaction through the last syllable. Keep both eyes centered and shoulders balanced. The performer does not simulate a zoom.
- Render one native phrase-caption layer locally with FFmpeg and libass. Use white text, dark outlines and pink highlights (`#FF66AD`). Start on frame zero and inspect decoded frames in every MP4. Check glyphs, line breaks, overlap, transitions, sync and the last word.
- Match romantic instrumental or karaoke music to the spoken language. Shuffle within that language, balancing about six originals per eligible track. Thirty originals in one language need five suitable tracks. Source more when short. Mix once under the voice and preserve that mix in all sizes. Separate audition rights from commercial clearance.
- Independent final QC first hears the words without reading the script, then checks every cue, pronunciation, brand, lip sync, complete ending, framing, wardrobe, motion and caption. Log concrete issues with times. Correct captions cannot clear incorrect speech. Keep unresolved pronunciation for a fluent listener. Fix the earliest failing stage and recheck the changed version.

## 6. Order history and spending decisions

The conversation included these authorizations in sequence. They were per-order ceilings. They cannot be added up as a payment ledger or used as today's provider prices.

| Order | Credit ceiling | Decision or outcome |
| --- | ---: | --- |
| First five-language test | 150 | Five 480p drafts. The owner rejected the early model choice and requested a rebuild. |
| Five-language rework | 125 | Use the two specified models and local captions. |
| One Tamil example | 34.5 | 1080p, no paid retry. Owner then selected eight seconds as standard. |
| Five eight-second originals | 140 | Hindi and Malayalam blocked. Owner kept only the three completed videos. |
| Five fresh originals | 140 | Four passed the owner's review. Telugu was excluded. Preserve existing approved files and hashes. |
| One improved Tamil example | 28 | Opening and music praised. Simplify the close. |
| Five more originals | 140 | Tamil and Hindi casting preferred. Other casting and wardrobe needed revision. |
| Five new originals | 168 | Included one replacement for a confirmed block. |
| Ten new originals | 336 | Two per language, up to two fresh replacements. |
| Five new originals | 150 | Up to five extra stills, no video retries. Caption overlap and more reference selection followed. |
| Tamil after reference selection | 28 | No retry. Stronger application of the visual brief requested. |
| Further Tamil preview | 30 | One replacement portrait allowed, no video retry. |
| Latest five-language order | 168 | Included one full replacement. The owner specifically requested Kannada and Malayalam repairs. |

The owner subsequently asked to stop interrupting routine work for every quote. A new video order directs ordinary work within its scope. Obtain live quotes, plan one replacement, protect the budget for remaining originals and obey explicit limits. A confirmed failure can receive two corrected attempts at that stage. After the third failure, stop that item and ask about any further generation. Keep unrelated items moving. Resolve ambiguous submissions by job ID before resubmitting. Never buy credits, change a subscription, bypass a provider block or assume a missing payment proves a refund.

## 7. Last five-language batch at handover

The [review register](Astra/runs/five-09/review.json) contains four edited previews and one blocked item. Two require a native check, two are held and none were approved in this batch at the handover. Earlier [approved edits](Astra/approved/approved.json) are separate.

| Item | Retained duration | What happened and what remains |
| --- | ---: | --- |
| Tamil TA01 | 7.0417 s | The speaker lingers on a call to hear the other voice. Confirm அப்புறம்னு at 1.45–1.92 s and the conversational wording. |
| Telugu TE01 | 6.2083 s | A joke and who laughs first. The first word నువ్వు sounds shortened. Hold for a longer, clearer performance. |
| Kannada KN01 | 7.5833 s | Work calls contrasted with wanting to talk after work. The repaired edit retained the last vowel. Confirm ಹೈಮಾದಲ್ಲಿ at 6.65–7.04 s and the other contractions. |
| Malayalam ML01 | No take | The revised mistaken-wave story reached motion. The provider blocked the take. Three replacement portraits failed the required dress cut. Stop before any new generation. |
| Hindi HI01 | 6.125 s | A voice-based naming game. The speaker says पे in place of पर around 5.42 s. Hold for wording and duration. |

The [cost record](Astra/runs/five-09/cost-summary.json) separates 156 credits in submitted quotes from 130 in recorded payments. Thirteen portraits at two credits and five attempted motions at 26 explain the quotes. Four motion payments and thirteen portrait payments explain the recorded amount. The blocked job has no payment line. Its refund status is unverified. Twelve credits of the original 168 remained uncommitted on the quote basis.

## 8. Final operating sequence

| Stage | Responsibility and evidence |
| --- | --- |
| Intake and planning | The foreground production manager and Master Brain parse the app, audience, output, count, language split, time, order scope and available budget. A status question, file open or script request cannot launch media jobs. |
| Writing and review | The current writer uses the indexed lessons. Local checks run before independent `astra_script_qc`. Rejects return to the same writer. Version the result and bind actual reviewer evidence. |
| Direction | A kept production version and timed native human read precede casting and prompts by `astra_creative_director`. A separately authorized AI-reviewed preview stays private and separate from human production records. |
| Generation | The foreground controller verifies the provider, model, quote and packet, submits once, checks the returned still before motion and reconciles jobs. Only that controller can spend. |
| Editor and QC | Local tools cut, caption and mix. `astra_final_qc` inspects actual audio and picture. Human playback and owner acceptance remain distinct from technical checks. |
| Dashboard | Register the exact checked 9:16 master, version, SHA-256, review result and notes. `astra_dashboard` audits the queue. It cannot approve, spend or publish. Rework notes stay local. A new cut needs a new review. |
| Delivery | The owner's **Approve and submit** action starts the three exports. Verify the files and send only to the selected private Drive destination when authorized and connected. Keep pending work resumable. |

The owner's last dashboard instruction superseded an earlier request to create every ratio as soon as editing finished. A known mismatch, short edit or provider block cannot be waived by selecting a batch. A qualified listener can resolve an uncertain reduction on the exact reviewed clip. The dashboard allows selection of ready items, individual change requests and per-version decisions. It was designed for batches such as 100 approvals yielding 300 files.

The vertical V master stays byte-identical at 1080 × 1920. The S file is 1080 × 1080 and H is 1920 × 1080. Preserve the sharp portrait and captions over a soft background extension. Copy the audio packets. Check dimensions, time, frames, checksums and receipts. The [dashboard guide](Astra/dashboard/README.md) describes the local server and verified Drive handoff. With no authorized destination or connection, keep a queue. Do not guess the week, overwrite a different file, expand sharing or grant approvals from the archive.

## 9. Private distribution and next use

The final request expanded from a Markdown history and private source backup to the complete project including assets, writing data, roles, direction, model settings and a usable handoff. The initial file inventory counted 34,893 files and 6,577,257,189 bytes before packaging, including disposable runtime caches. The repository inventory should distinguish actual file bytes, Git objects, deduplicated Git LFS storage and remote verification.

Use the [installation guide](README.md) for a new checkout. A recipient supplies their own authorized Higgsfield connection. No account, access token, private login, credits, third-party usage rights or model-provider weights transfer with Git. Public access was never requested for this version. Keep the complete archive private. Existing holds and historical decisions are evidence only. New work begins with a fresh request and ends with a decision on its own checked master.
