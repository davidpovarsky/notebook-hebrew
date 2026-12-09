# Notebook original UIKit adapter: preserved attempts, 2026-12-09

## Outcome and scope

**NOT_RUN_UNRESOLVED. None of the eleven unchanged `NotebookInlineMiniAppsTests` methods executed.** This record closes the first four attempts honestly; it does not convert a compiler failure, interrupted settings query, or source inspection into native acceptance. The public MiniApps factory remains closed. Mounted editor interaction, real input, durable save/reopen, app acceptance, physical devices and release remain separate gates.

The exact adapter source is Notebook `401b4711605f8b98896b1261cdc45e6c4fb14e61` plus an isolated verification fixture, with original Hanlin `4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0`. Fixture sources were frozen at `cb0260464e8ef2e0b50770342de5951cca623331`, then corrected at `78da630de2c427bea39d2a54991235f74726fcd2`. All eleven original methods and assertions are unchanged (test-file SHA-256 `74182c6ff5ee00bd7b0af0d93eb1fc329167ba1756af7f1cbeb8bdec04f3df76`). The latter commit changes only verification serialization/provenance; it changes no production implementation, test method, manifest, dependency, media gate, signing gate or permission.

## Actual execution

| Phase | Observed result | Native cases |
| --- | --- | --- |
| Strict original resolver | Exit 0 in 78.888 seconds; all 24 pinned checkouts clean; lock `819ab3a6…` unchanged | Not launched |
| Attempt 01, source cb026 | Stopped before compiler because one previously generated A2UI cache output was absent | 0 |
| Attempt 02, source cb026 | Original generator regenerated both outputs with exact accepted hashes; real settings query passed; real build-for-testing exited 65 after 126.754 seconds | 0 |
| Attempt 03, source 78da | Original no-peer guard observed PID 87973, parent 87968, then stopped before compiler; later readback found them absent | 0 |
| Attempt 04, source 78da | Real managed build-settings query exited 137 after 9.948 seconds; actual child 89849 recorded SIGKILL (-9), timeout false | 0 |

Attempt 02 reproduced a specific fixture serialization error: the copied PBX shell value carried a literal trailing backslash-n, which the original renderer escaped again. The shell tried to execute `notebookkit-resources.shn`. The generated failing shell, original unmodified resource script and full failed build log remain preserved. Commit 78da normalizes that one trailing newline before serialization; its emitted command equals the original main-app command after the required path rebase. The actual native resource script is not edited. This correction has not yet been proven by a successful subsequent build, because attempt 03 stopped at admission and attempt 04 was killed during settings inspection.

Attempt 03 captured only truncated process `comm`, so the transient process's command and owner are unknown. No process was killed or attributed to another agent. The current peer guard was retained, with fuller diagnostic capture added for a future observation.

Attempt 04 retained the 571-byte managed header log (SHA-256 `bd2e04465e9f7d86130d890bbc59b32e11481a45ec50b8dc6041648fe845593a`), wrapper result and actual managed lease. A targeted exact host-time log window contains normal xcodebuild initialization followed by disconnect, without a recorded cause of the kill. Unrelated daemon idle exits and an earlier Python signing warning do not establish OOM, TCC, a security block or the sender of SIGKILL. The first later 15-minute query missed the event window and is explicitly retained as noncausal evidence. No speculative heavy retry or weakened guard follows this record.

## Source, dependency and environment closure

Each terminal attempt rehashed its complete frozen source set and observed no changed file: 2,784 entries for cb026, 2,785 for 78da. Both original source exports remain available with Git blob/mode/SHA receipts. The strict 24-pin lock remains `819ab3a6376679e1264ed11ad0a462455a6e0889705b99f0b9b1d06685477b0f`. The original A2UI generator's twelve inputs and two generated-output hashes match the previously observed original results.

The original Aqua/gui501 route, per-process Xcode 27.2, real iOS 27.0 destination, normal automatic simulator signing, original LLDB scheme and TEST_HOST/BUNDLE_LOADER settings remain required. Attempt 02 passed both targets' build-setting admission. No final C11 app/test product, valid complete signature, xctestrun or runtime acceptance is claimed. Its owned simulator `FC5895B0-1B01-4526-A0FD-74673018A6B8` was created but never booted by C.

At 02:47:18 UTC the owned runner/wrapper/child were absent, the owned workspace lock was free and no native peer was observed. At 02:48 C transferred the Mac2 GUI/native lease and separately accepted original C20 source/cache to B for the distinct original media59 gate. The unresolved C11 source/cache were not transferred. C must obtain an explicit handback before any new native attempt.

## Evidence preservation

`INDEX.json` binds the exact receipts, full source export paths and raw mirror. At 02:51:12 UTC the GCP mirror verified all 112 raw files, 2,024,636 bytes, including original mode/size/hash records. Its 2,150,400-byte tar has SHA-256 `a2cc13f972a3913dafaf7923511fd3d0498141b8058aa642aacde9dbc43b3314`. Original Mac evidence remains unchanged. Raw logs, failed xcresult, runner scripts, settings, GUI receipts, exact-window system logs and all four terminal records are retained. This mirror is **not an encrypted archive or fresh encrypted restore receipt**; a coordinated archive slot remains pending.

The separately accepted original Hanlin metadata20 gate and its encrypted fresh restore remain valid only for their original source/scope. They do not cover these eleven adapter cases or the forthcoming actual mounted Notebook editor acceptance.
