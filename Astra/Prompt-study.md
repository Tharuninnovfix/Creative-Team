# Why the presenter kept looking familiar

[1,000 reference images](References.html) · [30 casting directions](Studio.html#2) · [Prompt counts](source/prompt-study.json) · [Scale test](scale-test.json)

## Two sources of repetition

The earlier Astra planner combined six face outlines with five other descriptions by moving both lists forward one step at a time. After 30 positions both lists returned to the beginning. Changing the batch name shifted the starting point. It did little to expand the underlying cast.

The older image archive also leaned on recurring instructions. Of the 65 owner-selected looks, 26 had a complete stored image prompt and 39 had a wardrobe excerpt. Comparing the 26 complete strings yielded just 17 distinct prompts. Nine looks shared the exact same 5,220-character prompt, including R002, R005, R032 and R036. Another two shared a second prompt. The nine-look group repeatedly specified a similar age, long loose hair, eyes and selfie treatment while asking for fresh faces and matching several other visual elements. A change in the supplied dress could therefore leave the overall impression familiar.

This is evidence of repeated instructions. It cannot prove which faces the model repeated or whether one image performed better. None of the rejected video batches informed the study.

## What to keep from the structure

| Observed approach | What was useful | Change in Astra |
|---|---|---|
| The recurring selfie prompt worked through appearance, proportions, garment, pose, crop, room, light and camera texture. | It specified what needed to stay visible in dim light. | Start with a situation and a reason to move. Choose the camera position for that action. Leave the original face and pose behind. |
| R023 connected an individual face and hairline to a physical task in a room. | A hand occupied with something real made the pose understandable. | Give a prop a job. Delete it if removing it makes no difference. |
| R026 and R027 described different combinations of face, cut of hair, material and setting in fewer than 800 characters each. | The outer contour read quickly. | Check the presenter in silhouette, then compare internal features without relying on makeup or hair. |
| Some records concerned local photo corrections. | They made it clear which visual details should stay continuous during repairs. | Reserve continuity for later shots or repairs to the same approved concept. Begin a new concept with an original adult presenter. |

A vocabulary check found lighting terms in 26 full prompts, camera terms in 24, framing terms in 21 and expression or gaze terms in 10. These are keyword counts, sensitive to spelling and phrasing. They do not score quality or distinguish positive instructions from exclusions. Excerpts were excluded from these counts. The [audit code](tools/prompt_study.py) reads private originals locally and exports only counts, lengths, reference IDs and section order.

## The new direction

**Start with what just happened.** A woman has been trying to fold a neat paper boat while rehearsing a difficult question. She slides the boat into frame because it is easier than saying the first word. That choice motivates a tabletop, a camera height, a direction for her eyes and a pause. Only then choose the light and style.

**Design the cast independently.** Vary outline, cheek structure, eyes and brows, nose, mouth, and chin. Keep telling details believable. Give the performer one revealing physical beat. The planner keeps a record across languages, distinguishes hair and makeup from face design, and pairs an eligible garment with a construction detail. A reference observation is a question for the director. Discard it whenever it fights the script. Keep the wardrobe reference out of the presenter identity.

**Read the picture before motion.** Compare the actual stills without relying on the names, clothes or ages in the brief. Ask whether two would still look different with identical hair and lighting. If a near match remains, change the face design or recast. Check anatomy, fit, exposure, natural expression and action readability. Only then carry the approved still into that concept’s performance and repairs.

## What the numbers mean

The 1,000-image gallery comes from the local Higgsfield account archive. It covers February through November 2026. It excludes the 460 previous wardrobe candidates and the 20 newer suggestions. I screened 1,300 preview images after filtering metadata and reducing visually similar compositions. Each kept image has an independent job ID and distinct file hash. This collection is for studying visible decisions. It does not establish 1,000 different people, rights or exact ages.

There are 90 hand-written visual observations. The rest are available for visual comparison. Only the selected garments and later explicit choices are eligible for the Haima wardrobe planner. The gallery itself cannot authorize a garment, likeness or production frame.

A dry run allocated 1,000 briefs across 34 batches and five languages. It used 60 eligible base garments with 1,000 garment and tailoring combinations. All face designs differed in at least four of six descriptive groups. This is a test of written variation. Real images can converge despite distinct descriptions.

The current code has 2,197 face designs and 20 suggested construction details per eligible garment, with tighter limits for some scene mixes. It holds if a compatible unused design runs out. These are finite planning resources. When a pairing looks unnatural, revise the garment and styling together. Keep the production comparison roster intact.
