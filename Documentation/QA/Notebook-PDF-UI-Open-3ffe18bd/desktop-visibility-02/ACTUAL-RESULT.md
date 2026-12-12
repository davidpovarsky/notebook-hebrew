# Actual desktop visibility diagnostic02

Outcome: CAPTURED_ONCE; physical scope fully returned. This is desktop evidence, not PDF opening or permission-change acceptance. No occlusion guard was changed.

The exact reviewed24188675 source entered at2026-12-12T02:05:45.141527+00:00, controller1505/PG1504. Existing Aqua501 child1513 used /usr/bin/osascript with the explicit bool/no-args binding. Actual CGPreflightScreenCaptureAccess returned true at2026-12-12T02:05:45.420Z. No access-request API was called.

Selected CG metadata completed at2026-12-12T02:05:45.467Z; capture began2026-12-12T02:05:45.471385+00:00 and ended2026-12-12T02:05:45.803777+00:00. One active NSScreen1920×1080. Exactly one full on-screen composite PNG, not a window-only screenshot, remains on Mac:

/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/pdf02-desktop-visibility-02/DESKTOP-COMPOSITE.png

Bytes1287854; SHA-256 2538e5474594224a13bc11946f086784ae8d5e2019cdb8170fb41c2882bf728f. No image was copied to GCP.

Window51 Notification Centre/PID34292/layer21 and window37 Dock/PID34225/layer20 still advertise alpha1/full1920×1080 bounds. Window2991 loginwindow/Force Quit Applications/PID171/layer8 advertises alpha1 with X299/Y408/W392/H458. The image must be inspected before drawing any inference about actual opaque coverage; these CG records alone do not add new visibility proof.

RESULT SHAff5d3890b4d5bbe407b696a221891e6b3054e62616583889d092305759e33d0c; core closurec4364864a9f0b88e75226eec261d0575d6e580893b8058cfa69dbbda562740bc. FULL391f1ae31fcc7dc92f4761dcb9e8306eef1b6f1a9aa2e0ff9ac3c5d698b9e4e2 at2026-12-12T02:05:49.428014+00:00:12 recordedPIDs/11PG absent twice. External observer1525/PG1524 naturally exited0. Whole entry→FULL4.286487seconds, below30. No app launch, UI input, TCC request or protected-state write. State1e092/session2f26/private97B3aad hashes rechecked unchanged; exact PDF02FULLb969/locked02fd retained. No current scope or successor.

Fresh entry freeDisk7747780608B/estimatedAvailableRAM8418135900B/pressure1/producerRowsempty. The reviewed source conservatively charged ordinary(.5RAM/.5NEW), PACK(.5RAM/.5NEW) and the private-export(.25RAM/16MiBNEW) tuple. Its labels preserve source-preparation wording: root reported PACK actually dispatching before this entry; PRIVATE02 had already fully returned with exporter never entered. The extra private tuple was only an over-reserve, not an active-owner assertion. PACK later reported FULLf75d5020 at02:06:12.954, after this diagnostic's return.

Provider JSON wrappers preserve original tool output strings with embedded Mac receipt hashes. Their GCP wrapper hashes are distinct; no Mac receipt bytes were reconstructed. The failed01 and its explicit unavailable-binding result remain intact. No Git push performed during the parent's transfer interval.
