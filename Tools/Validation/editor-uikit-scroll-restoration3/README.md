# Original UIKit scroll restoration Native3

Explicit isolated CI adaptation on source b533771df231b81d624708a005833854b558101c, parent 6ef1923475ccd20f2ced15ebcd262b20e701d11a.
Fresh original build required. No retained Products or prior PASS is used for this source.

The original unit host, four dependency pins, build/signature/resource admission,
900-second build and 360-second native deadlines, owned children, GUI lifecycle,
simulator shutdown, raw+xcresult exact-once qualifier and Products retention are
retained from ca7fe2ce6cf14d66e2339cde7288ca7fe122e599. The build driver and diagnostic are byte-identical.

450 current original Git inputs are bound: the prior 449 plus the integrated
AttachmentPickerTests.swift. That accepted cohort is compiled but not selected.
The 17-method host fixture preserves all 15 prior methods and adds exactly the two
new scroll restoration cases. Only those two and the original reentrant
load/scroll method are selected. Native9 and reloadXCUI3 remain unselected.

Actual old and new expiry timestamps are measured by the native fixture; no fake
clock or timer replacement is introduced. A late overlap sample fails explicitly.
The later expiry must not occur before 0.8 seconds. Source, request API, actual
UIKit contentInset callbacks and original 0.5 geometry tolerance remain.

SOURCE-CONTROL-CHECKS.json records preparation only. Apple compilation and native
acceptance are NOT_RUN until the single reviewed trigger branch is pushed:
test/notebook-uikit-scroll-restoration3-ci-20261213-ilan. Shared Mac allocation is 0. Runtime resource admission remains live.
