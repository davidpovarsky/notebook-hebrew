# Fresh synthetic Apple Notes fixture

This harness belongs to PRO-02 conversation `conv-d2f85ca0a5224cbe89f6598b3ced21cc`.
It is restricted to UUID `edd324e7-2d29-453a-8f02-740d0aff92e7`.
It never enumerates unrelated note contents or changes existing app configuration.

The immutable fixture manifest identifies three exact titles in a fresh UUID folder,
plus original PNG/PDF/HTML bytes. A separate empty UUID probe folder is reserved
for the Shortcuts owner's native create/append capability check.

Run only after the coordinator allocates the normal GUI session. On the assigned
Mac1, use the existing Aqua context (launchctl asuser 501 and sudo -u m1); do not
change TCC, global Shortcuts settings, production defaults or existing ledgers.

The Python driver has bounded native AppleScript calls. It records an intent before
each Notes write and refuses an already-recorded write. On an ambiguous result,
inspect the exact synthetic folder and preserve both the intent and raw error;
never blindly rerun creation or attachment insertion.

Operations are separate: create-folders, create-notes, attach-assets, snapshot.
inspect-folders is read-only against Notes. Native attachment readback compares
actual bytes exported by Notes with the original file. Native body diagnostics
are not the original WebArchive and do not establish perfect rendering fidelity.

The intended later app is source f0b1de974750e5430bdfc747a3568e60aaba4f57,
bundle com.davidpovarsky.NotebookHebrew.QA.d2f85ca0. The independent QA app owner
controls its new defaults/library/configuration. The ordinary macOS
AppleNotesSyncIntent is the manual import/batch bridge; iOS notification and
iTorah host bindings are excluded from Mac acceptance. Do not run the shipping
172-action Shortcut against an unscoped personal Notes source.

Native result receipts are recorded after execution; the existence of these
scripts or fixtures alone is not a test pass.
