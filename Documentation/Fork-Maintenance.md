# Maintaining the Hebrew fork

## Branches and ownership

| Branch or repository | Purpose |
| --- | --- |
| `lukaskaibel/notebook:main` | Original project, owned and reviewed by its maintainer |
| `upstream-mirror` | Unmodified upstream snapshot; initially `312eec5643d2b32db494343dac6f37c0919158c2` |
| `feat/hebrew-localization` | Canonical branch for the Hebrew app and its integrations |
| `integration/notebook-release-20261129` | Integration and evidence for the storage/sync release |
| `fix/creation-reminder-upstream-20261129` | Focused contribution in [upstream PR #399](https://github.com/lukaskaibel/notebook/pull/399) |

The fork preserves upstream history. The release branch was advanced with an ordinary fast-forward; no published history was rewritten.

The upstream contribution changes four existing production files, three test files and the changelog. It contains coordinated note creation, destination/picker handling and adaptive reminder presentation. Hebrew resources, content-direction customizations, sync features and the fork's bundle identity are outside that PR.

## Keeping changes separate

- Translation maps in `Tools/Localization/*-he.json` are the source of truth. Generated English/Hebrew tables must be regenerated together with `python3 Tools/Localization/generate.py`, then checked with `--check`.
- Apple Notes and Nextcloud integration code is in dedicated files. Their small iOS settings/lifecycle hooks are in `TouchScene.swift`.
- Sync metadata belongs in Application Support. User notes remain normal files; neither bridge propagates deletions automatically.
- Preserve the original license and notices. New upstream contributions must follow the current contribution terms.
- Keep credentials, signing keychains, private keys and provisioning profiles outside Git. The fork has its own bundle IDs and app groups.
- The inherited TestFlight workflow is disabled in this fork's GitHub settings. Its source was not modified. Release delivery currently uses the owner's installed Mac signing workflow. Enabling CI requires a separately configured workflow for this fork's identities and authorized credentials.

## Taking an upstream update

Start from a clean worktree and fetch the current upstream. Inspect the upstream changes before integrating them.

```sh
git fetch upstream
git switch upstream-mirror
git merge --ff-only upstream/main
git push origin upstream-mirror

git switch feat/hebrew-localization
git merge upstream/main
```

Resolve conflicts in the fork branch without resetting it to upstream or overwriting generated translations by hand. If PR #399 has been merged upstream, inspect the resulting source to ensure the shared fix is present once. Do not assume a matching commit hash: upstream may squash or edit the contribution.

Run `python3 Tools/Localization/generate.py --check`. On the Mac, build the actual iOS app and run the focused storage, sync and affected editor/UI regressions. Use the exact checked-out SHA in build and release receipts. A document-only follow-up can be linked separately; it does not change the source identity of an existing IPA.

## Verification boundaries

The storage/sync product source was tested at `f1e20685caff9c4880f9b9852316e86bb81dc1b2`. The final UI-tested release candidate is `d008dd85a58df14b9517fb124760a6408a6be2e4`; changes between these commits affect documentation, the Shortcut artifact/generator and UI test fixtures, with identical product source.

The broad focused package run passed 97 of 98 cases. The unchanged Vision OCR case failed on the runner and also failed in an independent framework probe. Earlier bookmark/drag failures were reproduced at the untouched fork base. These remain explicit limitations, not waived or relabelled passing tests.

Three iPad and one iPhone reminder UI tests passed, with no skips. They exercise English/Hebrew, portrait/landscape, nested presentation, Cancel and actual Save/reopen within the demo's session store. A narrow iPad multitasking window, dark appearance and personal File Provider permissions require separate acceptance.

See [Apple Notes setup](Apple-Notes-Sync.md), [Nextcloud setup](Nextcloud-Sync.md) and the [verified reminder screenshots](sync-storage-screenshots/README.md).

## Maintainer review — 3 December 2026

Upstream main: `705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81`. The upstream mirror is an exact, unmodified fast-forward. The integration starts from product build source `24abbe6749b96ba8102d26b6917325edaa2fbb22` and incorporates the previous integration `962eb6ae729dd1c76915d79a8a556dd5e0dda59d` first, then upstream main. Preserve independent active product work; this branch is a candidate, not a release or proof of native acceptance.

- #399 note creation: retain the earlier reviewed integration; #422 outline: use upstream OutlineTextDirection, keeping fork accessibility identifiers; #423 tables: use upstream TextKit insertion points for click/caret and reuse them for our visual arrow navigation; #424 tests: retain upstream readiness and timeout diagnostics, preserve fork-local Hebrew and note-list coverage, scope reminder assertions and cleanup to the test's isolated library.
- #409: Apple Notes two-way bridge, ledger, Live Activity, sync Shortcut, and associated UI are fork-only. Full Hebrew localization, reminder wording, own app identity, Nextcloud and private integrations remain fork-only; no removal or upstream PR for those features. The original app remains plain Markdown. New changes affecting these capabilities are tested in the fork, not submitted as unrelated upstream work.
- #410: only one focused upstream contribution at a time. Requested #417 in [the issue](https://github.com/lukaskaibel/notebook/issues/417#issuecomment-7377478426). Wait for maintainer feedback before opening a PR. For #417, start from fresh main; determine direction from visible first strong letter, exclude list/quote/check markers, link destinations, callout kinds, code, maths, and picture addresses; leave code blocks/tables/front matter and pure LTR paths unchanged. Test Hebrew, Arabic, mixed notes, EditorSmoothnessTests and real long-note typing before/after with short recording. Follow with #418 (markers/quote bars), #419 (heading tag/tables/title), #420 (caret/arrows/VoiceOver) only in agreed sequence.
- #421: verify New Note on upstream iPhone Shortcuts first, then propose metadata fix only if reproducible. #170: progress and cancellation of existing one-way import planned for 1.5.0; agree on scope before PR. #153 remains backlog.
- #414 → [replacement PR #425](https://github.com/lukaskaibel/notebook/pull/425): cleanup source `c9d4d4f3c534e844fb8fc74be780e39aeb685042`, based on upstream main `705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81`, passed the new notes-list test three consecutive times on the same iPad simulator, with zero failures or skips. The replacement was submitted on **3 December 2026 at 19:30:54 UTC**; readback verified the exact head/base, OPEN and non-draft state, CLEAN mergeability and no merge. The original #414 remains closed and unmerged. The [exact runs, encrypted archive and submission evidence](Upstream-Reminder-414-20261203.md) are recorded. Maintainer review/merge remains pending.
- Gate integration on native tests and review, then merge with the latest product and independently active sync settings/preview/SDK branches, preserving their work; build/sign/release under our own identity. Record exact tested commit and actual device acceptance separately.

## Product integration — 3 December 2026

The normal storage lane includes upstream integration `02d4484`, simplified Apple Notes settings `d17c805`, native note previews `ff4d07b` and cumulative signed Shortcut fixes through `1df7857`. The separate Unified Documents/P2 experiment remains outside this product.

The default managed destination on macOS uses app-owned Application Support storage, separate from the ledger; iOS retains the app's Files-visible Documents. Existing configured destinations, IDs and ledger paths are not migrated.

Build **1.5.2 / 2026120302** was an earlier candidate stage. The signed product is now **1.5.2 / 2026120303**, source `97c77a1405870f3ae97950983a885b95ba262b06`. Five individually accepted native cases bind the unchanged product to harnesses `94ae923` and `3d0f7fd`; historical failed phases remain retained, without a whole-suite pass claim.

Canonical `feat/hebrew-localization` and integration `integration/upstream-product-release-20261203` were advanced normally and atomically to `84920172ee178e0f2daf44eaab82172b33689aba`. The stable public catalog and both pinned Shortcut files were verified against their exact Git bytes. Apple independently confirmed **COMPLETE / VALID / IN_BETA_TESTING** and exact membership in the existing internal group **בדיקה** at **19:18:08 UTC**, with direct upload-detail confirmation at **19:19:22 UTC**. The [public TestFlight receipt](QA/Notebook-TestFlight-2026120303-Receipt.json) binds the exact source, IPA and Apple observations. See the [exact release, native, publication and archive evidence](Notes-Sync-1.5.2-2026120303-Release.md).
