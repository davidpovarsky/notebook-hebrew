# Received-source cache completion01

## Actual failed03 and preserved progress

The source stream completed:447,201,280 bytes, wireSHA c3348abbd6290e92e80292acfacadc0edd8252656f6833870c8cfeb744ab7a00. The Mac1 exporter passed at20:04:19.119 UTC. The Mac2 receiver had verified source710, actual57f8 HEAD, tracked-clean state and the original connectivity-only Git fsck, then created the actual managed plan8ef75a0a. It failed at the unchanged100-second active deadline20:04:21.233; that result remains FAILED.

The donor manifest was produced around20:02:46.961, about1.82s after donor start. About92.16s elapsed from that retained timestamp to exporter terminal. The target packet's retained modification time is20:02:50.813. The managed-plan file was written20:04:19.985 and cache manifest20:04:20.625. These are retained filesystem timestamps, not newly invented per-file or stream timers.

Both Mac scopes and the GCP producer are physically returned. The current exact cache read found1,738 of1,743 entries, including1,421 complete hash-exact files and no partial or different file content. The remaining two files total3,172 bytes, plus three empty directories. Seven original mode finalizations and five original internal-alternate rebindings remain. No source or packet retransmission is needed.

## Narrow continuation

The controller is derived from the reviewed source-transit03 controller. The original cache extraction/checking body is retained, with an exact partial identity prerequisite and missing-only extraction. Existing source/control/workspace/package ownership, no-symlink, no-unexpected-file, lock, lease, hash, budget, pin and termination checks remain.

Before any cache mutation, all present cache entry identities/content/modes must reproduce the recorded fingerprint. Any difference stops the phase. Only the two absent files and three absent directories may be created. The seven observed mode differences are finalized to the original manifest, and the same five owned alternate files are rebound as originally required. All previously present content and inodes remain intact except those five explicitly required alternate contents. Original clean-pin, internal-object and final source/custody checks qualify completion.

The original source03 FAILED and FULL receipts are rechecked and never overwritten. New results are under candidate-source-03/evidence/cache-completion-01. MANAGED-PLAN remains the existing source-stage-01/MANAGED-PLAN.json with exact8ef75a0a hash. No source ref, index, config, promisor, product, test, app, resolver, signing or publication change is made.

## Original finite operation

Mac2 only: proposed additional16MiB NEW/.5GiB RAM. GCP operator remains16MiB/.25GiB. Original120s whole,100s active,20s closure and54s cache sub-bound remain. The current retained source/cache allocation must still be at most512MiB; it is not treated as new free capacity. Original4GiB disk/2.5GiB RAM operating margins and every actual peer remain required. A higher current peer OS requirement is added transparently. No Mac1 export is entered.

The one-host operator is the existing finite relay with only its payload/export branch replaced by waiting for the same original receiver/terminal. Existing strict SSH, bounded pipes, failure handling, independent physical read and provider-terminal requirements remain. It cannot launch a donor or send source bytes.

Prepared invocation:
python3 RUN-COMPLETION.prepared.py <fresh-admission.json> <new-GCP-evidence/gcp-run>

All admission fields remain false or null. Root must review this exact packet and make a separate fresh finite admission. The Mac build is a later independently admitted phase after genuine completion PASS/FULL. No automatic retry or successor is included.
