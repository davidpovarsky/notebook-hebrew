# Selection3 — actual native failures with additive geometry diagnostics

Source: df5fdbae15ae625c54a4e2a2c3e42edab298e666.
Control: af23561f627d1d5e1b84ac54d7e6f147c7a8bc3c.
Run 49146948565, attempt 1, job 151184751258, runner 1000033754.

## Actual acceptance

The original fresh build passed in 240.531878292 seconds, with four original
signatures, resource checks, four dependency pins and the original generated descriptor.
Exactly three original XCTest cases started once and failed once. There were zero
passes and zero skips; xcresult agrees with the raw log. Native xcodebuild exited 65
naturally in 156.288484083 seconds. The original strict qualifier correctly rejected
these failures. This is an actual assertion failure, not a no-run timeout.

The source only added read-only diagnostics to the same three previously failing
selection cases. Every original assertion, source mapping, foreground check and
0.5-point tolerance remained unchanged. The actual failures occur in endpoint
metadata/geometry comparisons; the foreground and first-responder assertions passed.
The historical failures from CI03 remain unchanged.

## Recorded geometry, without a speculative fix

The original log contains 33 well-formed diagnostic records: eight case labels,
nine native reference measurements and 16 endpoint comparisons. In these 16
comparisons the native UITextView endpoint rectangle has width zero and writing
direction raw value zero. Its y and height exactly match native.caretRect: the
first line is y -1 and height 21, whereas the custom glyph-run box is y 0 and
height 19.09375. This distinguishes a UIKit handle envelope from a glyph box.

The Hebrew word with an explicit left-to-right paragraph also shows a different
endpoint affinity: the native start/end x coordinates are 0.5/35.5, while the custom
run edges are 34.984375/0 in cell coordinates. The mixed and wrapped cases retain
their own exact labelled measurements in SELECTION-GEOMETRY-ANALYSIS-01.json.
No fixed pixel padding, forced direction, assertion normalization or acceptance
override is inferred. The reference view reports inWindow false and selectedRange
[0,0]; those facts alone do not prove that its explicit selectionRects(for:) query
is invalid.

The accompanying parser is read-only post-run analysis, bound to the exact raw log
SHA256 cfb5e388d3f3bda750880f45972ddc5a237977bfbc091400b03d4d241feffc9a.
It does not participate in native admission or qualification.

## Retention and physical return

Artifact 16690926099 is 110,184,738 bytes with SHA256
23d197e6006f730542d46bfcdc9d3f07e8acf8444d77d7156e7f32ba0414ff26.
All 1343 producer evidence entries and all 13 frozen controls were verified.
All 319 Products members, 253,657,286 logical bytes, were verified by size, CRC,
mode and SHA256; Products.zip SHA256 is
c055b84258cf9c93cc0ccb12b5fc91b1f024423a58f8cb6f44ea9b790b4832aa.
Large archives are retained in the recorded GCP custody paths, outside Git.

Physical closure SHA256 is
8131f56bc44a5a2ee295e91d4c37e86a104fa2f41992271802a5e8f0c1c911fe.
All original phase children exited and were reaped with closed groups; both GUI
labels were absent, two absence samples passed before and after native-state
return, the original owned simulator was Shutdown, all 449 source files were
unchanged, the local lock was available and next allocation was zero.
Linux watcher/custody return was separately observed and is not native acceptance.

The native selection issue remains open. No accepted cohort was rerun, no new
whole-app or physical-device acceptance is claimed, and no release was performed.
