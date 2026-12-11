# Original UIKit4 activation diagnostics — actual failed run

Source **5e87016656bd9c9bd7e0825cd4ed1e0d576c3d1b** compiled successfully in the original host. The original four UIKit tests then executed once: **1 passed, 3 failed, 0 skipped**. This is **not** component acceptance.

The reentrant load/scroll-mapping case passed. The other three cases failed the unchanged five-second activation-element discovery requirement, before the native accessibility action or content-retirement assertions. All exact selectors, eligibility checks, owner/window requirements, lifecycle assertions, deadlines, and product code remained unchanged.

The three actual failure attachments report zero expected-identifier hits and zero eligible candidates. The original walk visited 30 or 31 objects, ended with no pending work, and did not reach its global visited-node cap. The app/scene and exact owned window were active, and the real editor was attached. These facts do not establish absence of the SwiftUI button: the fixture had not queried the separate public automationElements path, and the old completeness flag did not describe per-container count limits or non-NSObject omissions. No product or runtime fix is claimed.

## Physical return and retention

The native command ended naturally with exit65 after201.08 seconds. Both result extractions and simulator shutdown succeeded. Independent physical return **b3ace790** proves eight recorded PIDs/seven private groups absent twice, four original locks free, the owned simulator Shutdown, and exact436source/fourpins/signed131app/descriptor/current and historical Products. No further native run was chained.

The full1853-file raw packet, including Tests.xcresult and all three JSON attachments, was archived as **6f17bca6** and freshly restored with exact bytes, hashes and modes. The original Mac raw remains. To avoid duplicating57.96MB on the source host, only the verified decoded Tests.xcresult subtree was later retired; the archive, manifest, JSON/logs and attachments remain here. The archive recreates that exact subtree.

## Forecast correction and owned-device retirement

The .375GiB warm-disk forecast was too small for the observed initialized-device growth and is retired. Reported device data grew800,112,640bytes; global free disk decreased943,517,696bytes between entry and physical return. Those are separate observations, not an exclusive allocation or peak claim.

After verified archival, only the closed owned2982 simulator was retired with the original simctl custody, exact ownership, Shutdown, no-handle and normal-lock checks. Source, signed app, descriptor, all301current and602historical product files, and all1853raw files stayed exact. Full physical return **21d969e2** confirms the target UUID/path absent and both recorded processes/groups closed. The immediate measured global free delta was16,297,984bytes; the later independent free observation was7,283,838,976bytes. The later change is not attributed wholly to deletion. No replacement simulator or native retry was granted.

## Source investigation references

Apple documents automationElements as a public exposure path for UI tests, separate from accessibilityElements:

- https://developer.apple.com/videos/play/wwdc2023/10035/
- https://developer.apple.com/documentation/uikit/uiaccessibilitycontainer

A read-only lookup extension remains a source hypothesis until separately reviewed and executed through the original host. This evidence commit changes no production or test source.
