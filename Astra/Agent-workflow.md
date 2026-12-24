# Astra agent workflow

[Current owner decisions](Corrections.md) apply at every handoff. The current session alone writes copy. Use the saved lesson index by default. Keep the full archive for requested study or a specific unresolved writing question. Read the shared controls before directing or checking media. Approval precedes final three-ratio packaging.

[Production desk](Production.html) · [Operator guide](README.md) · [Controller](tools/controller.py)

The main session owns the user request, production planning, version history, feedback memory, spending and provider calls. It starts only the requested work. The three active production specialists are read-only. The five original role files remain intact. The foreground session writes new dialogue. The regional writer definition remains available for compatibility, and the dashboard specialist audits receipts separately on request. The local editor is a program. It uses the Roman cues from the same reviewed script version. Their instructions live in the workspace .codex/agents folder. An installed role definition does not run when a page opens. No separate controller process or scheduled agent is needed.

| Specialist | Input | Must return | Stop if |
| --- | --- | --- | --- |
| astra_regional_writer | Historical regional writer role | Compatibility with prior evidence | The foreground session handles new writing |
| astra_dashboard | Approved master, owner record, exports and receipts | Verified delivery or pending files | Missing approval, mismatched version or incomplete upload |
| Foreground writer | Request, regional plan, corrections, original observations | Native script in three beats and a Roman reading | Missing product evidence for a claim |
| astra_script_qc | Exact version, source notes, comparison flags | Independent verdict and repair note per version | A repeated idea, unnatural speech, unsupported promise or incorrect reading |
| astra_creative_director | Cleared words, selected garments, original film lessons | Opening image, two camera framings, unchanged dialogue, edit notes | Unresolved feedback, changed speech or missing clearance |
| astra_final_qc | Actual video and audio, exact target words and export evidence | Observed issues and timestamps, or a hold for missing evidence | Missing speech, drift, unsafe claims, truncated ending or unreadable captions |

## Run order

1. Start with the current command in [the order guide](README.md#1-request-and-writing), including --app. Read the generated handoff.json and [writing skill](../SKILL.md). Write the requested lines personally in the current session. Save them to draft.txt, then use production.py review on the active batch.
2. Collect the independent language review in script-qc.json with the controller's agent metadata. Keep failures in earlier version files. Run controller.py NAME check after all assigned scripts have been reviewed. Revise failed items personally. Require a new verdict on every changed version.
3. For production, use the owner choice and regional timed read from the operator guide. The director receives the approved version. Fill the direction file and compile, then use delivery.py for still approvals, motion, editing and playback. The final reviewer inspects actual video and sound before a second human checks playback. Require a separate owner decision. The AI cannot supply either human signature.
4. For an explicitly authorized draft test only, create a separate scope file declaring the run, IDs, per-item limit, total cap, permission and human_approval false. Run controller.py NAME cast SCOPE. Give the director that preview brief. Save the returned items with the assigned versions in direction.json. Run controller.py NAME packets --kind image. Only Nano Banana Pro images and Gemini Omni Flash 1.2 videos are permitted. Estimate each packet against the live schema. Keep the returned quote references and the fingerprints of the exact parameters.
5. Run controller.py NAME reserve QUOTES --kind image once. Use --kind image on bind and terminal. Verify the catalog model ID per job. Review each actual still and write approved-stills.json before repeating the sequence with --kind video. Video reservation includes the committed image total. Submit only those quoted parameters in the current chat. Record returned job IDs using bind, wait for all terminal outcomes and record them with terminal. Use report with --kind video to record independent review. Never reuse or silently substitute a model, even for repairs. No charge occurs from these local commands. Never retry a lost provider response without resolving it. Never reuse a previous budget or an editor's decision.
6. Keep preview evidence outside the production approval log. Do not use generated demos as fresh creative reference material. Operator feedback can inform the next revision.

Run python3 tools/test_controller.py and python3 tools/test_production.py from Astra to exercise role separation, budget limits, version checks, simulated delivery and the local editor without spending credits.

## Production evidence files

In each reviewed batch keep script-qc.json with the writer and reviewer role records returned by controller.agent and a reviews list. Each verdict contains the writing ID, version, decision and reason in note. The production.py direct command checks selected IDs against these verdicts before casting. The controller passes the assigned version and a copy of the direction file to the director. Add the returned direction and the director's specific staging rationale under agents.director_note before production.py compile.

For each production cut store final-qc.json beside playback.json. Preserve caption_cues and caption_app from final-qc-form.json. Copy evidence from playback.json, identify the independent reviewer in agent from controller.agent, and record the actual decision, seen and heard booleans and observation in note. The controller requires a pass, visual and audio evidence and a current edit fingerprint. A later change to that report or export requires a fresh decision. Keep the human editor and owner steps separate.


### Spoken evidence

Record heard_cues, pronunciation_note, pronunciation_ok, clean_ending, no_extra_speech, brand_ok, lip_sync, caption_match and two_framings from the actual media. Write the heard text before comparing. Check exact wording at the start, the turn and the invitation. A miss, unclear vowel, cropped ending or synthetic delivery merits a time-coded hold. Inspect captions separately from the audio. A clean image or accurate overlay cannot make incorrect speech pass. Retain previous rejected versions as diagnostic evidence only.

## Continuous edits

Inspect the finished guide and one assigned regional card. Require standard.STILL in the still prompt and standard.GUIDE and the current campaign voice from handoff.json in motion. Still reviews also require optical_detail, hands_and_teeth, fabric_edges and light_consistent. Use the continuous editor for all new previews and production. For a preview pass, supply edit_folder and edit_digest from the actual preview evidence and complete every standard.EDIT_FLAGS check by playback. A source-only review cannot pass. In production the cut form uses measured source intervals. Verify the edited evidence separately after trimming an accidental repeat. Always deliver the captioned edits. See [the study](study/Findings.md).

## Ten-second source / eight-second edit default

Use exactly ten seconds for each new OmniFlash source, targeting an approximately eight-second finished edit. Write enough for 7.3 to 7.9 seconds of continuous native speech with a meaningful hook on frame one. Keep the turn and invitation connected. The timed human read can use up to ten seconds. Keep a clean, naturally paced ten-second performance in full. Trim unused tail, dead air and confirmed accidental repeats only, preserving consonants and natural emphasis. Keep the complete clean dialogue up to ten seconds. Never cut speech, rush, stretch, pad or add filler to force the target. Price each new batch separately. Apply this to new briefs only; preserve previous media and approvals.
