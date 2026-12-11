# QA version diagnostic and verified Mac1 transport — 10 December 2026

## Result and scope

The QA-only copy **1.5.2 / 2026121001** was signed on Mac2 with the existing authorized Apple Distribution identity, then transported intact to Mac1. The main app, NotebookKit and all four extensions passed strict signature verification for Team **NA6HPWARQ2** on both hosts. All **134 app members** match the signed package exactly.

This is a local diagnostic for native Shortcuts discovery and version selection. It is not a product release or a demonstration of App Intent dispatch, sync, ACK or iCloud sharing. No app was launched or registered during signing or transport.

Source remains `f0b1de974750e5430bdfc747a3568e60aaba4f57`. The main app and four extensions changed CFBundleVersion from2026120702 to2026121001; marketing version1.5.2 and all other version-step plist keys were preserved. Signing updated the expected code signatures. The original App Intents metadata, entitlements, source app and original/signed01 copies were preserved.

## Actual signing

- Original minimal Mac2 helper: `388aa7b9df41639a88b57212d03684d35f3fcf42`; SHA256 `546dc93541e94d216f82f16ce83fbe5447652cf5eaf16629db9ac696019230b6`.
- One actual signing run:20:25:18.256–20:25:19.867 UTC; helper1.239s, wrapper1.625s. Controller12799 / signer12803.
- Signed output: `/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-02/Notebook.app`.
- Signing result: `ebca66822bd28f570236f9ed72c82bc9a9adb5988d41c8d0a6b88bba3d80f598`.
- Independent physical closure at20:29:48/49: `6f40a2e9dee5618cdffc1804754d705df8ac43a12fcde87e74f82f1b8e24afdc`; all48 recorded PIDs/47 groups absent twice.
- Self peak17,629,184B is a self-process observation, not an aggregate peak.

The earlier Mac1 version02 admission refusal remains a separate failed attempt. It made no app mutation and was not relabeled as success.

## Transport and receiving verification

| Item | Exact result |
| --- | --- |
| Immutable package | `notebook-qa-version-2026121001-d2f85ca0.tar.gz` |
| Size / SHA256 | 28,583,180B / `966f687614f799b53f8df693f099282c2ee0cdbbb24c4dee045e946435704bba` |
| Layout |223 tar members,137 regular files,79,457,414 uncompressed file bytes,3 app symlinks; no escaping path or unsupported entry |
| Mac2 packaging |20:38:56–58,2.12s; independently closed20:43:24/25, receipt `edcb7e9972dbba02a1ec83a5351952c9024094943a31cde8a389f4e72abc2f1b` |
| GCP custody |Exact size/hash confirmed after pinned SSH transfer; all package bytes retained |
| Mac1 receive |21:07:33.971–21:07:42.241 UTC,8.270s; one transfer, no retry |
| Receiver | `/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02/restored/Notebook.app` |
| Receiving checks |134 app members byte-exact;6 strict Team identities; main+4 extension versions exact |
| New allocated bytes |108,380,160B, within128MiB forecast; retained, not reclaimed |
| GCP result | `279f6d739492483e759ddb1a68af0bd6e8bacd4d273d0c0e79e5312f12bc4a33` |
| Mac1 result | `18c75509f7191a230aec8f9183c39b7078b1b043ff290c28d37797705f842b42` |
| Mac1 physical closure |21:09:45.631/46.412; all18 recorded PIDs/16 child groups absent twice; `10560d9cee6165c79ee01c35e72b57252352a14c7d8ca160bfe0120ed74b3234` |
| GCP physical closure |All4 recorded PIDs absent twice; `07d1af2f99fcba13bb7b6461874c46789bfd588087151e9c565b03f83c4d8819` |

The receiver rechecked current disk, memory and normal pressure before allocating the new namespace. Existing positive peer commitments, a4GiB disk reserve and2GiB RAM reserve were retained. The transfer did not change keychains, profiles, entitlements, permissions, Launch Services, Shortcuts entries, user documents or the old copies.

## Interpretation and next check

The source and emitted metadata already contain14 AppEnum cases. The earlier picker screenshot establishes12 visible rows, not total cardinality. A differing outer workflow action identifier alone does not prove the wrong host. See [the source/carrier audit](Notebook-AppIntents-Enum-Carrier-Audit-20261210.md).

The next separately qualified native check must establish the actual launched path, native Shortcuts presentation and App Intent host before running any Notebook action. This transport result does not close those gates.

Raw primary signing, transport and closure receipts are indexed in [the evidence manifest](Evidence/QA-Version-Signed-Transport-20261210/MANIFEST.json). Shipping Sync172 and Resume4 remain unchanged.
