# Structured media metadata adapter

This source-only packet fixes the concrete client parsing failure in d73528bd. The accepted f905 observation opened one preview and returned normally. Its existing media response contains one PNG and a human caption; the correct machine-readable metadata is in structuredContent. The old client searched only JSON text blocks and stopped before image emission or Add.

The only executable delta is seven inserted lines in OBSERVE-TO-IMAGE.js. They consume genuine structured metadata, retain an unambiguous single-JSON-text fallback, and reject disagreement between structured and text metadata. The original exact path, host, SHA-256, byte count, PNG type, base64 decoding and decoded-byte hash predicates follow unchanged. Provider and closure checks, the native operator/supervisor/physical source, the original binder, all clocks and one-use state remain unchanged.

## Existing-byte verification

MEDIA-ADAPTER.diff and its inverse apply exactly. Pure JavaScript replay of the retained response reproduces the old rejection and qualifies the corrected path for the exact66,038-byte PNG /6148ef3149a1c17bfc1897d7a3bdf75c3f3156da914db3ab4093fd52012ab07f. Derived metadata-only checks preserve the valid JSON fallback and agreeing dual representation and reject disagreement or ambiguous JSON text. No media tool, host process, Python, image emission or visual review ran in this preparation.

INPUTS.json pins the original13 inputs; only the orchestration file points here. The original client state key remains consumed where already used. This adapter is not a new runtime admission, namespace, retry or state reset.

## Existing preview6084

The old observation used PID79088/window6084, operation deadline02:23:44.506 UTC and whole deadline02:24:04.506 UTC on December13. The original Add joins the saved ENTRY and admission clocks and requires at least18 seconds remaining. The old preview cannot be reused with a fresh deadline under those guards. The original observe branch also requires a newly appearing window number after its one Open.

A future deliberate import therefore needs separately coordinated closure of the exact owned completed preview and a fresh exclusive observation binding that retains the original new-window and visual-review requirements. This packet performs none of those actions and does not infer the preview's current state. Old receipts, image, consumed state and failed client outcome remain unchanged.
