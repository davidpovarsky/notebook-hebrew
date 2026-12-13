# UIKit scroll restoration — CI01 build passed; native methods did not start

Frozen source: b533771df231b81d624708a005833854b558101c (parent 6ef1923475ccd20f2ced15ebcd262b20e701d11a).
Frozen control: 1938fa78247a4e798b2b5b38dfaad3017ace76ae.
GitHub run 49167631516, attempt 1; job 151250760899; runner 1000033886.

## Actual outcome

The original dependency resolve completed naturally with exit 0 in 23.359993417 seconds. The original build-for-testing completed naturally with exit 0 in 401.151062208 seconds. The generated descriptor, original framework resources and four signatures passed their original checks. This is Apple build acceptance for the frozen source, not native-test acceptance.

The three selected XCTest methods never started. The original test-without-building process was PID and process group 16177, Darwin birth [1797198683, 541872]. It reached the unchanged 360-second native deadline with a zero-byte test.log; no native xcresult was produced. Actual lifetime including termination and reap was 360.130000083 seconds. Its return code was -15; recorded cleanup sent SIGTERM only to the originally owned process group. The child was reaped and its group closed. There was no assertion result, and Native remains NOT_RUN.

The exact selected methods are:

- testUIKitNewLoadRetiresPendingScrollRestoration
- testUIKitNewerScrollRestorationSurvivesEarlierTimeout
- testReentrantUIKitLoadCompletionCannotRestoreSupersededScrollMapping

The last method is the unchanged original reentrant-load regression. The first two use the actual UIKit inset path and original 0.8-second restoration timer. All 17 host methods and existing assertions remain frozen; only these three are selected.

## Diagnostic and physical closure

The independent sampler observed 293.287619625 seconds without native output. It declared a 15-second sample deadline and actually lasted 16.262249792 seconds, with timeout and return -15. This budget overrun remains explicit. Its original diagnostic error and receipts are retained. The sampler sent no signals to the native target and changed no native deadline. No sampled stack was produced, so this proof makes no causal claim about the zero-output startup.

All seven original phase children were reaped and their groups closed. Both actually submitted GUI labels and ProgramArguments join the coordinator, original worker identity and terminal-absence receipts. The owned simulator returned Shutdown; the original local lock was available. Both sets of independent absence samples were empty, and all 450 source inputs remained unchanged. Next owned allocation is zero.

PHYSICAL-CLOSURE.json SHA256:
0dc1c29bf3b1ad55ec1f9c6cf5b0dddd691153719cec4ddbf368f036c8ca8701.

Its physical status is OWNED_SCOPE_PHYSICALLY_CLOSED, while native status remains NOT_RUN. This proof does not convert provider close-step success into evidence without checking the original identities and receipts.

## Independent readback and exact Products

QUALIFICATION-01.json SHA256:
504bd9a28ac65d312109a784ad77b27583b924d510ac00b8b1596bdf71d4382b.

All 94 producer files were checked by size and SHA256, all 13 control bindings against the frozen Git commit, and all 450 source inputs by Git blob, mode, size and SHA256. Source size is 9,066,379 bytes. The original four dependency pins and their clean checkout revisions were preserved.

All 319 Products, totaling 254,323,609 logical bytes, passed individual byte, mode, SHA256 and ZIP CRC checks. The two original AppleDouble records are recorded separately. Products.zip is 81,507,312 bytes, SHA256 42289b66b744b3d8fce9ba772fecf5d20c15230dcd86bbe370b080307984398d. Its manifest SHA256 is af7095f17eff1a770a07b6b4d851caee86fa43100b967ec2b939cd8909b36cfe.

Artifact 16699367472 is 84,649,772 bytes, SHA256 c287394c3a2c327a2e0f022fadf88be8022163c798b81ac9ae2edc129b234fcb. Full job raw is 4,250,228 bytes, SHA256 5afe0dc6949057c620ae1ec86512b1fac2b0267b39a5a63b96f11311cac4e85d. The protected original archive and Products remain at /mnt/development/projects/evidence/notebook-uikit-scroll-restoration3-ci-ilan-3ebed39c/ci01/artifact-16699367472.

GCP custody worker 1332466 and all five child groups were independently absent twice; receipt SHA256 490ffc84ee03306a4b192106106acfb90c8498fcdde0f365022ffb3dfc8c93b5. Finite metadata watcher 1313071 was independently absent twice; receipt SHA256 d068c524708d35e69d01950339c4e5a7f24713e9d1d2259c5d6c44dc813ef00c. Mac1/Mac2 allocation remains zero.

## Preserved readback error

The first additional readback assertion mistakenly compared the original-driver manifest object with the distinct public manifest wrapper. The wrappers have different schemas and source/ path prefixes. READBACK-QUALIFICATION-FAILED-01.json retains the failed check and its exact script/output. The corrected readback proves byte-exact equality to original-source-manifest.json and verifies every row against the public manifest after its documented source/ prefix mapping. No runtime source, fixture, test, archive or producer receipt changed; no native process was run again for this correction.

## Continuation boundary

The qualified Products can support a separately reviewed test-only continuation on a new isolated hosted runner with the same source, three selectors, original generated descriptor, Xcode/SDK/runtime, pins, resources and signatures. That continuation must retain this failure, avoid fresh compilation and preserve the 360-second native deadline.

There is no native acceptance for the two new timer/inset cases in this proof. WorkspaceRestoration4 is a separate frozen candidate and run; its outcome is not inferred here. Previously accepted unrelated UIKit cohorts were not rerun.
