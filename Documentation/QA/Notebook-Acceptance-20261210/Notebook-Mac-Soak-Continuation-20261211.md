# Original full-app soak: 2h → 8h → 24h

The original producer now preserves one live app PID/start identity across separately admitted phases. No native soak has run. The 47 source/ownership/shared-clock controls passed in 0.390 s, with zero native actions/time; see runners/soak-continuation-source-controls-attempt01.json, SHA8a70f2c2e8dfbc067f2323d91714e91324f0f2f66727599aaf9e1fb374688a88. Storage independently reviewed source f84dc426 / protocol c7325f78 with no blocking defect.

## Contract

Original stress task 1221095720528459 and guide section 6/SOAK-02/08/24 require 2h, then 6h more, then 16h more, with separate receipts. Authoritative snapshot SHA449725c4b4dacedc080ef0fd9a22bdb69da4c546944faa1d7066a51c2aa8b89f remains in the root worktree.

| Phase | Additional observed seconds | Cumulative target bursts/actions | Cumulative wall bound |
| --- | ---: | ---: | ---: |
|2h|7200|24/480|7440|
|8h|21600|96/1920|29040|
|24h|57600|288/5760|86640|

Targets are not results. Only original verified native actions count;≥5000 is cumulative. Prior phase overshoot never shortens the next 6/16h. Shared-clock gaps/startup are excluded. Same PID/start/source/binary/fixture contract is mandatory.

Original native burst, resource loop and preflight remain byte-identical. Each observer stays 3600 s, offer after 3300 s, closure 60 s; phase deadlines can only shorten it. Budgets remain 1 GiB owned RSS / 128 MiB working files, OS 2 GiB RAM / 4 GiB admission disk, with unchanged runtime guards. Evidence growth consumes the same 128 MiB limit and must stop honestly if exhausted. No unbounded hold or budget increase is implemented.

Each exclusive PHASE receipt binds parent, source/binary/contract, actual wall starts/end, shared monotonic starts/seal, observed time, action latencies/counts and excluded gaps. It is provisional until RESULT proves normal closure or exact acknowledged live transfer. A new phase waits for that predecessor terminal PASS before its first action; later observers recheck its hash. Missing successor normally closes. Unknown ownership never closes another owner's app. Pending/uncertain writes never replay; a cold restart is a different memory cohort.

## Actual prerequisites

Recovery200 result 757596b8 and external physical 8adb3094 are accepted: 200 cycles / 180 normal / 20 forced-after-save / 1,200 verified / 0 failed. This provides no soak-time credit.

The isolated 1,043-file fixture 02 is actually ready: 60,794,019 logical / 64,757,760 allocated bytes, exact hashes/modes and distinct destination inodes. Its manifest 1a5f839c and isolation ab7c7e9f are bound in all three plans. Result 56ebb6c1 and physical 412b6f8c close the copy. Refused stage 01 remains separate. Do not recopy or reset the library.

All prepared plans still have rootGUIAdmitted=false. Native execution remains root-coordinated.

## Coordinator procedure

1. Stage the exact two Python files and three phase templates in one owned Mac2 namespace. Preserve source hashes. Bind the actual campaign operator consistently before first entry, then keep all immutable campaign fields fixed.
2. For each observer fill fresh root admission/reference and actual peer-growth fields. Admission older than 300 s refuses. Use the original trusted Sentinel sudo/Aqua route; every observer has a unique ID/evidence directory.
3. Start 2h using the existing command below. Specify an explicit successor ID only when coordinating one. There is no automatic launcher.
4. After an actual HANDOFF-OFFER, independently admit/start that named successor with its exact offer path/raw SHA before the finite deadline. Same-phase observers retain the same phase plan.
5. At actual 2h, bind phaseParentReceiptPath/SHA256 in a fresh 8h plan to that exact receipt, then independently admit/start 8h. All 8h observers retain that parent. Repeat at 8h for 24h. At 24h normally close.
6. Read actual RESULT and ownership/physical closure. Missing successor, uncertain mutation/transfer or exhausted bounds preserves actual scope and stops. Never reset/restart/replay automatically.

Command form:

    /usr/bin/python3 <owned>/mac_soak_observer.py --plan <fresh-admitted-plan.json> --observer <unique-id> --successor <explicit-next-id>

Successor additionally requires:

    --attach-offer <predecessor>/HANDOFF-OFFER.json --offer-sha256 <actual-raw-sha256>

Omit --successor for bounded normal closure. 8h/24h refuse a fresh app launch. Source controls, Recovery200, historic 90,048 operations / 10k notes / 100 ACK and four windows are never credited as actual soak duration. S11 physical devices, sanitizers and ACK fault injection remain separate.
