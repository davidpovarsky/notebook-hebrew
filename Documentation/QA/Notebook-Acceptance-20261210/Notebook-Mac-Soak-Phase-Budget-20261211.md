# Finite phase disk budgets for a new full-app soak

This is a source-only correction of the original observer's disk forecast. It does not grant Mac execution or native acceptance. The immutable baseline is 730f2a416a3187a73f19a9fc77501488190be53a (observer b04aa30d; protocol c7325f78). The protocol, actual workload, elapsed-time accounting, event counts, app/source identities, RSS limit, OS reserves, uncertainty handling and finite ownership handoffs stay unchanged.

## What was wrong

The old three plans all reserved and capped the entire evidence root plus working library at 134,217,728 bytes. The first real partial run grew from 65,941,504 allocated bytes at 310.568 observed seconds to 89,243,648 bytes at 2,842.332 seconds. Its later 8h/24h plans had no additional capacity despite retaining the same campaign evidence. Increasing a peer forecast would not change its own runtime stop threshold.

The complete new schedule is sealed in the campaign contract at the first admission:

| Phase | Cumulative working-file cap |
|---|---:|
| 2h | 134,217,728 bytes (128 MiB) |
| 8h | 536,870,912 bytes (512 MiB) |
| 24h | 1,610,612,736 bytes (1,536 MiB) |

Every plan carries the same complete schedule and the exact active phase cap. Validation rejects a missing/changed schedule, non-integer cap, or cap borrowed from another phase. Fresh admission reserves that active cap plus actual peer disk growth and the original 4 GiB OS reserve; the live monitor applies the same cap to cumulative evidence-root-plus-library allocation. The original 1 GiB RSS limit, 2 GiB OS RAM reserve and runtime low-disk stop remain unchanged. A finite cap is a planning allocation, not proof that a future run will fit.

The measured interval suggests approximately 328–352 MB at 8h and 858–934 MB at 24h by simple extrapolation. These are estimates, not upper bounds or native results. The 2h cap remains tight and is still enforced.

## Start only a new campaign

Use the three v3 prepared plans in runners/. They remain rootGUIAdmitted=false. Their new campaign ID, evidence root and working-library paths are distinct from the closed original chain. The new isolation receipt hash is deliberately null: no new fixture or Mac namespace has been staged by this change.

Before actual execution, the sole runtime owner must obtain a fresh finite root allocation, prepare a new independent 1,043-file synthetic library from the unchanged accepted golden fixture, and bind its actual manifest/isolation receipts. Preserve the previous working library and all original evidence; do not reset or edit them. The new evidence root must be lexically absent before the initial observer creates it. Stage plans and external launch/admission receipts outside that root. The controller refuses an existing evidence root before creating a new attempt.

Use the existing launch/observer workflow and exact new source hashes. No new executable or native helper is introduced. Every successor is still externally started under a fresh admission before the existing finite handoff cutoff. The 2h→8h and 8h→24h transitions still require exact sealed parent receipts, the same live PID/start identity, and the predecessor's terminal ownership result. Do not reserve later work as already running.

No legacy plan or campaign migration is supported. The old contract 9436ab31fd9c3d3b2ca91578cc37883e5d305848128eb2bfce3df0f377de569e cannot be attached to the new contract. Original observer02 ended CLOSED_PARTIAL_NO_SUCCESSOR / NOT_COMPLETE: 3,428.013663 observed seconds, 11 bursts/220 verified actions, and five gaps/78.526131 seconds excluded. Its app PID40268 was physically closed. Retain that evidence; none of its time or actions count toward the new continuous campaign.

## Verification scope

Run the existing protocol and shared-clock controls once together with test_soak_phase_budget.py. The new controls exercise exact phase caps, rejected schedule/cap/legacy-contract changes, shared contract derivation, actual monitor threshold behavior, unchanged RSS/OS stops, and refusal to reuse an evidence root. Their synthetic inputs grant zero Mac elapsed-time or native-workload credit.

The accompanying source-control receipt records the exact command, actual outcome, hashes, and byte-identical protocol/native-method checks. Root must review the source before any future fixture staging or native allocation.
