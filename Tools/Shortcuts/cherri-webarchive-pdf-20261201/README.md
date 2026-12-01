# PDF WebArchive follow-up — source candidate

This source adds three bridge actions to the shipped V7 source: name the already-produced selected-note WebArchive using its reserved exportBasename, then append that file to the existing batch. The original image extraction, source selection, outgoing operations, commit, checkpoint save and continuation actions are retained.

**No .shortcut artifact has been generated, signed or installed for this candidate.** Use only with the matching app source that understands the identity-named .webarchive companion. The released 1.5.1 (2026120101) app rejects an unconsumed companion, so this source must not be presented as an update to that released artifact.

The parser lives in Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncWebArchive.swift. The Notebook batch adapter consumes its PDFs before invoking the existing durable commit. The original companion is not installed as a user attachment. Its resource URLs are used solely as link aliases; no referenced file or URL is fetched.

Run the source-only structural check from the repository root:

    python3 Tools/Shortcuts/cherri-webarchive-pdf-20261201/check_source_contract.py

This checks source wiring and exact fixture provenance. It does not establish native Shortcut execution, Swift compilation, PDF rendering or physical-device acceptance. See Documentation/QA/Notes-Sync-PDF-WebArchive-20261201.md for scope, tests and the required native handoff.
