# Native UIKit caret geometry — CI01 build passed; native cohort did not start

Frozen product source: 78f6e90fe032407b426de4b8a57951aeb89b8ca1.
Frozen CI control: ca7fe2ce6cf14d66e2339cde7288ca7fe122e599.
GitHub run 49160604486, attempt 1; job 151228340075; runner 1000033863.

## Actual outcome

The original dependency resolve completed naturally with exit 0 in 33.094459209 seconds. The original fresh build-for-testing completed naturally with exit 0 in 439.740588125 seconds. The generated test descriptor, original framework resources and all four signatures passed their original checks. This is an actual Apple build acceptance for the frozen source; it is not native-test acceptance.

The nine selected tests never started. The original xcodebuild test-without-building process had PID 18676, process group 18676 and Darwin birth [1797194765, 53630]. Its command lists the six affected original UIKit host methods, one original RichTableLayout method and two original RichTextDirection methods. The test process reached the unchanged 360-second deadline with a zero-byte test.log. No XCTest case or xcresult acceptance was observed, so the result is NATIVE NOT_RUN. There is no assertion failure in this run.

The original lifetime receipt reports 391.644574625 seconds including termination and return, rather than 360 seconds of actual process lifetime. Its return code is -15 and its recorded cleanup sends SIGTERM only to the originally owned process group. The process was reaped and the group closed. The deadline and total lifetime remain separate facts in QUALIFICATION-01.json; this proof does not shorten or relabel either.

## Diagnostic and physical closure

The independent startup sampler observed 182.774022792 seconds without native output. Its own declared sample deadline was 15 seconds and actual lifetime was 15.874344 seconds, with timeout and return -15. Its diagnostic error and raw receipts are retained. It sent no signals to the native target and did not change the native deadline. There is no sampled stack from which to infer why xcodebuild did not produce output.

All seven original phase children were reaped and their groups closed. Both actual GUI labels and their ProgramArguments join the coordinator and submitted property lists. The native worker and build worker identities were absent before terminal receipt acceptance. The owned simulator returned Shutdown, the original local lock was available, all 449 source inputs stayed unchanged, and the independent pre-return and post-return absence samples were empty.

PHYSICAL-CLOSURE.json SHA256:
a1e5050426dc82e26ceec970e93c7dea507b97ce93898c2038de2f9935933407.
The physical status is OWNED_SCOPE_PHYSICALLY_CLOSED and native status remains NOT_RUN. No retained source or product was deleted and the next owned allocation is zero.

## Independent readback and retained build

QUALIFICATION-01.json SHA256:
33faed133430b0995667c9ec0d6eab6fd7d3c6933af986b9509d0628c4607d7a.

All 94 producer evidence files were verified by size and SHA256, all 13 control files against the exact frozen Git commit, and all 449 source inputs by Git blob, mode, size and SHA256. The source contains 9,047,601 bytes. The original four dependency pins and their clean checked-out revisions were preserved.

All 319 Products, totaling 253,865,699 logical bytes, were checked individually by size, mode, SHA256 and ZIP CRC. The two original AppleDouble entries are recorded separately. Products.zip is 81,403,768 bytes, SHA256 8db5eeeff22f5fad2435ef21cd499f76dbf6ee03c1c4f89f5683eb5a3f8661da. The Products manifest SHA256 is 44917aa646c04c5957f36e3b46b294f56d16d744a4f2056e63fe21b2defc03c4.

Artifact 16696985017 is 84,519,755 bytes, SHA256 41932e3985898cc6fd6ac856569ba2dbc13afa838eeeb49918548333eefed152. Full job raw is 4,221,728 bytes, SHA256 ed701f8a7f8aeeed266ecad214d3a995c98177bd15ca96a30d85f1f8e416787a. The artifact and exact Products remain protected at /mnt/development/projects/evidence/notebook-uikit-native-caret9-ci-ilan-3ebed39c/fresh01/artifact-16696985017.

The GCP custody worker PID 1283685 and all five child groups were independently absent twice; receipt SHA256 8ec7214edc181a467016f45b8381e1da563481d44e0b37640e7a601f6a7f0091. The finite metadata watcher PID 1272420 was independently absent twice; receipt SHA256 75c7cb999bbe95b0a591294a9df04adb89066b8ecef0fafc333670901ff063ae. Mac1 and Mac2 allocations remain zero.

## Source and continuation boundary

The source uses the accepted private UIKit selection cache for native caret rectangles and horizontal navigation. The arrow fixture measures Notebook's physical point-entry contract with an independent UITextView position and the caret rectangle of that same position. It does not claim UIKit keyboard behavior. The original 0.5 tolerances and all other fourteen host methods are preserved.

The nine-case cohort covers only the six affected host methods and three original direct caret consumers. Empty or hidden-only UIKit cells, exhaustive mixed-bidi affinity, device behavior and whole-app behavior remain outside this result. The pre-existing empty-cell geometry assertions are in a macOS-only TableGridTests file.

The qualified Products may support a separately reviewed test-only continuation on a new isolated hosted runner with the same exact source, nine selectors, original generated descriptor, toolchain/runtime, four pins, resources and signatures. Such a continuation must retain this zero-start failure and must not rebuild or change the 360-second native deadline. No native acceptance is inferred in this proof.
