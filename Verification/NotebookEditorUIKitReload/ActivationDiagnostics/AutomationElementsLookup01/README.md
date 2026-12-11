# Original UIKit activation lookup: public automation elements

This source candidate follows the published actual diagnostic run in commit
21e1e8e30f5526c1e7c7a4405f3f8edad71fc5f5. That run executed the original four
reload methods: one passed and three failed during the initial five-second
activation lookup. The three attachments recorded zero matching identifiers
on the queried paths while the original window and editor remained attached
and foreground. They do not establish that the SwiftUI control was absent.

## Source change

Only the existing `activationElements(in:)` test helper changes. It reads the
existing public `NSObject.automationElements` property alongside the original
UIView, accessibilityElements, and indexed-container traversal. It uses the
same visited-object deduplication and 1024-node bound. It does not set
automationElements, change the product view, create a proxy, call the session
activation callback directly, or change the original selector.

The exact identifier/button/enabled/frame eligibility predicate, exact-one
match requirement, five-second wait, foreground check, native
`accessibilityActivate()` call and Boolean success requirement remain.
Every byte outside that helper, including all nine existing test methods,
is unchanged. The original four-method execution gate is unchanged.

The lookup now records per-container array counts and dropped values, finite
indexed counts skipped by the existing bound, and indexed reads that returned
nil or a non-NSObject value. Known traversal loss prevents returning a candidate:
a single observed match cannot prove uniqueness across skipped branches.
Negative or NSNotFound indexed count values are recorded separately as unknown
coverage and also prevent returning a candidate. No unsupported/no-child
meaning is invented for those values. A nil array alone is not labelled a loss.

Candidate01 is retained as the reviewed draft. Candidate02 adds the conservative
completeness prerequisite requested by the independent reviewer. The incremental
and full diffs, original input hashes and installed public-header read are retained
alongside the source.

## Primary contract and execution boundary

Apple documents automationElements as an iOS17+ MainActor NSObject property.
The original NativeHost targets iOS27.0. A bounded read of the exact installed
original SDK header confirmed the property and its existing default behavior.
The header's NSNotFound default belongs to indexOfAccessibilityElement, not
accessibilityElementCount; it provides no basis to treat an unknown count as
proof of an empty indexed path.

Primary references:

- https://developer.apple.com/documentation/objectivec/nsobject-swift.class/automationelements
- https://developer.apple.com/documentation/uikit/uiaccessibilitycontainer
- https://developer.apple.com/videos/play/wwdc2023/10035/

This is a harness-coverage hypothesis, not a proven runtime fix or a product
lifecycle acceptance. No native test or build was run for this candidate.
The previous .375GiB native forecast was retired after the measured run.
The previous owned2982 simulator was retired only after complete raw archival
and physical closure; all original source, signed app, Products and evidence
remain preserved. Any next execution uses the original build/native route with
a fresh source/resource/ownership admission.
