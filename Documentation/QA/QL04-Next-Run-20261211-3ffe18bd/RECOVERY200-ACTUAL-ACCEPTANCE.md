# Original Mac Recovery200 — actual acceptance, 11 December 2026

## Outcome

The unchanged cd2fea9b controller completed the original 200-cycle Mac application recovery cohort on Mac2. It started at 09:54:00.301336 UTC and finished at 10:07:31.294357 UTC (810.994898125 seconds). The provider independently returned exit 0 at 10:07:31.433824 UTC.

The actual result is `VERIFIED_200_MAC_RECOVERY_CYCLES`: 180 normal closes and 20 forced closes **after exact saved readback**, 200 verified background/foreground pairs, and 1,200 dispatched and verified meaningful actions. Failed dispatches, verification failures and failed actions are all zero. The unchanged controller explicitly skipped all 200 iOS-orientation selections on this Mac.

- [Original terminal result](recovery200-attempt04/runtime/attempt-04/RESULT.json), SHA-256 `757596b8b316e494404c24f2c90defe0af73164cad5a4f9b54ba0652505bdd58`.
- [Independent physical closure](recovery200-attempt04/admission/PHYSICAL-CLOSURE.json), SHA-256 `8adb3094d9d8c85f9a7a40cc917c893869b47974d09fbd93aaa9b46025e47aa1`.
- [Provider completion](recovery200-attempt04/PROVIDER-RESULT.json), job `job_b07cae3da0c5`.

## What was exercised

Each original cycle opened one of the two existing synthetic English/Hebrew notes, made the unique planned edit, saved through the application, compared the actual AX body and saved bytes, hid and restored the application, closed it, then verified the exact saved content after a cold reopen. Twenty of the planned closes used the original forced-stop boundary only after saved readback. The run retained its original seed `202612100402`, 3,540-second active bound, 60-second closure reserve, 3,600-second whole bound, 1 GiB combined own-RSS limit and 128 MiB new working-file allowance.

The original 145-byte fixture was reused without reset. No accepted prior cycles were repeated: the earlier trusted admission from 10 December had an actual disk-preflight failure before any application launch or action. That failure/result/physical history remains preserved and is referenced in [the recovered ready packet](RECOVERY200-ORIGINAL-MAC2-READY.json).

This cohort qualifies saved-readback Mac recovery. It does not supply the still-open 2/8/24-hour soak, kill-during-save or ACK interruption, iOS orientation, sanitizer, physical-device/S11, or full 54-scenario acceptance.

## Source, artifact and isolation

The source is the original frozen `f0b1de974750e5430bdfc747a3568e60aaba4f57`, with all 710 build inputs verified before entry and again after physical closure (zero byte/mode mismatches). The QA app is version 1.5.2 / 2026121001; all 134 application members remained exact. Its main executable SHA-256 is `9c784ffe3b37a40683cd7f5fd0a231e456d5f0a372cbc6bac6cd85c0b4fc1566`.

The original controller SHA-256 is `cd2fea9bd48dcf89e8dee4bae0494d4d0084b6120028fbb84dac8380415b0381`. The original v7 plan remains byte-identical at `c51650953a9169419fae0b326feb596f033c41ace006a40aa16ef0096dc10ac7`; only its five documented admission/peer-growth fields were bound in [the admitted plan](recovery200-attempt04/admission/PLAN.admitted.json). Root grant `msg-f35b5e96acaf43858db5b7a4f7ade1f4` explicitly assigns execution to `/root/asana_quality_storage`; the unchanged helper's historical `native_quality` owner label is not a current allocation.

Mac2's separate configuration stayed byte-identical at `2780ea037807e0f95404e062d56fa09e8b539d166b8baa0cf565f300d24e2a1f`: identifier `5f215a58-35aa-476b-b3f3-5e45277adf96`, effective sync disabled, no destination, no Notes state directory. Mac1's Apple Notes session and ledger were not accessed or adopted. The foreign QA0606 Notebook PID 519 was left untouched.

## Resource and physical evidence

The original fresh admission observed 27,946,024,960 bytes free disk, 54% available RAM and pressure level 1 while retaining the declared Cherri and ordinary peer forecasts. See [the unchanged pre-entry receipt](recovery200-attempt04/runtime/attempt-04/PRE-ENTRY-RESOURCE.json).

The actual peak observed combined own RSS was 271,155,200 bytes. Raw [resource samples](recovery200-attempt04/runtime/attempt-04/RESOURCE-SAMPLES.jsonl), [events](recovery200-attempt04/runtime/attempt-04/EVENTS.jsonl), all eight 25-cycle checkpoints, final hashes and original run selection are retained.

Independent observations at 10:08:16 and 10:08:21 UTC found all 413 recorded PIDs and 211 recorded process groups absent, no exact owned app/library process, and the original runtime lock free. The receipt distinguishes recorded process coverage from transient synchronous helper calls; it does not invent a complete historical PID inventory. Root broadcast the actual resource handback in `msg-dbb1f0c431ff436e93524780d50b1a52`. No automatic next phase was started.

## Evidence custody and next phase

All 22 raw files (1,773,650 bytes) were mirrored to GCP and this QA tree with exact SHA-256 and file modes. [The custody receipt](recovery200-attempt04/CUSTODY.json) and [transport manifest](recovery200-attempt04/TRANSPORT-MANIFEST.json) preserve the actual files. Original Mac files remain in place. The inline response truncation and temporary-link HTTP 403 are retained in [transport attempts](recovery200-attempt04/TRANSPORT-ATTEMPTS.json); bounded normal-user source reads completed the verified copy. No native test was retried.

The accepted 1,043-file golden was independently matched to its original cold-quit manifest: [comparison](SOAK-GOLDEN-ORIGINAL-COMPARISON.json), exact map `6a8b5a3c3ee51f62011b0a6fd556e3b111aa445b6330be2e0b9ce41f7194fe35`. [The fresh-copy proposal](SOAK-FIXTURE-COPY-PROPOSAL.json) remains unexecuted. Its proposed separate file-only stage is bounded to 60 seconds, 128 MiB new disk and 0.25 GiB RAM; every destination inode/content must be verified independently.

The next full-app soak must use the reviewed cumulative producer being prepared by `/root/native_quality`, preserve 2→8→24-hour continuation and exact observed-time/action/ownership/resource gates, then receive a fresh root admission. Actual Mac execution remains with this lane/root. No 1043-file copy, native soak, shortened duration, or repeat of accepted 10,000-note/100-ACK/90,048-component/four-window evidence is claimed here.

Authoritative task scope: [QL-04](https://app.asana.com/0/1220940805360104/1221095794107967/f) and [stress/recovery/soak subtask](https://app.asana.com/0/1220940805360104/1221095720528459/f).

### Subsequent file-stage observations

The first proposed copy invocation refused its expired root start-by before any resource probe, source enumeration or write. A fresh separately admitted invocation at10:19:00UTC then refused the unchanged RAM gate:7,559,142,440B available versus9,932,111,872B required by the explicit conservative peer join. Pressure1 and disk28,329,754,624B were adequate. No fixture file was copied. The original60-second/.25GiB/128MiB caps were retained. [Result](fixture-copy-resource-refusal01/RESULT.json)86386b29 and [physical closure](fixture-copy-resource-refusal01/PHYSICAL-CLOSURE.json)60a5e7e3 preserve this scoped refusal; controller/group19046 and children were absent twice. The destination remains absent, and no copy or soak resource hold remains.
