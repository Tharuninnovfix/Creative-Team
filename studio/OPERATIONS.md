# Running the local desk

Open [the interactive studio](../Studio.html) to review examples and export private notes. The export includes both concept and source notes in the current tab. Opening the file does not invoke a model. Notes are temporary until exported and do not change the source list.

A coordinator using this workspace can handle a request such as “Plan 30 Haima clips in Tamil for adults after work, ten seconds, one video-call invitation.” The language model in the working session writes the actual lines. The Python layer creates the order and checks records. It has no generation, cloud, billing or scheduling connection.

## Operator sequence

From the workspace root, use Python 3.9 or later. The first command creates a new private order. The next two are read-only. Use a different order ID for a new request. Never overwrite a previous run.

```sh
python3 studio/tools/desk.py plan tamil01 Haima "Adults after work, one supported video-call invitation" ta=30 --seconds 10
python3 studio/tools/desk.py check tamil01
python3 studio/tools/desk.py blind tamil01
```

For a multilingual order replace ta=30 with ta=6 te=6 kn=6 ml=6 hi=6. Run `python3 studio/tools/desk.py check example` to see the supplied five-language planning example. The initial study IDs rotate for coverage. The writer should replace the suggested ID with the same-language reference that best supports the specific premise. Source choice has no meaning until the actual clip is studied. A premise can use a familiar technique with a new exchange. Two related ideas in different languages still require a family check. A repeated theme must be an explicitly requested variant.

1. **Coordinator.** Record a specific audience and action. Confirm the product facts in the current brief. Use only the direct source path and observation in [originals.json](brain/originals.json). Never activate general archive search at production time. A source must match its stored hash if substituted or moved. A proposed index change requires manual review. The local index checksum detects accidental changes and is not a security signature.
2. **Writer mode.** Fill the exact native words in `native`, the exact once-occurring invitation span in `cta`, spoken Tamil transliteration in `roman` and whole-word phrase strings in `captions`. Joining captions with a space must reproduce the native line exactly. Fill `premise`, `reply`, visible `action` and `writer`. Keep single-speaker orders to one voice. In a dialogue brief store separate turns and use a separate editorial review until the checker supports speaker-by-speaker timing. Increment revision on each change and retain the previous record privately. The checker reports the current revision hash as `lock`.
3. **Language editor A.** Give this person the blind copy first. Record the actual review in `text_review`. Required fields are `by`, `lock`, `heard_meaning`, measured read `seconds` and explicit true decisions for `register`, `logic`, `claims`, `parity`, `one_action` and `read_aloud`. Record a reason and amend the draft if any fail. Review normalized exact duplicates automatically and meaningful duplicates manually. Never fill affirmative judgments from the presence of a hash.
4. **Owner.** Only after an actual decision, store `approval` with `lock`, `approved` and `receipt` pointing to the decision. Approval leaves the item waiting for a separate production order. The checker will never submit a job. Keep the permitted model, budget and attempt count outside text approval.
5. **Finishing editor B.** For an independently authorized existing master, record `take` with its `job`, exact `lock`, local absolute `file` and byte `sha256`. Run check again. Copy the resulting `take_key` into `media_review` alongside `by`, `evidence` pointing to actual playback notes, measured `seconds` and the independent decisions `native_listen`, `verbatim`, `no_restart`, `lip_sync`, `caption_pixels`, `caption_timing`, `continuity`, `realism`, `full_ending` and `rights`. Missing evidence holds the file. The highest state is owner release review. Publication remains separate.

Use a feedback entry with the record ID, revision, language, precise phrase or timestamp, what the reviewer heard or saw, requested change and decision. Test each change against the same passage and an unrelated held-out example. A single liked result never modifies the rules automatically.

## What the checks cover

The script enforces record consistency and required attestations. It does not authenticate identities or evidence, recognize every CTA, understand dialects, detect semantic duplicates, decode video quality or prove that humans listened. There is no multi-user locking. One operator owns the JSON file and records the two reviewers' decisions. For a live system introduce an append-only decision history and atomic job reservation before enabling unattended operation.

Run `cd studio/tools` then `python3 -m unittest -v test_desk.py` to repeat the offline tests. Scripts inventory.py, survey.py, build.py and check_originals.py rebuild historical analysis only. They are not part of a production order. The interactive report is generated by report.py. It requires the local evidence paths and uses embedded contact sheets. Keep the whole folder private.
