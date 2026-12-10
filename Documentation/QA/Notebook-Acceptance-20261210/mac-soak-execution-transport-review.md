# Full-app soak: finite observer transport and continuous application lifetime

Status: source review only. No controller, long-running process, app launch, permission request or native soak was created by this review. Recovery200 remains a separate entry gate.

## Source findings

| Source | Evidence | Consequence |
| --- | --- | --- |
| Authoritative QL-STRESS snapshot | `ql04-authoritative-specification-snapshot.json`, SHA256 `449725c4b4dacedc080ef0fd9a22bdb69da4c546944faa1d7066a51c2aa8b89f`, task1221095720528459 | Requires distinct2h/8h/24h terminal receipts and resuming valid progress, alongside real action counts and raw evidence. It does not require one controller process. |
| Canonical full-app guide | `Notebook-Full-App-Physical-Acceptance-20261210.md`, SHA256 `ea035871ef7be5055352a0bf95ed4305052d664fc130fac8b15fe7709137163c`, section6 | Keeps a long-lived APPLICATION process for the memory cohort; a new app PID, crash or interrupted trace marks a boundary/gap. Sealed phase receipts include parent receipt hash, identity, wall/monotonic time, actual work and observation gaps. |
| Actual Sentinel capabilities and tool documentation | Mac2 agent0.23.60: foreground maximum600s; documented background job ceiling3600s | A7200/28800/86400s soak must not be passed as one oversized Sentinel command or silently detached from its bound. |
| Installed mac-storage source | `/Users/m1/.local/share/mac-storage/mac_storage.py`,33379B, SHA256 `612cb6b337fb1d7dca01f2d9bf361cc7d6462c6297431c2717528918a20bc2b9` | Its public modes are storage/status/maintenance/plan/build. run_build hard-codes xcodebuild, registers PID and child_pid, then waits for that build. It has no generic long GUI-observer, duration, renewal or attach API. The600s LaunchDaemon cadence is maintenance, not QA execution authority. |
| Qualified trusted readiness | RESULT `1052ff98bc9b07da87c455d05a82d88d803ac6284c996e66a792da5df05ce6bf`; independent closure `ad49626a345e19e6a8f27646b6d4dadc0051518833c7f64a64c4c3baae2645fe` | Original Sentinel sudo controller to launchctl asuser501 to sudo m1 actually observed existingAXtrust=true and the expected complete document body. This is the reusable transport boundary, not soak acceptance. |

The source interpretation is that an unchanged application lifetime can span several finite observer jobs. The controller's lifetime and the application's lifetime are different quantities. A normally launched GUI app can remain ordinary authorized application state during an explicit observer handoff; no detached worker, additional daemon or tool-timeout modification is needed for this model.

This is a feasible design interpretation, not an implemented or accepted soak controller. An attach-only observer and its handoff must still be reviewed and qualified.

## Required finite handoff contract

1. Each observer has a new finite Sentinel job ID, exact controller source and original trusted Aqua route. It reads public existing AX trust before any GUI operation. A false/unavailable trust result is a failure; it never requests or changes permission.
2. The same source710, full app134, exact executable/bundle, synthetic library, immutable fixtures and checkpoint parent chain remain bound. App PID alone is insufficient over a long campaign: a process-start identity must also be qualified and retained before claiming uninterrupted lifetime. That additional observation has not been executed by this review.
3. There is one execution owner and one mutation stream. The incoming observer attaches to the already-qualified exact app scope; it does not launch another copy, reopen a replacement process or reset a fixture. Every uncertain write remains unreplayed.
4. Ending an observer does not release the application's resource reservation. The durable lease/handoff explicitly retains the live app, its exact identity, accepted checkpoint, remaining phase deadline and unresolved liabilities until the successor actually accepts or the app is physically closed.
5. If the next finite observer is not actually attached within the current reviewed safety/ownership boundary, the current owner closes its app normally and seals a partial result. It does not leave an indefinite app hold awaiting chat activity, silently extend its job, or create an autonomous detached successor.
6. Handoff timestamps and all dropped or missing samples are recorded. Unobserved intervals are excluded from required observed duration. A trace gap remains visible in the memory/performance claim even if the same app start identity proves no restart. A replacement PID cannot be presented as continuation of the same continuous memory cohort.
7. A cumulative2h receipt requires7200 observed seconds plus actual workload/invariant reconciliation. The8h and24h receipts require their own finite admission and valid parent chain. They are not inferred from2h, and no automatic extension is enabled.
8. Meaningful action counts remain distinct from technical probes, polling, sleeps and historical component work. The guide's approximately480/1920/5760 actions are planning estimates, not results. The campaign>=5000 gate remains open until real applicable actions reach it.

The current prepared2h proposal's7440s is a campaign envelope with startup/closure allowance. It is not an authorized single Sentinel job. Its next plan revision must describe finite observers and retained application ownership before any dispatch.

## Existing controllers must not be relabeled

The frozen f266/c661 Recovery200 controller and6033 readiness controller deliberately call final_scope_closure at their terminal boundary. Reusing either unchanged would close the application, defeating a continuous app-lifetime soak. Their accepted200/readiness semantics and existing failures remain intact. A future small attach/handoff controller needs separate source review; this review makes no code changes to them.

## Historical component evidence

The original QL-04 comment1221150237950467 was re-read. It accepts1441 component cycles at source308c9a11c1bc6bcebc2b0538d8f0af393bb10091 with2/8/24 checkpoint reconciliation. It points to accepted-notebook.json SHA256f7f0c8ae0e53a1957eea6ba3f7587f63e8aa728a71d1f9a731c230848e2a542a. It does not provide a GUI launcher or supervisor.

The exact historical raw receipt/launcher has not been restored in the current source inspection. The canonical evidence index retains that limit. This does not invalidate or rerun the accepted component campaign, and it does not establish continuous current Notebook UI acceptance.

## Review boundary

Only cloud skills, GCP source/receipts, the original Asana comment, and native read-only file APIs were used. No Mac subprocess, GUI action, lease, service change, TCC action or background job was launched. The inspected mac-storage source is retained unchanged.
