# Original native59 archived Products retirement — actual attempt 01

## Outcome

**The retirement failed before any deletion. Physical resource return succeeded.**

Root executed the reviewed original two-tree operation on Mac1 on 2026-12-12. The controller ran from 06:32:03.600752 UTC to 06:32:04.630860 UTC and exited 1. It refused at the first complete metadata comparison for:

`/Users/m1/caches/managed/derived/35bc46f414164281a2585ee3/Build/Products/Debug`

`deletionInvoked` is false, `pathsChanged` and `retiredPaths` are empty, and both `Debug` and `Debug-iphonesimulator` remain. **No reclaimed capacity is credited.**

| Layer | Actual result | Meaning |
|---|---|---|
| Native controller | FAILED; exit 1; no timeout | Metadata gate refused before deletion |
| Independent closer | PHYSICAL_FULL_RETURN at 06:32:06.549859 UTC | Recorded groups absent twice; all five normal locks available and released |
| Sequential transport | PHYSICAL_RETURN_VERIFIED; exit 0 | Controller and closer were reaped; retirement did not succeed |
| Provider job job_08b74414f131 | Natural exit 0 at 06:32:06.705519 UTC | Transport returned; embedded retirementSucceeded remains false |

The physical receipt's free-space value is 7,134,326,784 bytes. This is a global observation, not a deletion gain.

## Evidence boundary and diagnosis

Before the comparison, the controller passed admission, original 17-host/736-SDK source verification, exact 20-pin locks and workspace-state checks, current finished-lease validation, archived/current raw-build protection, and both current strict codesign commands.

The refusal is the combined assertion comparing the unchanged original aa8f collector's entries and rootXattrs against authenticated expected native metadata. The assertion occurs before that tree's complete collected JSON is saved. The independent closer records 3 entries remaining in Debug and 744 in Debug-iphonesimulator, with complete metadata equality false for each.

**The receipts do not preserve the differing native field or values.** They do not establish whether content, mode, owner, flags, ACLs or xattrs differ. No normalization, metadata change, weakened comparison, retry or speculative cause is authorized by this evidence.

The archive's portable content/mode/UID/GID proof remains distinct from its future Darwin flags/ACL/xattr requirements. The prior Linux restore is not retrospectively labeled a successful native comparison. Further diagnosis belongs to a separately admitted capture that retains actual metadata before comparing it.

The retirement-specific alias/inode and holder gates occur after the failing comparison and are not represented here as having completed.

## Physical closure and preservation

The independent receipt records 10 PIDs and 10 private groups absent in two samples, with no matches. The five operation/workspace/cache locks were available and released. Source, pins, workspace state, finished lease, original build raw data and sibling xctestrun remained verified.

The outer original run_owned also reaped the closer and verified its private group absent. All three GCP transport children were reaped. The closer explicitly retains operationStatus=FAILED, retirementSucceeded=false, and both targets present.

This attempt invoked no resolver, compiler, simulator, GUI or native test. All 15 Notebook displayed-lifetime cases and 38 Hanlin lifetime invocations remain NOT_RUN. The already-delivered product source0b7 and original SDK source1a are unaffected.

## Exact primary receipts

| File | SHA-256 |
|---|---|
| actual/native/RESULT.json | 84ae061afb24e485f9bf458459bc68b57819b1113ad1185edae800f0ac77101c |
| actual/native/PHYSICAL-CLOSURE.json | e063680ed0832e6ef68ed5c8edd4b39e25db7c6b2fbf2c25f28cc5a154eeb932 |
| actual/native/PROVIDER-RESULT.json | ea75564d718d03ba2e497f54876ac8631cb41d735cc3efa27e0c477e64b34d74 |
| actual/DISPATCH-RESULT.json | f95a6241463214bd96dab00135d00687ec8a14e2ee545343bd72911a4bf35ff0 |
| Executed actual/RETIRE-PRODUCTS.py | 8095d8980fe44fd8c854361254711885025e0bcd7b1757d5cec59526eb6dbd82 |
| Executed closer, identical to controls/PHYSICAL-CLOSURE-TEMPLATE.py | a0437f585bb93bb8e7b7909c802a234b0bd1684bc47ded0db7493f2f00ba28ca |

The executed controller differs from the reviewed template only by its authenticated current-peer SHA. FILE-INDEX.json records every copied file's exact bytes and hash. The approximately 2 MB input payload and 54 MB archive are not duplicated; the unchanged input/source bindings retain their identities.

## Existing upstream qualification and review

These are Hanlin repository objects, not Notebook commits:

- [Archive qualification, 8561a543df207c1774b7ad6f42bed1c04e66ec84](https://github.com/davidpovarsky/hanlin-ai/tree/8561a543df207c1774b7ad6f42bed1c04e66ec84/docs/qa/notebook-displayed-workspace-lifetime-20261212/native59-old-products-archive-qualification-01): existing c303 qualification, original handoff, signed-app manifest, descriptor and original signature receipts.
- [Independent closer/transport review, a733387bf2d1a466e6158d5ffde770e004578b0a](https://github.com/davidpovarsky/hanlin-ai/blob/a733387bf2d1a466e6158d5ffde770e004578b0a/docs/qa/notebook-displayed-workspace-lifetime-20261212/original35bc-retirement-closer-review-02/REVIEW.json), SHA-256 2ea3c9733e0c99190fdf2b587a0a7ee8ffbcbfe031d978d06ecde19a37f8eff7.

Root's controller review is included at controls/ROOT-CONTROLLER-REVIEW02.json, SHA-256 edb757d18a19b90f04b812df53c02d7c55c045803793471ac6f7afe8af2b2f3c. Source clearance did not pre-qualify the native metadata gate.

## Publication scope

This is an evidence-only Inspector publication. Source controls and actual receipts were copied byte-for-byte from the closed root attempt. No controller, helper, product source, native state or guard was edited. Root remains the sole Mac operator for a later separately authorized operation.
