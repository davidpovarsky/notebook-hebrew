# Original native payload formats

The original Notebook embedded-content envelope now distinguishes Hanlin rich documents from the registered TextStudio application's state. The canonical TextStudio app ID requires its explicit nativeapp.textstudio.state format; ordinary rich-document callers keep their original default encoding.

The native document remains the sole persistence owner. Parsing, source coordinates, full-reference CAS, current-operation replay, payload bounds and atomic NoteDocument persistence are unchanged. Payload bytes remain opaque. Replacement and native duplication retain the chosen format. The original native commit is now Codable so the actual complete reference and operation can cross the producer's opaque transport without a fabricated receipt.

## Acceptance

SOURCE_CLEAR only. Six new macOS XCTest cases are authored and independently reviewed, but have not been compiled or run. They cover the frozen legacy rich encoding, mixed-format exact-byte round trips, canonical app/format refusal, CAS/replay with original commit serialization, independent duplicate identities, and a held original native atomic save followed by reopen. The real harness, windows, notes and pending writes have explicit ownership and teardown; assertion failures and unexpected exceptions preserve their fixture files.

All 116 pre-existing NotebookKit test Git entries remain unchanged. Existing native acceptance is retained only for its original qualified source/cohort. This leaf does not qualify the TextStudio producer's inner schema, mounted runtime, its SDK graph, full-screen handoff or any native test.

## Compatibility and integration

A previously syntactically accepted rich envelope using the reserved nativeapp.textstudio ID is refused and preserved in the note rather than relabelled. No migration or new write authority is implied.

The exact producer schema was read from authenticated Hanlin candidate blob67a5d99bff9f36e86c4f7d9d698cdae19216c9bd (SHA256 c5c28f238331d573bbe9840ea61af54b571762127526162dda365554af53fddf); its TextStudio source remains a candidate pending the original producer's review/publication. The native adapter and the original session-bound service accessor are separate integration work.

The product merge and TestFlight release remain with PRO-02.
