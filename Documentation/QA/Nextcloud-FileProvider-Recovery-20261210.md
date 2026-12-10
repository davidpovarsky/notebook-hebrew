# Nextcloud and file-provider recovery — 10 December 2026

## Source correction delivered

Code `54516abc460df9fd648e22d966d6072d1accdd30`, based on product `8cd13b0615b518b6c94afe83f7ff478a07c76187`, restores a lost document-picker behavior. A supported document returned from the folder picker opens using the existing `openChosen` path instead of being rejected as a folder. A file-only result no longer claims that Nextcloud or the provider cannot supply folders.

The restoration is narrow: the current upstream #404 original-URL security scope, folder bookmark and `renewAccess` behavior remain. Existing English and Hebrew neutral messages are reused. NotesSyncKit, WebDAV, storage formats, user ledgers and manifests do not change.

The original `testAChosenMarkdownFileOpensWithoutAddingAFolder` was restored byte-for-byte from `f1e20685caff9c4880f9b9852316e86bb81dc1b2`. It verifies the real temporary Markdown file opens, remains kept, is not registered as a folder, and keeps its bytes. The existing removal test now checks that the explanation describes the file and does not attribute an unobserved provider limitation.

`git diff --check` passed. **Native execution of the new source is NOT RUN.** The coordinated native owner must execute the four methods listed in the JSON receipt; the source correction is not presented as full provider acceptance.

## Reuse, without redundant native work

The complete original d729 Nextcloud pause/resume receipt was recovered. All seven production/test Git blobs still match the recovery candidate `f206f7a9747022e76d00fe34d374fc3ef12efb11`; the raw 40,084-byte log was decompressed and its SHA256 verified as `930b8425bacda975b20b4f0483bd1a7fbc2dc375d07ece1fc4ba392e0920e174`. Its two actual lifecycle methods passed with zero failures on Xcode 27.0. The earlier nineteen engine/WebDAV controls retain their unchanged-source reuse classification. No native suite was rerun for these unchanged modules.

This focused reuse does not cover the new file-picker source or whole-application behavior. The original encrypted evidence archive and verified restore receipts remain at the path recorded in [the machine-readable receipt](Nextcloud-FileProvider-Recovery-20261210.json).

## Remaining acceptance

The real provider/account gate in [task 1220973374452024](https://app.asana.com/0/0/1220973374452024) stays open. It requires actual multiple selections, relaunch with persisted access, and opening separately authorized files while their parent location is unavailable. Native fixtures, WebDAV peer tests and the presence of an app bundle cannot substitute for this gate. No credentials or provider configuration were changed.
