# Callback BFT06 failure and BFT07 actual entry

This is a checkpoint as of 2026-12-11 07:47:47 UTC. BFT07 is compiling. No callback runtime case has been executed, and no callback test bundle or runtime PASS is yet claimed. The previously accepted four application UI tests remain accepted without a repeat.

## Preserved BFT06 failure and handback

BFT06 used test source edb2179257b477514e4be40f0aa945084aa71105. Actual Xcode exit was 65; the build ended at 07:38:25, and RESULT b6832bbed5e48c1ceb2d23e9c3b70760d3e6afb3185a2d7571828fda7d417a5e was written at 07:38:30. All compiler errors point to WidgetDataTests.swift: two Mac alert-presentation blocks at 224–239, and the nil attached-sheet assertion at 320. The production showReportsWaiting method is explicitly macOS-only in Workspace.swift, and those sheet APIs require the existing Mac NSWindow fixture.

External physical closure ce8c25042812f02daf6cdf140b530ee24b402a80115ee98c39bc5d58dabb829f recorded eight actual PIDs and 46 owned process groups absent twice, with intervals over five seconds. Both operation and workspace locks were free. Managed lease ef97 was not involved: the completed BFT06 lease was 79512a1e4d83dcd7462ea639, finished with exit65. Its lease receipt is 3dccffbc438ea2ff5a1f38721e605b732cf01726bcb6ab555f7c5135a670f6a3. Source and prior app product mismatch lists were empty. Zero tests or devices were dispatched. Root may release only future build demand; retained outputs remain on disk.

## Exact correction and source review

Commit 907a4210b528395c3333ba3d0189d045d87182a0 is pushed and was read back at the exact remote head. It adds six conditional lines only, guarding the two Mac sheet-presentation tails and the final Mac no-sheet assertion. All three shared stale/missing/repeating-todo data test bodies remain compiled on iOS; every original Mac assertion and statement is preserved.

Independent reviewer native_quality confirmed the exact diff 85a5d3a37eef5be2a20d238692b3932af49d5acad78bb39960ed5d5af8780a46 and file 8b94b90b7bdd6b501fc840953e16599210a79181981d73817e4ac8f26874cd28 against the actual platform definition. The reviewer acknowledged the omission in the earlier mixed-file applicability map. No edits, tests or Mac calls were made by this review.

The new 710-input manifest is 59ab99425454f8a4f730d02f5f52f0f56b895a3a265e29d967325daf8b558393. All 605 inputs outside NotebookKit Tests remain byte/mode identical to frozen f0; there are still 53 changed test inputs relative to f0 because WidgetData was already in that set. The selected callback file remains exactly 4f0350c9e15055f92d35a1c5ff5b8902af7e3fd6dc01eecc87dc2c195a3a3c13. The full new source is identified as 907a, never relabelled as f0.

## Actual BFT07 admission and entry

Root delegated one original-bounds BFT07 after fresh fit, retaining full prospective Apple recovery demand of 128 MiB NEW / 1 GiB RAM plus ordinary metadata 128 MiB NEW / 0.5 GiB RAM, own 3 GiB NEW / 3 GiB RAM and the original 1 GiB disk/RAM operating margins. The accepted physical returns were BFT06 ce8c, sign/export e07, Sidebar09 c29c, PRO01 native59 run07 9c78 and Apple recoveredbatch02 2070.

One source-only stage copied the prior immutable edb tree and replaced only WidgetDataTests.swift. Both old and new 710-input trees were verified. Actual stage receipt is 46eca22eb51091483f3865ca91c5835d756600b949b2da37c8a35ffbe91ebcb6; complete identity chain is 3a082fd4350600469296fa20b3207062b0f4412d6a2ecda1fa715332ed394d76. The v8 controller and observer have only consequent source/hash/path binding changes, not command, assertion, timeout or guard changes.

Admission 0bb1079039e937bcca65ecf5f92aea9bd571f363422ed6952df68a58f49b05b7 was created at 07:46:10.220688 UTC. Its absolute deadline is 08:16:10.220688 UTC. The fresh actual free disk was 9,320,943,616 bytes; rounded free RAM was 41% of 16 GiB; pressure was 1. The original 1500-second command / 1800-second whole / 180-second closure limits remain.

Actual compiler entry was 07:46:15.555370 UTC, through the already trusted SSH path and unchanged normal m1 Aqua launcher. Actual transport was 32033, launcher 32034, wrapper 32035, controller 32036, managed build 32116 and Xcode 32121. Managed job key is ef97e46173f1b841d8f5e040; workspace lock is 9aa15dc172618ae274839644.workspace.lock. The shared four-pin package cache remained unchanged, and only eight owned source trees were copied.

The receipt at 07:47:47 still showed the managed lease running, actual Swift compilation and no error lines. No terminal, product acceptance or resource handback is claimed by this checkpoint. Native execution needs a separate fresh admission after a real qualified BFT result and physical closure.

Raw preparation-state files are preserved as historical inputs; the actual stage, admission and entry receipts establish subsequent execution. Raw log/diff whitespace is preserved for hash fidelity; only those data artifacts are excluded from the publication whitespace check.
