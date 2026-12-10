# Recovery02 and the native automation boundary

Recovery02 verified zero cycles. It dispatched one document open and no edit,
save, background/foreground operation or restart. The product remains frozen at
`f0b1de974750e5430bdfc747a3568e60aaba4f57`.

## Preserved native outcome

The actual interval was 2026-12-10 20:32:28.667661–20:32:52.510316 UTC
(23.84302025 seconds). Runner `f2663e2abb31df122a83963c9eecd3dd6edbf735a7a2e7b387390b83f5968890`
retained the original twenty-second document readiness budget. Four read-only
System Events text queries expired at 6/6/6/1.965 seconds; each child was confirmed
closed after SIGTERM. The final status was `FAILED_PRESERVED_NO_AUTOMATIC_REPLAY`
with `AX_TEXT_MISMATCH_open-readback`. Neither exact body readiness nor a product
failure was established.

The original screenshot helper was not invoked because the first external
failure readback arrived after normal app closure. No screenshot or relaunch is
claimed. Both synthetic documents and all 134 app members remained exact. Eleven
resource samples had no gaps; the observed combined RSS maximum was 282,329,088
bytes. Pressure remained 1 with zero swap in the retained samples.

| Receipt | SHA256 |
| --- | --- |
| Recovery02 RESULT | `c8678f9207b37342626ddf1a31a106f180e72cdd562b1f216b4342e122ac37eb` |
| Recovery02 physical closure | `298dbf835f0cf0a873b749f9a1c127af45926cf8246310299cdee7379d6f0431` |
| Narrow unified-log read (empty result) | `fbe94a8486ebeb520324abb4a06d8b884e1ceaccce56438b43df3785ece17ee0` |

Controller 13326, app 13344 and timeout children 13352/13374/13389/13410 were
absent twice at 20:33:32 UTC. The exact app candidate set was empty and the
runtime lock was free twice. The owned one-shot launchd entry was removed.

## Read-only context comparison

The same bounded operations were then compared in two contexts, without launching
an application or enumerating application processes/windows:

- A: original Sentinel controller, then `launchctl asuser 501`, `sudo -u m1`,
  and `osascript`.
- B: the same original Xcode Python interpreter in a one-shot Aqua LaunchAgent,
  launching `osascript` directly, as in Recovery02.

Each child retained a six-second cap and owned-child TERM/2s/KILL/2s cleanup.

| Observation | Original Sentinel Aqua A | One-shot launchd Aqua B |
| --- | --- | --- |
| Literal AppleScript result | Returned, 0.094s | Returned, 0.049s |
| System Events name | Returned, 0.067s | Returned, 0.050s |
| System Events UI-elements-enabled | Timeout at 6s | Timeout at 6s |
| Public AXIsProcessTrusted(), separate qualified call | **true**, 0.073s | **false**, 0.087s |
| CGPreflightScreenCaptureAccess through JXA | Binding undefined | Binding undefined |

The first combined trust call failed because JXA did not expose the CoreGraphics
preflight function. That failed stage is retained. A subsequent standalone
`AXIsProcessTrusted()` call reused the exact public call qualified by the Notes
lane and produced the true/false observations above. No screen capture permission
verdict is inferred from the missing binding. The SDK public header contains the
C preflight declaration; JXA binding availability and OS API availability are
different questions.

The trust split is a concrete difference between execution contexts. It does not
prove the sole cause of System Events' UI access timeout, which also occurred in
the trusted context. No permission-request API, TCC write/reset, account change,
security weakening or foreign-process signal was used.

| Diagnostic receipt | SHA256 |
| --- | --- |
| A four-stage result | `2ed4feb33649fbf8dac6f0a30756e3ed2ea6f5a4b4f3e2a0b7082aa72aa740e6` |
| B four-stage result | `2024b2f56e2aa52e4e108e6925f052f8f63dc34f7cf35b63c886ed4dc5188341` |
| Four-stage physical closure | `4b33f7fee9401a4eb5e4c3f4dfdcc570a998a3940492ca34ce03a16ec07b25c9` |
| A standalone AX trust result | `a70826db2bc99a6bc5f5959b8f4cf4bb79fc4ea995b90037172fec2970dd6521` |
| B standalone AX trust result | `62684168342431aeb385e48bb0c369cd723d3b5dde50a62be6f8402411f35053` |
| Standalone trust physical closure | `c6639aab2122058568fe51356567ef8aca821efc6e708f791d23f5b560b45546` |

All diagnostic controller/child PIDs were absent twice, each one-shot launchd
entry was removed, and all temporary native allocations were released.

## Custody and next diagnostic

The 34 original files, 179,251 bytes, are content-verified at
`/mnt/development/projects/notebook-native-evidence-d2f85ca0/recovery200-attempt02-and-context`.
Custody receipt SHA256:
`08b44eaf2f78d41a67e7fc4304b3c72c17833756bec1f6fb85fae81aabe60b28`.
This is GCP content/recorded metadata custody, not a new encrypted remote archive
success. Original Mac evidence is retained.

The next prepared diagnostic has a 120-second total allocation, 80 seconds of
active work and 40 seconds reserved for closure, using the same app, source and
two-note library. It requires the original Sentinel route to report existing AX
trust before app launch, opens the Hebrew document once, captures exactly one
owned CGWindow before the original six-second text query, and closes normally.
An optional small target-only AX read uses the public application-PID API, a
0.25-second per-object messaging limit, 128-node/18-depth/3.5-second traversal
limits, and the same six-second child cap. It performs no AX actions. Its bridge
is source-prepared only; native compatibility and body readiness remain unproven.

Neither this preparation nor the context probes grant Recovery200, two-hour,
eight-hour or twenty-four-hour acceptance. A new app diagnostic requires its own
fresh root admission. Frozen f266 is unchanged.
