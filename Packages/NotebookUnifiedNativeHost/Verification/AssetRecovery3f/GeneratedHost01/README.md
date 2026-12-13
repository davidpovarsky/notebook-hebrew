# Original asset recovery Native1 host: source preparation

This is the actual output of prepare-host.py at Notebook 0e29b0337da8a723cf268ce6cca3e45d2c7b61a0
using exact original producer 3f00685fb75d7b2bee07c2792637ac5c33a227ce and TorahInspectorKit fc4b0aca347e6ad9f9172231b3f06d0fba184fea.
All 16 original source inputs and all 8 generated files were read back by bytes/hash.
Original host, Info.plist, entitlements and Notebook resource script remain authoritative.

The generated project embeds the GCP source paths used for preparation. It is a retained
source artifact, not an installed Apple build or application marker. Regenerate on the
Apple host from those exact selected sources through the original generator. The 3f
application/native-artifact cohort remains unqualified here, and no compilation,
signature admission, authenticated runtime or Native1 execution occurred.
The source3f worktree explicitly shares the protected original source-e16 Git object store;
the existing donor HEAD, status, objects and alternates were not rewritten.
