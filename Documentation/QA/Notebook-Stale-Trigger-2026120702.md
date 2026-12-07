# Notebook 1.5.2 / 2026120702 — internal beta

Source: 40dd34903ed4021a661a54eb41ef8564e96d286d.

The physical iPad report on 0701 failed before WebArchive conversion with staleLease. Obsolete same-session, lower-epoch, well-formed requests now receive a read-only wait response from the prepare bridge; the original trigger remains explicit. Strict write authorization is unchanged. Scheduled receipts are retired on epoch change.

Prior focused SDK 27/27 and NotebookKit 7/7 tests passed, including stale-trigger rejection without ledger mutation and successful fresh continuation. Final host syntax parse passed. No claim of physical-device or full native multi-batch acceptance.

Build 0702 archive, AppIntent audit, distribution signing, five bundle verification, embedded shortcut hash, Apple validation and upload all exit 0. IPA 38,513,366 bytes SHA256 98fb9f1a9bcc662ff738512e4ebe5558af4682915b06df8a887c3b2b0f3fdfde. Shortcut unchanged from 0701, SHA256 7859dd54fb4df37eef4bc6b4f94a2c6c7f036935d730f9868533f08b1be21794; catalog unchanged.

ASC delivery 774ac6cb-438f-4932-b331-c7320f935ccb; upload exit 0, PROCESSING at 2026-12-07 12:39:10 UTC. ASC verified at 2026-12-07 12:40:38 UTC: build 2026120702 VALID, IN_BETA_TESTING, non-expired, membership confirmed in existing internal group בדיקה (87e4847f-6797-4b45-af74-739901d9e8df). The group automatically receives all builds; no manual group modification was needed. Physical acceptance remains open.

IPA and signed xcarchive retained in encrypted Development Archive with verified SHA256 readback. xcarchive ZIP 50,863,110 bytes SHA256 d63737eb20a8a037d2c2e02c84efa521503894d3b734f015013694b2ee764ecf. Evidence ZIP 13,962 bytes SHA256 0158fa66e6971fc9b9368c70fa83d596e98120f2ea9f208d7e58b2d00b8eea8e retained on Mac1 and verified private GCP copy; encrypted evidence upload quota-limited. Local artifacts not deleted.

Owner authorized internal TestFlight delivery; physical acceptance still open. Do not reset sync state or replace the shortcut for this update.
