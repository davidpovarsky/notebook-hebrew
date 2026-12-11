# Internal TestFlight gate scope — 11 December 2026

## Decision

The recovered primary requirements do **not name the two current iOS callback selectors or a fresh Mac WebArchive first-ACK fixture as standalone universal upload prerequisites**. This is a statement about the retained wording, not a waiver or a PASS.

The two callbacks remain a concrete automated changed-code coverage gap under S09's pre-release testing category. They are not physical S11 tests and must not be moved to S11 merely to clear the release path. The already reviewed exact two-case route remains the smallest way to close that gap. Archive preparation can proceed independently; this review does not itself authorize upload or declare all focused regression gates satisfied.

The current Mac incoming chain remains incomplete: root reports current checkpoint invocation PASS followed by a preparation permission block, with no durable ACK. Neither checkpoint return, parser success nor prior standalone Create/Append proves incoming or outgoing synchronization. No retained primary sentence makes this particular fresh Mac fixture a prerequisite for every qualified internal device-test candidate. A demonstrated regression in a required shipping action is still material and cannot be relabeled as missing physical acceptance.

## Exact original authority

### S09

Task: https://app.asana.com/1/1219597879016953/project/1220940805360104/task/1220994928146599

The saved full task receipt is:

`/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/ios-ui-four-02/ASANA-S09-BEFORE.json`

Receipt SHA-256: `e0eaf300b11f40dc7cb51ee1f003418c788923121d8f186174e22beeb89f7a8e`.
Task notes SHA-256: `a3685ca5aa70d86e040db5bc37d8d2cbc0c1a1b322cee93b1dd1a30a2ba8d2b8`.
The saved task modified_at is 2026-12-11T02:54:53.435Z. The later UI4 result comment adds evidence without changing this gate text.

> הבהרת שער: S09 הוא שער טרום-הפצה לבדיקות אוטומטיות, סימולטור, system Shortcuts וחתימת הקיצור. בדיקת האייפד הפיזי יכולה להתבצע במקביל אם קיים מועמד מתאים, אך שער הקבלה הסופי שלה נמצא ב-S11 אחרי מסירת TestFlight. אין לחסום בניית מועמד רק מפני שנדרשת התקנתו לבדיקה פיזית.

The original qualified-candidate clarification explicitly retains real Notes, images/attachments, permissions and checkpoint boundaries, automations/background/lock, create/append and Live Activity acceptance as open, then states:

> ניתן למסור מועמד לפי הבהרת S09; המשימה והקבלה הפיזית אינן מושלמות.

This permits a qualified device-test candidate while the full feature matrix stays open; it does not convert incomplete or failed cases into PASS.

The same notes preserve a narrower counterexample from 1 December: checkpointSync was routed as default import; the upload was explicitly held until that action-routing failure was diagnosed and fixed. A later entry records the exact-host catalog correction and successful replay before delivery. Therefore “S11 follows TestFlight” is not a blanket exception for a known failed shipping regression.

### AGENTS and original Wave3 contract

`AGENTS.md` is byte-identical in frozen source f0b1de974750e5430bdfc747a3568e60aaba4f57 and this QA tree. SHA-256: `317aac7398a2ef77a0a1fb58444ad0fe6c34fd57a689a6a5cdacbff16a096723`.

> Require actual App Intent discovery, focused durability/concurrency/boundary tests and signed archive validation.

It separately requires independent upload completion, processing VALID and existing tester-group availability, and separates physical iPad/background/locked evidence. It does not enumerate the two new callback method names or require a particular fresh Mac first-ACK fixture.

`Documentation/Notes-Sync-Wave3.md` at frozen f0, SHA-256 `7ee455b57e9418493643d96489d6d932f1b03cdc2f333d88dbbcd2c57f50c204`, “Verification ownership” distinguishes exact-SHA build/native UI/actual Shortcuts catalog-import-action checks, signed release and S11 physical acceptance. The current four UI cases actually passed; their system-editor case proves discovery/insertion, not real Notes import/ACK.

### G7 and custody boundary

The directly read retained handoff is:

`Documentation/QA/Notebook-Acceptance-20261210/release-custody/PRO01-NOTEBOOK-RELEASE-HANDOFF-msg3a02.json`

