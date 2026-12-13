# AttachmentPicker Native2 — original build accepted, tests not entered

Source: `41c47fdaecb66a513794702750836f3eda049fc3`.
Control: `a1d296f9681b4c8b715e9c757b32862b5a1a9ffb`.
GitHub run `49160379464`, job `151227625962`, attempt 1.
Artifact `16696316546`, ZIP SHA-256
`ae13fa33a2155d0d209c668e4c41bf5a6424c21a9975b8acae62281cafeea4e1`.

## Actual outcome

Original resolve and build-for-testing exited 0. The original verifier accepted
four signatures, framework resources and the unmodified generated xctestrun
descriptor `511d9646acc26a29f5435ef3eb4fba0db622a6eac839e1b8a7be0de1adac01d5`.
The original build receipt is `36e17bf93b1bd40fd13bf736e70696e08f530b60259c7185890dd646efe8df3a`.

**Native tests executed: 0.** The test phase refused capacity before simulator
creation or XCTest entry. Measured available RAM was 2,765,127,680 bytes versus
the unchanged requirement of 2,818,572,288 bytes. The original FAILED receipt
`0b7f64ac76a2112ce74d578c0f44279538d08622c118def24c2a8ef371972e7f`
remains intact. No assertion failure or Native PASS is inferred.

Original physical closure `8112f0e0ee27d66d2bc09d450311907715051338148010a1babb08cbea9e69dc`
records both GUI jobs absent, owned groups absent twice, unchanged source and
an available original lock. No simulator was created. Next allocation is zero.
The separate bounded GCP metadata observer also exited; its PID was absent on
two independent readbacks.

## Independent verification and custody

All 70 original indexed evidence files, all 450 source paths/bytes/Git modes,
five source snapshots and all 319 retained Products files/modes/CRC were checked.
The four actual resolved dependency pins match the original source lock.
The two AppleDouble directory metadata entries are preserved separately from
the 319 product members. An initial qualifier incorrectly assumed that all
non-directory ZIP entries were product members; that failed assumption and
the original metadata hashes remain in `QUALIFICATION01-FAILURE.json`.

The original 81,463,332-byte Products.zip remains byte-exact inside the retained
artifact, SHA-256 `09c0a024491a32254b806989f40b5391d31a1d5e91e2ffad88412f34cbce79a4`.
Its 319 files contain 254,086,825 logical bytes. No rebuild or archive rewrite
was performed.

The complete artifact is retained under the protected private parent:
`/mnt/development/projects/notebook-attachment-picker-daniel-3ebed39c/native2-results01/artifact16696316546.zip`.
Git records the complete original raw evidence (including Build.xcresult),
provider log, dispatch/observer receipts and independent qualification.
The provider artifact expires after one day; retained GCP custody is separate.

A continuation must use these exact Products in a fresh isolated VM, preserve
the same source/selectors/assertions, repeat original built-host admission and
the unchanged capacity guard, then execute only the two pending tests. BFT
does not need to be repeated. A new source fix is not indicated by this refusal.
