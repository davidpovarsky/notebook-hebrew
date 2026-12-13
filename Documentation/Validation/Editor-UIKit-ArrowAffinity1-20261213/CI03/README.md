# Original arrow affinity diagnosis — CI03 executed, not accepted

Frozen source 14050a391cea4867a7d4b98644ee671a7238fdb7; retained-build control 309fe347d5768035b1e0d1d3bc7b5be8bfc3f2b7. GitHub run 49156528384, attempt 1, job 151215286875, runner 1000033828.

## Actual result and measured evidence

Exactly testUIKitTableArrowsEnterTheVisibleRichCellEdge started once and failed once. There were zero passes, skips or unexpected test cases. The original XCTest log and xcresult test tree contain four assertion failures. The original strict acceptance qualifier rejects the run; this proof does not convert the diagnostic result into acceptance.

The four failures are preserved: within-row rightward entry into Hebrew with explicit LTR reports logical offset 0 versus the fixture's expected 4; its caret x is 177.984375 versus the selection-endpoint expectation 178.5 at the original 0.5 tolerance; reverse entry reports 4 versus expected 0; entry into the next row reports 0 versus expected 4. The xcresult summary lists the first failure, and the complete tree retains all four.

All twelve intended read-only JSON records were recovered without parse errors. ARROW-AFFINITY-RAW-READBACK-01.json SHA256 a1abcac2726fc5b6da5b8caf80860108f94eabffe236cce9a571bbacf115b61e preserves the original complete records plus source/geometry joins. In all twelve entries the actual displayed logical offset agrees with the separate UITextView closestPosition query.

The measured Hebrew/LTR case exposes a product inconsistency: hit testing agrees with the native primary position, but the drawing helper chooses the alternate insertion point from the opposite side of the text. The original fixture also guesses logical endpoints from the word's script and compares a caret against a selection-range endpoint. The two native APIs do not supply the same rectangle or affinity. These findings are separate; no assertion, tolerance, raw record or failed outcome is rewritten here.

Native caret x also differs from a raw insertion-point x in ordinary cases, so a proposed source correction must preserve native CGRect semantics instead of introducing a fixed pixel adjustment. This evidence does not prove UIKit keyboard-entry behavior. The follow-up fixture must state Notebook's existing physical point-entry contract explicitly.

## Native lifetime and unchanged retained build

The original xcodebuild PID 3122, birth [1797192051, 971327], exited 65 naturally after 286.55081575 seconds, within its unchanged 360-second timeout. The case duration in xcresult is 10.077008 seconds. No termination signal or timeout was used. The startup sampler did not run because output was present.

No compiler was invoked in this continuation. The exact donor run 49153652899 Products were requalified with the same original source, Xcode 27, SDK 27, runtime 24A434, four dependency pins, generated xctestrun, original resources and four signatures. The donor's 462.249863-second BFT pass and its zero-start Native timeout remain separate historical results.

All 1,286 producer evidence files, 15 control hashes and 449 source inputs (9,039,445 bytes) were independently verified. All 319 Products (253,721,781 logical bytes) were checked by size, mode, SHA256 and ZIP CRC, with two original AppleDouble entries recorded separately. The unchanged Products manifest SHA256 is 0a2980bc222f519e75d4af9353020d610198505f034b9bf5d0dfc1322ea66b84. The newly packed Products.zip is 81,365,199 bytes, SHA256 27678d4ac0cf59cff0aa6f0eab1fee80a932132f4e3b6fb3c4dc640047d02984.

QUALIFICATION-01.json SHA256 fe32c923bd0f228f03e9e81c7c50198d8fe4b5b9cfc34c51c236469170253301 joins the raw test and xcresult failure, all original receipt hashes and the physical lifetime. All eight original phase children were reaped with their groups closed. Both actual GUI labels and program paths match; the owned simulator returned Shutdown, the original lock is available, source is unchanged and two independent absence samples before/after state return are empty.

Physical closure SHA256 is ada9fc16aa1c072611e6cec75d261448dbfab7c9bb4fc2c13d3783db6ab1f7c7. Native status is EXECUTED_NOT_ACCEPTED. Next owned allocation is zero.

## Durable retention and source follow-up

Artifact 16694042438 is 107,394,354 bytes, SHA256 38d999b8ce77ac2a1d3099678bb79ab7f97677e70a33607bde997f91c0c7422e. Full job raw is 2,761,285 bytes, SHA256 a8aabaf011964690cfb10b40692fc568d41c5e6d15a9479159db0f36a8ed6cda. The original native test log is 51,084 bytes, SHA256 65423b508a53f5d0fd9e749f3c358d2b81d2c16acd3c3d881a05b6437a946e92.

Archive and exact Products remain protected under /mnt/development/projects/evidence/notebook-uikit-arrow-affinity1-ci-ilan-3ebed39c/reuse01/. Every indexed producer receipt, raw diagnostic and full job log is retained in this proof. The GCP custody worker PID 1255187 and five child groups were independently absent twice (receipt 510a766a4599ba03835d330758d5c5fe95e7c957cef07cf0c1cdafd51d1ff5fb). The finite metadata watcher PID 1249704 was also independently absent twice (receipt c7a9baab766cce32f44f1e88ff642d4019aaa2775cb767a1d3fc1e3b26906193). No retained data was deleted and shared Mac allocations remain zero.

The separate follow-up source candidate 78f6e90fe032407b426de4b8a57951aeb89b8ca1 starts from root b8709ea7 and preserves the accepted Selection783 cache. It remains Native NOT_RUN until its fresh, focused Native9 completes; none of that candidate's expected outcomes are attributed to this failed run.
