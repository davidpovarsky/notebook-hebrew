# Existing TestFlight build readback — 10 December 2026

This is a current read-only verification of the already published build, not a new upload or acceptance of the PRO-02 candidate.

| Field | Observed value |
|---|---|
| Checked | 2026-12-10 15:48:36 UTC |
| Source of original release observer | 40dd34903ed4021a661a54eb41ef8564e96d286d |
| App | 6840483652 |
| Version / build | 1.5.2 / 2026120702 |
| ASC build ID | 774ac6cb-438f-4932-b331-c7320f935ccb |
| Upload / processing / internal beta | COMPLETE / VALID / IN_BETA_TESTING |
| Internal group | בדיקה / 87e4847f-6797-4b45-af74-739901d9e8df |
| Build belongs to group | true |
| Expired | false |
| Errors / warnings | none in returned upload state |

The existing original Tools/Release/Notebook/observe_release_build.py ran from its unchanged Git source and the existing approved signing environment. No validation/upload wrapper was invoked. No credential or token was copied into evidence. The removed legacy Python environment was replaced only for this observation by an isolated runtime under the owned PRO-02 observation directory; project dependencies and the release guard were unchanged.

Raw readback: Evidence/Release-Observation-20261210/ASC-0702-READONLY-attempt02.json
SHA-256: 6ffef8844f1f7ec89eb1592fca283a0cc7b63ac74c6ca0ecbec5d7de1c7e6746

The PRO-02 product-code freeze remains f0b1de974750e5430bdfc747a3568e60aaba4f57. Full app/native/physical release gates and explicit Notebook release-owner handoff remain open. This observation must not be used to claim the candidate has reached TestFlight.

## Candidate signing preparation

An isolated real Git checkout at 00db7efcbbea923887030ddf6207395f13d31790 was created from a verified Git bundle using the retained original repository. Its tracked tree is clean and all710 runtime/build input hashes and modes equal the native-tested f0b1de97 freeze. The original0702 worktree remained unchanged.

The original release preflight passed for allfive existing app/extension distribution profiles (valid through2027-09-07) and the installed signing identity. The default headless identity search cannot see it, so export must run in the established signed-in GUI context, exactly as the existing release tooling documents. No certificate, profile or keychain settings were changed. No archive/sign/export/upload was run.

Exact receipts are in Evidence/Release-Observation-20261210/RELEASE-CHECKOUT-00db7efc.json and RELEASE-SIGNING-PREFLIGHT-00db7efc.json. These prepare the candidate; they do not replace the explicit release handoff, native UI or physical acceptance gates.