SHA-256: `b6f4b0f1a67f07365ac34abee1e85119b91f19f36dcfe2a42f1c3e99a1c5caa7`.
Original message: `msg-3a02c87f05ca486b89dbaa3cd79f5f87`, 2026-12-11T03:53:12Z.

It grants PRO02 sole Notebook final merge/archive/sign/upload/TestFlight ownership, declares PRO01 Notebook release reservations NONE, and expressly says this is **not global UD-G7 acceptance**. It also requires preserving genuine already-running legacy uploaders.

Root subsequently supplied the current full G7 description, retrieved at 05:29:00Z and modified at 05:26:03.324Z, in:

`/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/release-gates-current-0529/ASANA-G7-CURRENT.json`

Receipt SHA-256: `a7325b77799af6661ca829fdd3167956f925325ad2af202b5f225735f2b5c1cc`; notes SHA-256: `cdf9619070e18415a230ab660f7156e14b91da93421ed918276a0102aad45665`. Task: https://app.asana.com/0/1220940805360104/1221057340948111 .

Its lead says:

> Freeze exact source/dependencies and accepted receipts, integrate sequentially, archive/sign/export IPA/upload/ASC VALID + actual group status per app.

It also requires retaining Development Archive evidence/documentation/AGENTS and coordinating existing pipeline owners. The historical PRO-03 ownership is superseded only for Notebook by the current explicit user instruction and the exact Notebook-only ACK above. Historical Otz/Maktabah/Pinkha/Hanlin-specific catalog, SDK and full-product gates are not imported into this Notebook release.

The Notebook-specific tail explicitly keeps full-app/ACK/windows/2–8–24h/real-provider/physical acceptance OPEN. It does not add a named prerequisite for these two callback methods or this specific fresh Mac first-ACK fixture. Neither its open-task status nor the limited custody ACK certifies all Notebook quality gates. No global UD-G7 acceptance is claimed.

## Scope of the remaining work

| Obligation | Release interpretation supported by retained primary text |
| --- | --- |
| Actual App Intent discovery, focused automated durability/concurrency/boundary checks, simulator/system-Shortcuts/shortcut-signing checks, signed Archive validation | Required pre-release categories. Reuse accepted evidence only within its exact source and behavior scope. |
| Two existing iOS pause/cancel exact-fence callback cases | Concrete unexecuted automated boundary coverage, not named individually by the original gate. Remain NOT_RUN and in the focused QA lane; no physical-gate reclassification or silent waiver. |
| Current fresh Mac WebArchive → Notebook → durable ACK and original outbox | Feature completion remains open. No explicit universal fresh-Mac-first-ACK upload prerequisite recovered; do not claim full synchronization works or dismiss a demonstrated relevant product regression. |
| S11 physical acceptance | Explicitly follows a qualified TestFlight candidate. Missing device evidence is not PASS and must not cause a circular delivery dependency. |
| Full 54-cell guide, QL-04 application 2/8/24-hour runs, real Nextcloud | Assigned obligations remain open. Retained sources do not make every cell/run/provider scenario a universal pre-upload prerequisite. |

The 54-cell guide, added by commit `968a54ca85870459fab8f917a9ecf2f53c47af69`, SHA-256 `ea035871ef7be5055352a0bf95ed4305052d664fc130fac8b15fe7709137163c`, expressly preserves the S09/S11 distinction. It is a later execution plan, not a frozen-f0 product input or evidence that its NOT_RUN scenarios passed.

## Current evidence boundary

Root supplied selected release source 6f, behavioral source f0, exact 710-input binding and signing-preflight PASS. This audit did not independently rerun those checks. Directly owned current UI02 evidence remains 4/4 PASS, RESULT `ecab014ebb79cb97ebf4d6cceba091c14bf310caa8439f34fcebdae8b7d6ef62`, physical closure `ffef5eef0ab671cfa036aaf74f72f168e89b9239259b7dd4e2b52fb6d04faeda`.

The callback executable source3c3452f5 / BFT plan8eff4ef1 / stage309d73dd is ready and unchanged; there is no actual callback build/test result at this audit cutoff. No Mac phase, test, product edit, new Asana fetch/comment or resource allocation was performed for this bounded reconciliation.
