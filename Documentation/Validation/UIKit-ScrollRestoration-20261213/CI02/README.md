# UIKit pending scroll restoration — original Native3 PASS

Frozen source: b533771df231b81d624708a005833854b558101c, parent 6ef1923475ccd20f2ced15ebcd262b20e701d11a.
Frozen test-only controller: 6f9458b201fa4d3fe1bd1ec7bd381ad7781e1969.
GitHub run49170815895, attempt1; job151260949094; runner1000034004.

## Actual acceptance

All three exact original UIKit methods started and passed once, with zero failures, skips or additional cases. The unchanged strict qualifier was independently re-executed against the retained raw test.log and xcresult summary/tree. It agrees exactly with RESULT.json and EXACT3-QUALIFICATION.json.

| Original method | Raw case result |
| --- | --- |
| testReentrantUIKitLoadCompletionCannotRestoreSupersededScrollMapping | Passed,0.796s |
| testUIKitNewerScrollRestorationSurvivesEarlierTimeout | Passed,2.895s |
| testUIKitNewLoadRetiresPendingScrollRestoration | Passed,0.250s |

The native xcodebuild lifecycle completed naturally, exit0, in238.904418709s within the original360s deadline. XCTest case execution3.941s is a separate measurement. Resolve25.735723334s, retained-Products extraction1.140460334s, simulator boot/bootstatus, both result extractions and shutdown also completed naturally.

The original0.8s main-queue timer is unchanged. The source uses a UIKit-only pending request generation and cancels pendingPlace at the beginning of the original public load, before inset/content changes. The expiry callback clears only its own still-current request. AppKit and the original restore API remain unchanged.

The retained timer diagnostics show:

| Case | First request age at intermediate check | Second request age at that check | Second request age when expired |
| --- | --- | --- | --- |
| 0 |0.994192833s|0.440943083s|0.806951333s|
| 1 |0.946894833s|0.420331667s|0.807884208s|

Thus each older timer had reached its scheduled interval while the newer pending request remained intact. Both newer requests expired at least0.8s after their own request. The load cases record load2/load3, visibleTop0 and pending=false. The unchanged original reentrant-load regression also passed. All15 earlier host methods/helpers remain byte-preserved; only these three methods were selected.

## Exact retained build, source and closure

The first fresh build was run49167631516/control1938fa78247a4e798b2b5b38dfaad3017ace76ae. Its BFT passed but XCTest had0 starts before its original360s deadline. CI01 proof0f4f8b25d35e618f44f01ff19bb48e9811f7d6be remains unchanged. This continuation requalified that exact retained build and did not compile again.

All15 pinned donor receipts and all94 original donor raw files were verified again. Current requalification used the same Xcode27.0/27A266a, SDK27.0/iOS runtime24A434, four exact dependency pins, four signatures, original resources and unchanged generated descriptor.

QUALIFICATION-01.json SHA256:
da752a52ac097be414a8ec5867b2dd88c359dfc3847b148dd4c880ac5d18048f.

All127 current producer files were checked by byte length and SHA256. All15 current control bindings match exact Git. All450 source inputs,9,066,379B, match Git blob/mode/length/SHA256; both original/current source-manifest joins were verified.

All319 Products were verified by byte count, mode, SHA256 and nested ZIP CRC, including separate accounting of the two original AppleDouble entries. Logical bytes254,323,609. Current retained Products ZIP is81,507,312B, SHA2562c15b4a131a923d7c9fdb7f78c4e7c7df4ff3e1454dd931bf4ba008fb05aff7f. The319-file manifest is unchanged from the donor:af7095f17eff1a770a07b6b4d851caee86fa43100b967ec2b939cd8909b36cfe. The current repacked ZIP has a different archive hash; the exact319 payload entries and modes remain unchanged.

PHYSICAL-CLOSURE.json SHA256:
43f1163429b134a812af511e7bfdbe7f6460e0370ea973d451174d7f108838a0.

All eight original child phase groups exited naturally and were reaped, with no timeout or cleanup signals. Actual GUI labels/programs agree with the coordinator and worker birth/absence records. Simulator Shutdown, original lock availability, unchanged450 inputs and both independent absence-sample pairs were checked. Next allocation0. Diagnostic NOT_SAMPLED.

## Durable bounded custody

Exact outer artifact16700572452:83,400,225B,
SHA25604184d1042a883ac7fdf9e3677c752c0c094eab9f54bd3607f6ddcb87820d728.

The protected original ZIP is:
/mnt/development/projects/evidence/notebook-uikit-scroll-restoration3-ci-ilan-3ebed39c/reuse01/artifact-16700572452.zip

Its127 indexed small raw files and original EVIDENCE-INDEX are extracted beside it. Products.zip remains a member of that exact outer ZIP; it was verified through bounded BytesIO without a separate retained Products.zip or expanded Products tree. Nested archive and per-product reads are each bounded at96MiB within the0.5GiB RAM forecast.

The initial1GiB custody profile refused before entry at free3,117,727,744B, below its unchanged3GiB guard. That failure and original script are preserved as CUSTODY-PREENTRY-REFUSAL-01.json and CUSTODY-REFUSED-SCRIPT-01.py. It did not launch a child or download an artifact. It is not relabelled as an admitted run.

A distinct smaller custody profile retained the exact83.4MB outer ZIP, at most16MiB indexed raw, at most64MiB job log and bounded metadata, with forecast256MiB NEW and the original2GiB separate disk reserve. It completed in8.64s, retaining87,963,974B payload. Its actual entry/children/output limits are in SMALL-CUSTODY-ENTRY/EXIT. Worker1364382 and five child groups were independently absent twice; receiptcd30c775e75c4f5674ac868a413f9e572ea3946ca7e59a9cb49a4b3855ab6417. Metadata watcher1342607 was independently absent twice; receipteb96d090abbc895f1421b0dd765d367321182f0c569421fcde648e24fa5fe687. No retained data was deleted or moved.

Full job raw:2,698,882B, SHA2561a934bf4dcc27cc2dc2d473045129f6e623d242b7450e93c98bc70f7962429ac.
Native test.log:5,390B, SHA2560cf8cd987efa057532dd879ca53473159112770db1d3de20a0a6590fdf6585a3.

## Scope and warnings

The raw preserves two original host appearance-transition warnings, two CoreUI catalog messages and a PointerUI message. The case assertions, original viewport state and real timer checks passed; this does not claim a generally warning-free UI lifecycle, complete Sidebar/navigation coverage or physical-device acceptance.

WorkspaceRestoration4 remains its separate accepted cohort; the source99ae writing-accessibility candidate is a different new cohort. Neither was replayed here. Shared Mac1/Mac2 allocation remains0.
