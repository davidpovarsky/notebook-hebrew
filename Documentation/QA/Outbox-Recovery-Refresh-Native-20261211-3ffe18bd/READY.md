# Isolated outbox refresh: original Mac regression route

Draft [PR #11](https://github.com/davidpovarsky/notebook-hebrew/pull/11) remains pinned to `c84682089f25ce6381a93765da13bb0c55dea557`. This packet prepares two new methods in the existing AppleNotesSyncCheckpointBridgeTests class. Compilation and both regressions are **NOT_RUN**.

## Exact reused route

ORIGINAL-runner.py is byte-exact from the retained native evidence archive: SHA-256 416bb7165767dbcededc25611f373f04f60719ab69f425e7185b10c1b472bb2d. It previously completed ten different frozen-f0 cases. That result establishes the reusable route, not acceptance of this correction.

The original sequence is pinned SwiftPM resolve (120 seconds), swift test (650 seconds) with --disable-automatic-resolution --jobs 2, and an 800-second operation deadline. Retain source checks before/after, Aqua context, exact Xcode toolchain, owned-group stop/cleanup, logs and exact passed-case parsing. Require precisely the two named passes with zero failures/skips. The operation deadline has polling/termination and physical-return work around it; it is not a strict external whole deadline. Bind the existing finite supervision and external PID/PG/lock return before dispatch.

TEST-ROUTE.prepared.json contains the exact commands and expected names:

- `testCompletedIncomingKeepsClaimUnknownOnBusyThenShowsRecoveryAfterExplicitRetry`: real test-owned sync.lock contention must produce unknown state, explicit retry must reveal the claim, later failure must retain it, and state/session/note bytes must remain exact.
- `testOutboxRefreshRejectsStaleDestinationRevisionAndCancelledCompletions`: stale revision, identical-selection overlap, cancellation and destination-change completions must not replace the current snapshot.

The actual04b missing control is still causally unproven. These tests use temporary isolated state through the existing APIs and invoke no live Notes workflow.

## Source and dependency binding

SOURCE-c8468208.json retains exactly 710 original paths: four changed inputs (Settings, its existing test-class file, English and Hebrew strings) and 706 unchanged. All 710 canonical Git blob IDs and modes were verified. The 706 unchanged byte records were inherited by exact prior blob identity; the four changed blobs were read and hashed locally. Total source is **21,042,404 bytes**; the four-file overlay is **737,134 bytes**. The sparse GCP worktree need not materialize all inputs. Mac staging must independently check every byte digest and apply and verify canonical Git modes.

The NotebookKit test target has the original four remote pins plus local NotesSyncKit, with unchanged package files. ORIGINAL-PROVENANCE.json records every revision and lockfile digest. This is separate from the full-app five-pin/iOS callback route.

## Remaining actual prerequisites

1. Under fresh root admission, qualify only historical Mac1 scratch `/Users/m1/caches/managed/derived/8db0194e6b35b088f68a9e54`, package cache `/Users/m1/caches/managed/packages/e4c21eb7ee12213e52f381db`, current toolchain, owner/lease/locks/writers and four clean pinned checkouts. The executable's scratch differs from the historical plan's derived path; do not substitute them. The Dec10 closure does not establish current ownership or existence.
2. Stage an independent snapshot at `/Users/m1/builds/notebook-outbox-recovery-refresh-c8468208-3ffe18bd/source` from a qualified retained57 read-only donor plus the four canonical c846 files. Verify all 710 records and modes, preserve frozen sources, then physically return the stage. No full Git clone is required by this original test producer. Actual donor, stage receipts and managed plan are still null.
3. Rebind only the original producer's source/evidence/manifest, source SHA, expected tests/filter/count and original-failure reference. Bind current cache ownership and finite supervision before dispatch.
4. Admit one native run after actual fit and peer joining; collect the original result/log and full closure. The historical 805,306,368-byte warm estimate and 731,381,760-byte observed RSS are evidence, not enforced caps or proof that the cache remains warm. If absent or incompatible, report it before proposing a replacement budget.

The read-only qualification proposal is 60 seconds whole, 20 seconds for closure, 0.25 GiB RAM and 16 MiB evidence allowance. It is not a Mac allocation. No stage, resolver, compiler, test or app has entered.

## Ownership and limits

/root/native_quality owns this preparation; /root coordinates actual Mac admission. Storage's Archive/cache work and Apple's S07 recovery remain separate. Frozen57/1102, its signed app and live Notes files/claims are unchanged. Every actual stage/test/closure field remains null.

A two-test PASS would cover these deterministic state regressions only. Changed-app Settings visibility and the existing in-app confirmation require separate coordinated native acceptance. This preparation does not merge or release PR #11.
