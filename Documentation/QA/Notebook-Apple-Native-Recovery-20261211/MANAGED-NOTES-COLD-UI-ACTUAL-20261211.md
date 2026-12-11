# Actual managed-notes cold UI, 11 December 2026

## Outcome

One normal cold reopening of the unchanged frozen QA1001 app reproduced the three imported notes and the warm phase's existing UI limitations. Six ordinary UI inputs and nine public AX/screenshot observations; no Shortcut, AppIntent, sync, outbox, editor typing, Save or external PDF opening.

Before the Show imported notes button, the main window again showed only the private QA library and no Apple Notes location. Settings displayed the completed three-note sync. The existing button registered the managed destination and raised the main window in front of Settings. The optional Settings-close action was not used. The actual synthetic folder was expanded and all three notes were selected from its visible rows.

The English note again rendered the 2x2 table, first-cell paragraphs and styles. The Hebrew note again displayed right-aligned paragraphs and mixed Hebrew/Latin content. Complete bidi/font and tiny-image visual fidelity are not promoted by this observation. The PDF note again displayed overlapping attachment chips/labels; no attachment was opened. The original four PDF references predate Notebook, so no converter-created duplication is inferred.

The fresh cold English, Hebrew and PDF screenshots are byte-identical to their corresponding fresh warm screenshots. Both phases retain independent observation timestamps, app PIDs, CG/AX data and original screenshot captures. No old image was substituted for a fresh capture.

## Runtime and physical return

The root's cold grant was issued at14:36:28UTC, with stage entry by14:37:58 and native entry by14:40:28. Exact five-file staging completed14:37:05.661211UTC. Stage physical closure0950d9b3 verified its PID/PG absent twice at14:37:19/24 with all input readbacks exact.

Provider job_db90decb1a1c started14:37:48.185699UTC. Admissionf985f661 was written14:37:48.427464UTC; controller97269/PG97268 and owned app97288 were observed. The original270s observation deadline was14:42:18.871420UTC and whole deadline14:42:48.871420UTC.

UI-DONE08047853 was written14:40:20.074785UTC, still118.796635s inside the observation deadline. PHASE-RESULT3a2213e3 recorded normal owned-app closure at14:40:21.515585UTC, app absent, no closure error, elapsed152.644s. Provider exited0 at14:40:21.528935UTC. Maximum sampled app+controller RSS was212123648B; own state growth2236006B. Transient helpers were separately forecast rather than measured as aggregate RSS.

PHYSICAL-CLOSURE7ab3f169 proves59 recorded PIDs and58 recorded PGs absent twice at14:40:42.697816 and14:40:47.803996UTC, with no signals. No app PG was invented. All1GiB RAM/128MiB NEW and GUI scope are returned.

LOCKED-NOTES-PRESERVATION6517d115 contains two stable locked readbacks. The completed session2f26bb91, state5abc5f8e, all eight managed files and Notes configuration remain byte-exact. No pending transaction or entry window was created. This phase did not replay or recover any completed source.

## Exact evidence

All87 original Mac files,2258680B, are preserved under managed-ui-cold01. MIRROR-MANIFEST SHA25676292c3faaf40368d1c4c9591cbf678506ab945f94bdb858715a4072d250a0f9.

- Initial main window: UI-OBSERVATION-01-WINDOW-00.png,76053B,e437ac3130b6ccaac5b0054e85f0d9f379466fe82bc868f12e3bd369ffc7a7bf.
- English table and styles: UI-OBSERVATION-07-WINDOW-00.png,162655B,069c4c3c280f6207cf533c76677cad8bade4e47895f3b4dca0d1a12739a64b18.
- Hebrew: UI-OBSERVATION-08-WINDOW-00.png,145348B,0508ffdd2f1ca1520af12746237a6a7e8930806074bef67af4237b53a0b937cd.
- PDF overlap: UI-OBSERVATION-09-WINDOW-00.png,158047B,c8ff803966a833427a00517cb4c02c3960e0adda8a1374bf39f23d82cbfe2a55.
- Phase result:3a2213e30dbee0280f78c2132870e71d4c34b2fd4327e9053bc1670878b037b2.
- Physical closure:7ab3f1699febd55e7f149742ac22396515cb817d07eeec931c53cac28016bc94.
- Locked preservation:6517d115314de2716e75200d38470db9f4ca123e58e02b9db8b19acf9c4958c6.

## Boundaries

This proves cold readability through the existing explicit Show imported route. The separately prepared Mac lifecycle product correction is absent from this frozen app and has no native acceptance from this phase. Private NotebookLibrary temporary-location behaviour is not promoted to production LocationStore persistence. PDF attachment opening, full image visual fidelity, production Sync174 and the next new S07 outbox operation remain separate gates. No product source changed.
