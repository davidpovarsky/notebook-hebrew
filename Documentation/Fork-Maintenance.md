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
