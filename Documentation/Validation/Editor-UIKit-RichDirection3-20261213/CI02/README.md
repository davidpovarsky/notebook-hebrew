# UIKit rich direction — CI02 native acceptance

## Result

The three original RichTextDirectionTests passed exactly once on source
607492c48cb67b83d7ae26d49236a08130a6f433. Raw XCTest output and the independently
extracted xcresult agree on 3 passes, 0 failures, 0 skips and no unexpected cases.
The original test command exited 0 after 259.508326 seconds, inside its unchanged
360-second deadline. Its PID 2989 was reaped and its private group closed naturally,
with no signal sent to the native test process.

- testAutomaticCellAlignmentUsesVisibleTextInsteadOfRichMetadata
- testExplicitCellDirectionOverridesTheFirstVisibleCharacter
- testImportedAutomaticParagraphKeepsNativeWritingDirection

The separate physical-close step completed at 2026-12-13T16:35:00.026156Z. It
confirmed both GUI labels absent; two process-absence observations before and
after native state return; all 448 source inputs and package pins unchanged;
the owned existing iPad simulator Shutdown; the original local lock available;
and no next-phase allocation. See native/PHYSICAL-CLOSURE.json and its linked
native-state and process receipts.

## Exact retained build

Control b4b192134d1efbe21755534ad6e06a98fe8a26ca ran as GitHub Actions
49133227336 / job151140985005 on runner GitHub Actions 1000033695. This was a
test-only continuation of the original successful BFT in CI01, not a new build.

The prior artifact16683595553 from run49128325480 supplied all319 original
Products. The adapter rechecked the prior receipts, unchanged source448,
Xcode27.0/27A266a, SDK27.0/runtime24A434, original unmodified descriptor,
four bundle signatures, framework resources and the same four pinned packages.
BUILD-RESULT correctly says RETAINED_BUILD_QUALIFIED_TESTS_NOT_RUN and
compileInvoked:false. Native acceptance is in the later RESULT and xcresult.

The startup diagnostic remained NOT_SAMPLED because the native process produced
output before the 180-second no-output threshold. Its thread joined; it did not
change the original test driver, deadline or result. The prior CI01 timeout
with zero observed test starts remains preserved without a retroactive pass
or an invented diagnosis.

## Custody and reproduction

The complete provider artifact16685350095 and Products.zip are retained at:

/mnt/development/projects/evidence/notebook-rich-direction-uikit3-ci-ilan-3ebed39c/artifact-16685350095.zip
/mnt/development/projects/evidence/notebook-rich-direction-uikit3-ci-ilan-3ebed39c/artifact-16685350095/Products.zip

The provider artifact is83031375 bytes, SHA256
31e1edb3330deadeb1692dcc23a9d609e9fc1910105ec3010204926578d594b8.
All127 indexed evidence files were verified by size and SHA256 on GCP.
EVIDENCE-INDEX paths are relative to native/ in this Git proof (and to
evidence/ in the provider artifact). Its SHA256 is
22fbb0dd52ae74ec7bf5bf68b7b8c1046c95afd8e8dee093459da6c8d3611e7b.

The repacked Products.zip is81168138 bytes, SHA256
aad132d645f3ae71d4e5f9d45802923077ded452b65b792a51f5a57c63c2fd03.
All319 members,252958885 logical bytes, retain their exact original modes,
sizes and SHA256 values. The manifest is byte-identical to CI01:
8323a49f64b138be1d670a047f8cbc0d2abe973bd8bf2811b68ffb81998c0b85.
ZIP container metadata changed during repacking; this is not presented as
byte-identical transport to the input archive. Both archives are retained.
GCP-CUSTODY-01.json records full verification, including CRC.

No existing accepted cohort was rerun. This receipt proves these three
rich-direction behaviors in the original UIKit unit host, not all editor
features, physical-device acceptance or release. It does not restore the
historically missing301 Products.
