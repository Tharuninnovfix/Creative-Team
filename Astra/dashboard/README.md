# Astra final approval

Open **Open Final Approval.command** in the Astra folder. Keep its local server running while reviewing and exporting. The page is only available on this Mac. The launcher's default batch is five-09. Use a separate local port for a second simultaneous batch.

1. Play the edited portrait with sound. The reviewer note highlights the time to check. **Native check** means a fluent listener must confirm uncertain words before the owner can approve. **Hold** and **Blocked** cannot be approved.
2. Add a correction under **Request a change**. This logs the note locally for the foreground controller. It never spends credits. A new edit needs a new review.
3. Select one item or use **Select ready** for the filtered set. Native checks are individual. Enter the intended Google Drive folder link for this selection, or leave it empty to export locally. **Approve and submit** records a decision for each selected file hash and starts the three renders. A single approval creates three files. One hundred approvals produce 300 files.
4. Keep the server running until the status changes. **Folder needed** means local verification passed and the destination is blank. **Drive pending** means local verification passed and the connector still needs to upload. **Delivered** requires three verified receipts. Resume a partially completed delivery without approving a different version.

## Handoff

Run the dashboard against one folder under Astra/runs containing review.json. The foreground controller registers the independently checked portrait versions using register.py. A registration entry names its batch-relative final MP4, independent report, exact source version, issue and serial. The registered master digest must match the independent review. Use the actual campaign week and serial. The controller preserves older evidence. On a recut, register the new file and reload the page. Existing approvals are bound to the old hash. The dashboard role only audits. It has no generation permission or access to change owner decisions.

The server stores the decision log in review.sqlite within the batch. Approved bundles are under delivery, by item and exact edit hash. The V file is byte-identical to the submitted master. The S and H files use same-video blurred sidebars. The editor checks the copied AAC packet hash, frame count, dimensions and timeline before writing verified.json. Files remain private until the designated Drive delivery action.

## Drive connection

The local server cannot use a chat connector's credentials. A process with an existing authorized Google Drive connection via ASTRA_DRIVE_ACCESS_TOKEN can send the verified trio after submission. Never put credentials in project files or the web form. Where no such connection exists, drive-queue.json is the explicit handoff to the connected Google Drive tool in a foreground session. The local server does not wake a chat or start a background agent. The designated folder must match the approved route. Verify folder permissions, create or reuse 9x16, 1x1 and 16x9 under that folder, check for identical uploads, verify each returned file's name, folder and checksum, then record receipts. Never overwrite a conflicting file or change link sharing. No unrelated historical folder is a default.

## Verification

Run test_dashboard.py with Python 3.10+ and FFmpeg. This exercises approval gating, stale-hash rejection, duplicate protection, native confirmation, a synthetic video, three shapes, a held 100-item list and rework logging. The browser smoke test uses the local server with a test browser profile. It never clicks approval. These checks do not establish music rights, native pronunciation, publication approval or a live upload.
