# Actual managed-notes warm UI, 11 December 2026

## Outcome

PARTIAL native UI acceptance with an observed PDF attachment layout defect. One normal frozen QA1001 app launch, seven ordinary UI inputs, ten public AX/screenshot observations. No Shortcut, AppIntent, sync, outbox, editor typing or Save command.

The initial main window had the private QA library but no imported Apple Notes location. Settings actually displayed Sync complete and Notes saved 3. The existing Show imported notes button added Apple Notes and its synthetic subfolder, then raised the main window in front of Settings. The optional exact Settings-close action was not needed and was not used. All three imported notes were selected from their actual managed-folder rows; main-window targets were unobscured.

The English note visibly rendered the 2x2 table, two paragraphs in its first cell, bold/italic/underline, blue text and a link. These are actual app pixels, not a parser or Markdown-only claim.

The Hebrew note visibly opened with right-aligned paragraphs and mixed Hebrew/Latin content. Complete font/bidi fidelity and the two tiny3x2 PNG placements remain qualified separately; this screenshot alone does not establish their complete visual acceptance. Actual stored PNG/Markdown/source fidelity remains the prior HE177 acceptance.

The PDF note opened, but its four attachment chips/labels visibly overlap on one line. This is an actual layout defect. Four references already occur in the preserved source; this does not establish a converter-created duplicate. No attachment was clicked and independent PDF-open acceptance is not claimed.

## Runtime and physical closure

Root grant msg-f4475ea092334012ac5161b80b39ac42. Actual controller93742/PG93741, app93761; provider job_523860e156c1. Admission at14:26:58.209620UTC; actual app identity recorded14:26:58.931165UTC. Original observation deadline14:31:28.693676UTC, whole deadline14:31:58.693676UTC.

UI-DONE was written14:30:56.466265UTC. Normal owned-app closure completed14:31:01.217732UTC, elapsed242.521s. Provider exited0 at14:31:01.226418UTC. PHASE-RESULT417ecd7c records app absent, no closure error, maximum sampled app+controller RSS213729280B and own growth2453859B. Transient helpers were separately forecast, not measured as aggregate RSS.

Independent PHYSICAL-CLOSURE4061e48f proves66 recorded PIDs and65 recorded PGs absent twice at14:32:15.597119 and14:32:20.899499UTC; signals0. No app PG was invented. The original128MiB NEW/1GiB RAM and GUI scope are returned.

LOCKED-NOTES-PRESERVATION3a0d9f73 contains two stable existing O_RDONLY|O_NOFOLLOW nonblocking-lock reads. Session2f26bb91/state5abc5f8e, all eight managed files and the Notes configuration are exact. pending.json and entry-window.json remain absent. The completed3/3 session was never replayed or recovered.

## Evidence

All96 original Mac files,2486192B, are mirrored byte-exact under managed-ui-warm01. MIRROR-MANIFEST SHA256 ca05d876b78979c7b227385e9eeff4b25f06df8c3dfd3679be79aa9fce64f5a3.

- Initial sidebar: UI-OBSERVATION-01-WINDOW-00.png,76053B,e437ac3130b6ccaac5b0054e85f0d9f379466fe82bc868f12e3bd369ffc7a7bf.
- Sync settings: UI-OBSERVATION-04-WINDOW-00.png,62982B,c110c33f0f1fcdf2dd5f3a3be3cfdd624af1ba9cd2df25aa3f7c46faaf4c7025.
- Three imported rows: UI-OBSERVATION-06-WINDOW-00.png,90510B,f29d0907971283bcff8de54fccba0a6a24bdb22d349566f60ef2a604ce5fc38e.
- English table/styles: UI-OBSERVATION-08-WINDOW-00.png,162655B,069c4c3c280f6207cf533c76677cad8bade4e47895f3b4dca0d1a12739a64b18.
- Hebrew: UI-OBSERVATION-09-WINDOW-00.png,145348B,0508ffdd2f1ca1520af12746237a6a7e8930806074bef67af4237b53a0b937cd.
- PDF defect: UI-OBSERVATION-10-WINDOW-00.png,158047B,c8ff803966a833427a00517cb4c02c3960e0adda8a1374bf39f23d82cbfe2a55.

## Scope and next work

Cold reopening is prepared but NOT_RUN and requires a new finite admission. The separate Mac lifecycle source fix is not present in frozen QA1001. This phase verifies the existing explicit Show imported route, not automatic post-ACK registration, a newly built app, production Sync174 or iPhone/iPad acceptance.

The current completed session, all receipts and original source notes remain protected. PDF layout is handed to PRO01 for product-owner diagnosis. This QA delivery changes no product source.
