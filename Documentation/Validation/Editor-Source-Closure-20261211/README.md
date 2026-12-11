# Original editor source closure for the current product

This is an isolated component candidate based on product `b6469d3937d213eafa5618fd9180812e746b6ccc`. It imports only the original NotebookKit production and test hunks needed to reach the accepted editor lineage, preserving the product's current sync implementation and provider-file picker fix.

`SOURCE-CLOSURE.json` lists the exact 22 original contributions in application order, every original and current preimage, and the resulting 49 paths. Forty-eight resulting files are identical to the accepted `a648f8ecbeb5cdd9b28bbc73d38b0bc742e95e60` objects. The sole deliberate difference is Workspace.swift, where the current product's independent provider-file picker handling is retained. The original patches applied cleanly to an isolated index; no existing product branch or working tree was modified.

The initial SDK restoration, native embedded-content hooks, original NoteDocument atomic/CAS path, pending-input and native-undo ownership are real prerequisites. The later authority, presentation, checkpoint, host identity/history and serialized export changes follow those prerequisites. Test-only `bab26b4`, `1d7b2d5` and `e268a93` are retained; evidence-only `cfd8f38` and `496d3e6` are not code prerequisites.

The new serialized rich export has actual AppKit acceptance: eleven selected cases passed once, including nine new cases and two specifically affected original cases. Historical native31/native7/native24/native10/UIKit2 evidence remains scoped to its actual inputs and documented qualifications. No prior test is relabelled as a run of this product composition. New serialized-export UIKit runtime acceptance and a full product build remain required. MiniApps native59/mounted14, external provider contracts and shared-write activation are separate gates.

PRO-02 owns the final product integration and release. This commit is a concrete, minimal component candidate for review and cherry-pick; it does not merge the product branch or publish a release.
