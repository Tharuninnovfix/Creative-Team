# HIMA Reel Studio

![HIMA Reel Studio dashboard](dashboard-preview.png)

Run `python3 astra.py dashboard` from the repository root and open [Video Review](http://127.0.0.1:8764/) on the same computer. The Mac launcher **Open Final Approval.command** opens the same collection. Follow the [setup instructions](../../README.md) to fetch the media with Git LFS on a fresh checkout.

The default collection contains the owner's approved private previews. **History** includes the original review decisions and verified delivery counts. The snapshot contains no Drive links or credentials. New decisions stay local to this checkout. Submitting this historical collection saves a private delivery request for the connected workspace. It cannot clear production holds or trigger a duplicate upload.

## Review new work

1. Register independently checked vertical masters using [register.py](register.py) and run `python3 astra.py dashboard BATCH_NAME` with the registered folder name under `Astra/runs`. The grid shows every available master in that batch. Blocked items without a playable edit remain in the registration log.
2. Play each video with sound. Filter by language or decision and choose **Approve** or **Reject**. A fluent listener must confirm **Native check** individually. A vote cannot override a QC hold. A replacement edit needs a new decision.
3. After every decision, choose **Continue to Drive**. Paste the parent folder link. **Approve and submit** checks each version again and starts exports for eligible edits. Opening the dashboard, playing a video or voting never starts an export.
4. Keep the server running during export. Reload to see the latest status. **Drive pending** means the local files await transfer. **Delivered** requires verified Drive receipts. To resume an interrupted transfer, submit the same reviewed selection and destination. Matching files are reused and conflicts are preserved.

## Delivery and privacy

The vertical copy is identical to the approved master. The square and landscape edits retain the audio and timing, with blurred sidebars. The exporter checks dimensions, audio packets and frame counts. A connected Drive session places files under the submitted folder by language and then `9x16`, `1x1` and `16x9`. It checks names, parents and checksums without changing sharing.

With a locally authorized `ASTRA_DRIVE_ACCESS_TOKEN`, the server can transfer eligible exports at submission. Otherwise, hand the verified `drive-queue.json` to the connected Google Drive tool in the foreground. Never commit credentials. Opening the dashboard does not connect any account.

Private review state and requests are in `.astra-local/board/`. Production approvals are recorded against the exact edit hash in the batch's `review.sqlite`. Verified bundles and receipts go under `delivery/` in that batch.

## Checks

Run `python3 -m unittest discover -s Astra/dashboard` with FFmpeg. To check the default collection without changing it, use `node Astra/dashboard/smoke.cjs` with Playwright and Chrome installed. Pass the loopback URL as the first argument when using a custom `ASTRA_PORT`.
