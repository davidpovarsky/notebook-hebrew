# Original native consumer source for the current Hanlin graph

This checkpoint prepares the existing **e16** Anytype consumer source at a new private path for a future original Hanlin application-profile installation. It is **source preparation only**. No SDK installer, package resolver, Apple compiler, simulator, Native test, release or migration ran in this phase.

- Exact consumer revision: `e16c4ddffa7b6e594e50a2296b36556398c902c3`.
- Private working source: `/mnt/development/projects/notebook-native-current9de-daniel-3ebed39c/source-e16`.
- Existing source retained unchanged: `/mnt/development/projects/notebook-native-ud73ff-daniel-3ebed39c-recovery02/source`.
- Existing read-only Git object dependency: `/mnt/development/projects/pinkha-shira-v3-49d39a71.git/objects`. The private checkout inherits the original `objects/info/alternates`; it is **not an independent Git object archive**.
- Notebook source at preparation: `db05e7979e1affd2059f0678a0b3289620086926`. The frozen 98d fixture and the old 73ff installation/marker were not changed.

## Actual outcomes

The first original Git clone and sparse checkout both returned zero. The surrounding source-preparation controller then failed on a **new assumption made by Daniel**: it required the host consumer checkout to have no Git alternates. That was not an original producer condition. The original `RESULT.json` remains `FAILED`, with its traceback and command receipts. Its independent physical closure returned only that phase's .5 GiB RAM / 128 MiB NEW forecast; retained data was not deleted.

A read of the original e16 `Tools/Hanlin/application_source.py` and the unchanged Notebook `prepare-host.py` established the actual boundary. The host needs the correct original source identity and physical bytes. The installed **Hanlin SDK** has separate canonical-checkout and original-installer requirements. No original guard was edited or waived. The source-only successor therefore reports the existing read-only Git dependency explicitly.

The first metadata qualification also failed because Daniel applied a 256 MiB **virtual address-space** limit to Git. Git could not create its threaded lstat workers. The original failure output is retained. A bounded diagnosis reproduced that exact refusal, then the original Git status returned zero with 20,443,136 bytes maximum child resident memory. Virtual address space is not a resident-RAM measurement. This did not reveal a consumer source failure.

`SOURCE-QUALIFICATION03.json` is a new, separate, read-only result. It verified:

- the exact e16 HEAD and clean tracked/untracked source status in both working sources;
- all **4,403 regular files, 55,268,420 bytes, and six original symlinks**;
- equal kind, mode, regular-file SHA256 or symlink target for every materialized tracked entry;
- unchanged original source inventory and an equal private candidate inventory;
- the unchanged original dependency-ignore rule, application helper and host generator;
- two absent observations for every recorded child group.

The canonical before/original-after/candidate inventory hash is `7590ac1115e7e6658d6b8a137012d7b89966e0a9cf48c29ffe5f44518b3ded93`. The full original inventory is preserved in `SOURCE-BEFORE.json`. Qualification03 took 2.932 seconds; measured maximum self/child RSS was 70,758,400 / 45,629,440 bytes. Its independent closure also observed the recorded worker absent twice and returned its own future allocation to zero.

## Scope of the shared Git dependency

The candidate has its own working files and Git metadata. Its alternates file points to the same retained original object store as the earlier source. No original alternate, Git object store, source file, SDK marker or peer worktree was changed. This is a disclosed local source dependency, not a portable independent Git archive.

The qualification proves the listed materialized source entries, not all 37,000-plus tracked repository paths or future availability of every Git object. `GIT_NO_LAZY_FETCH=1` and `GIT_OPTIONAL_LOCKS=0` were used for the reads. Missing objects must be handled by the supported source-acquisition path, not silently fetched by a review.

## Next original gates

The full20 application contract prepared in `CurrentHanlinGraph9de` remains **REQUESTED** with `ready=false` and `runtimeAcceptance=false`. The original producer/publisher is owned by Gilad. This checkpoint does not activate that contract or qualify the producer's native artifact.

After the original producer and published catalog are accepted, select the exact published SDK successor and its original source contract explicitly. Install into this new source root through the unchanged original application-profile producer, then run its original check. Do not copy the old 73ff marker or relabel its 16-product receipt as full20. The original Python helper requires Python 3.11+; the existing Apple runtime selected earlier was Python 3.12.16.

Native fixture generation, dependency resolution, build-for-testing and actual XCTest remain separate gates. The consumer stays `sharedWrites=false` / schema2. No item or batch ACK, migration authority, source-v1 recovery protocol or whole-application acceptance is introduced here.
