# Changes to the code

Every fix, addition or adjustment in this fork, so that a later change doesn't undo it unknowingly. For developers and
agents. [CHANGELOG.md](CHANGELOG.md) tells users what they would notice, and
[docs/FORK_DECISIONS.md](docs/FORK_DECISIONS.md) holds the major choices and what was ruled out. This file adds what must
not break.

- Add the entry in the same commit as the change.
- Before changing an area, read its entries here. Don't undo or revert what is recorded without the owner's approval.
- A bug fix comes with a test that fails if the bug returns, where that is possible. Name the test in the entry.
- Entries are grouped by area, newest first within each. Add a heading for an area that has none.

An entry looks like this:

```
### 2026-12-26: What was changed, in one line

- **Before:** what it did, or what went wrong.
- **Now:** what changed, and in which files.
- **Why:** the reason.
- **Don't break:** what has to stay true, and the test that checks it.
```

Changes made before 2026-12-26 are in the Git history, the changelog and the fork decisions.

## Assistant (Navon)

### 2026-12-26: Navon's fixes for the first message, for saving a provider and for too little address space

- **Before:** the first message after an install could freeze the app for good and be lost: 6 of 8 fresh installs
  froze. Saving a provider or a home server showed an error, changing a chat's look jumped to its first message, and a
  message failed when many tools were installed. The private Navon also lacked the public one's guard for too little
  address space.
- **Now:** the lock names Navon `71f75dfbb`, which has all of these. After the first fix, 13 of 13 fresh installs sent
  their first message.
- **Why:** two threads of the assistant waited for each other while it saved a setting.
- **Don't break:** don't move the lock to a Navon without these fixes, `integrate-1222` of 2026-12-26 among them: it
  lacks the address space guard. The tests are in Navon: `AgentDiagnosticsConfigurationLockTests` and
  `HanlinHostCatalogEffectRevisionTests`. The guard has none.

### 2026-12-25: Navon comes from its private repository, with prepared parts of its own

- **Before:** the lock named a public Hanlin revision with the old interface.
- **Now:** `Tools/Hanlin/HanlinSDK.lock.json` names `davidpovarsky/hanlin-ai-private` and
  `Tools/Hanlin/ORIGINAL-INSTALLER.json` the same revision. `install-original.py` and `native_artifacts.py` are that
  revision's own.
- **Why:** the new interface is only there. See `docs/FORK_DECISIONS.md`.
- **Don't break:** both files always name the same revision. Nothing of Navon's source goes into this public repository.
  A Navon commit can be locked only when its prepared parts match it: the 16 inputs in Navon's
  `Scripts/SDK/native_artifacts.py`, and the sources listed in `HanlinNodeHostSupport`. `prepare-app.py` refuses it
  otherwise, so don't get around that check.

## Release

### 2026-12-27: The release scripts ask which folder to use

- **Before:** they fell back to `/Users/m1/builds/notebook-hebrew-release-20261127`, which is no longer on the Mac.
- **Now:** `Tools/Release/Notebook/release_config.py` stops unless `NOTEBOOK_RELEASE_ROOT` names the build's own folder.
  The README there says what goes in it and how the last two builds were made.
- **Why:** an old folder can hold a profile that lacks an entitlement the app needs.
- **Don't break:** no default folder. It has no automatic test.

### 2026-12-26: Signing stops when an entitlement the app asks for is missing

- **Before:** the release scripts signed the app with the release root's `required-entitlements` alone. An entitlement
  added in `Config` and not there went missing from the build without a word, as the address space the mini apps' engine
  needs to start would have. The names of the profiles were written into the script.
- **Now:** `check_app_entitlements` in `Tools/Release/Notebook/release_config.py` compares that file with the app's own;
  `release_preflight.py` and `sign_and_export.py` call it. The names are read from the profiles.
- **Why:** without `com.apple.developer.kernel.extended-virtual-addressing` Notebook quits seconds after it opens on an
  iPad.
- **Don't break:** the check runs before anything is signed. It has no automatic test.

### 2026-12-26: A release build uses zstd 1.6.0

- **Before:** `Package.resolved` names 1.5.7, for the Maktabah revision the manifests name.
- **Now:** nothing in the code changed; `Tools/Release/Notebook/README.md` says why a build moves it.
- **Why:** the Maktabah revision in `Tools/Torah/TorahCorpus.lock.json`, which a build with the Torah library uses, asks
  for exactly 1.6.0.
- **Don't break:** don't force 1.5.7 on a build that uses `prepare-corpus.py`; the packages wouldn't resolve.

## Apple Notes sync

### 2026-12-26: A failed read no longer empties the list of changes waiting to be sent

- **Before:** the sync settings cleared the waiting changes, their undo and an interrupted send before every read. If
  the read then failed, it looked as if nothing were waiting.
- **Now:** `AppleNotesSyncOutboxPresentation` in `AppleNotesSyncSettings.swift` keeps the last known state of a
  destination until a new read succeeds. When a read fails, the settings offer Reload Queued Changes. Carried over from
  PR 11.
- **Why:** a failed read is no evidence that a send has ended, and starting another one could send a change twice.
- **Don't break:** syncing, turning sync on or off, changing its direction, undoing and resuming wait until the queue is
  known. The outgoing read finishes before the incoming one starts, because both take the same lock. A late answer for
  another destination or an older read is ignored. Tests: `AppleNotesSyncCheckpointBridgeTests`.
