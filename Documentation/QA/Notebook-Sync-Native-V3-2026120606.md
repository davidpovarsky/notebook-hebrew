# Notebook Notes Sync — direct native receiver v3, 1.5.2 (2026120606)

## Regression and design

The 0604 physical iPad report showed invalidInput in the secondary finishNotification action. The report disproves physical acceptance of 0604. The 0605 experimental direct receiver was signed but withheld: after Replace in the iPad simulator, duplicate same-name workflows remained and the actual receipt log identified the OLD primitive path despite connected UI.

Product source: 997af1f0590eb7270d240acdee2674bf586817f5. The direct AppleNotesNotificationIntent receives exact Associated Content, reads the original app-owned row, validates the source, action, route and connection nonce, and completes connection checks inside the receiver. It returns the original JSON as a String for actual sync work. Separate v3 notification titles (EN/HE) and nonce kind prevent old installed title filters from handling new probes, and the secondary finishNotification operation now rejects connection requests. Existing batch ledger and checkpoint ordering remain unchanged. Existing sync routes may still be accepted by the receiver.

## Shortcut and distribution

Cherri v2.3.1-p10r15-trigger-preview.1, compiler source 174bddee87313445c3ce16e2e27af696bbe118f5, compiler binary SHA256 dfed893fc4d61e62108972fd4b57151d0881780dba78006cf3f4dc7ab928014b. 164 native actions, one direct AppleNotesNotificationIntent; no iTorahBridgeIntent actions and no secondary finishNotification calls for connection checks. The two secondary transport acknowledgements on real sync completion are retained. App-focus and notification triggers retained.

Unsigned SHA256 f54233a384a62467649936dfa98e5a7902d275d4b6ed2d72c5c5c969d31d0f47. Signed AEA1 artifact 36,906 bytes, SHA256 858fb28ed780ad1d4df8d5bb3d75730ec7eb50b4041bbc6166f8dc6539613d12.

[Signed shortcut](https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/a10510da6f3b1de2ec8a363fe173ddb8cc24fe67/Tools/Shortcuts/Releases/1.5.2-webarchive-native-v3-20261206/Notebook%20Notes%20Sync.shortcut) requires 2026120606 or newer. Stable source advanced by fast-forward; live catalog and signed file HTTP 200, exact SHA verified. Resume unchanged.

## Verification

- Final-source Swift focused tests: 15/15.
- Clean iPad Air 11-inch M4, iPadOS 27.2, dedicated device 0E652702-A467-4C4C-AA2C-D01A9550821F. R1/R2 failed before app connection because of Shortcuts onboarding/editor navigation, retained as evidence. R3 reused the exact signed workflow already imported on that otherwise fresh simulator, enabled notification automation, and passed HE and EN connection (one XCTest, 270.552s, zero failures).
- Direct native receiver logs: 2026-12-06 17:13:17.664 Mac time, Native connection receipt accepted; titleLanguage=he. 17:13:49.369, titleLanguage=en. Thus not an old primitive receipt or just a connected UI assertion.
- iOS archive and AppleNotesNotificationIntent metadata audit passed; IPA signature and five bundle identities verified. 38,506,720 bytes, SHA256 b14358e7a2af7b5c32fc7db821f02865f9c6dd27b5b19e0bbb916485b0cea8f4. Exact new shortcut embedded.
- Encrypted archive verified readback: IPA 38,506,720 bytes; xcarchive ZIP 50,851,107 bytes SHA256 cff675af30f53c4eaea2baf891a8afdde47a57e23f4686d022c578cf472e5425; QA ZIP 2,985,148 bytes SHA256 02cad73542aa3908176904f36bb35096303d3acb661f182abe48ef049047eb8d. Local files retained.
- Apple validation and upload exited 0. App Store Connect build/upload e1bf1398-b3ab-4aed-a3fa-b505b45f0235 verified 2026-12-06 16:20:43.908014 UTC: COMPLETE / VALID / IN_BETA_TESTING, member of existing internal group בדיקה.

- Stale-shortcut negative test: reused the separate 0604 iPad simulator (prior 0605 test had proved an old primitive receipt), with one existing enabled notification automation, no v3 shortcut import. Exact 0606 product build showed the no-response installation/retry UI, cleared the spinner, and never became connected during the full 120-second inverted assertion. R2 XCTest PASS, 173.271s; retained first attempt had stopped at an Xcode version preflight timeout. No physical-device claim.

## Physical acceptance

Both Mac device inventories found zero physical iOS devices. The physical iPad, actual 339-note export/import, rich attachment fidelity and locked/background continuation remain unverified. Once the compatible TestFlight build is available, remove only the superseded Notebook Notes Sync shortcut/its duplicate automations, retain unrelated shortcuts and all Notes data, install the new signed file once, enable the single Notebook notification automation and retry. Do not reset sync data or delete notes.
