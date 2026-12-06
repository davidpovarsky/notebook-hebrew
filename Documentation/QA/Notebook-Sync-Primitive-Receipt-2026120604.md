# Notebook Notes Sync — primitive receipt hotfix 1.5.2 (2026120604)

## Scope

Physical iPad feedback on 0603 showed another data-type error on Return Result in the Hebrew connection branch. This invalidates physical acceptance of 0603 despite its simulator results.

Product source e397d0976d986ca1e3738866987a32b2cf685d3c. The new host-owned finishNotification AppIntent operation receives the exact immutable JSON route as a String. It matches a unique, already-received Notebook request with the original action, host, shortcut name, state and cleanup, and completes it internally. Connection acknowledgements preserve the exact nonce. No AppEntity is passed to a second Return Result action. No changes to notes storage, export, durable commit or checkpoint ordering.

## Compiler and shortcut

Cherri v2.3.1-p10r15-trigger-preview.1 built anew from 174bddee87313445c3ce16e2e27af696bbe118f5 (Dec 6 integrated compiler source), binary SHA256 dfed893fc4d61e62108972fd4b57151d0881780dba78006cf3f4dc7ab928014b. The isolated compiler-only branch 2450c8ec failed due to two missing Mail definitions and was not used.

163 native actions; exact changed positions 14,15,18,22,52,160. All other action parameters and triggers unchanged. Unsigned SHA256 f4410038f70f11d8fb3f7c2a343ff30e17d1eb320555b2cf163f6aebc09fa8cf. Signed AEA1 artifact 36,945 bytes, SHA256 a9b7287d3c9d916bf0f61107d63320371a6053a7544b72527cec769902549882.

[Signed shortcut](https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/4b27f71717d9ff16a404aed94567e53c918677eb/Tools/Shortcuts/Releases/1.5.2-webarchive-primitive-20261206/Notebook%20Notes%20Sync.shortcut) requires build 2026120604 or newer. Live distribution manifest verified HTTP 200, minimum build 2026120604; Resume unchanged.

## Verification

- Final-source focused Swift tests: 15/15.
- iPhone 17 iOS 27.2: actual signed import/Replace, HE/EN connected. XCTest passed 70.910 s. Additional log collector omitted --info and did not find receipt logs; wrapper exit 1 does not invalidate XCTest, but exact language proof was obtained separately below.
- iPad Air 11-inch M4, iPadOS 27.2: actual import succeeded; two initial UI harness failures due to iPad editor title and sidebar cell selection were retained, before app connection. R3 reused the installed signed shortcut, enabled notification automation and passed HE/EN connection, 74.435 s, xcresult PASS.
- Unified log on iPad: 2026-12-06 15:14:48.633 Mac time: Primitive connection receipt accepted; titleLanguage=he. 15:15:15.923: titleLanguage=en.
- Unsigned archive PASS, App Intents registration metadata PASS. Signed IPA and four extensions verified. IPA 38,500,874 bytes SHA256 5de96076eb1e05b0be9c73fc90b9b16e4c69bbeb74f943ff1b0fd81011e1e59c. Embedded shortcut matches.
- Apple validation and upload exit 0. App Store Connect build/upload f6d32038-926d-475c-b9f1-f9da9e4d3a21 verified 2026-12-06 14:18:07.710232 UTC: COMPLETE / VALID / IN_BETA_TESTING, member of existing internal group בדיקה.
- IPA and QA evidence archived with verified readback. QA evidence 4,758,000 bytes SHA256 a42733303be359f1f627067536419b22163d63f62628bac89dc0c1c9b63b4508. Signed xcarchive and zip preserved locally: encrypted archive upload hit Drive rateLimitExceeded twice; do not delete or duplicate the release.

Physical iPad and actual 339-note export/import, rich attachments and locked/background continuation remain unverified. Do not reset user data. After TestFlight update, replace the old shortcut with the matching signed file and confirm its automation is enabled.
