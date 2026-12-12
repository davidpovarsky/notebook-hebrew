# Private signing inputs transfer 01 — pre-payload refusal

Actual run: 2026-12-12 00:56 UTC. Frozen product remains `57f8ff693807700e6dc9f177a845c5f1ebc38a91`, version 1.5.2/build 2026121102.

The one granted transfer stopped at the original Mac2 disk guard before receiver READY, any profile payload, or the Mac1 exporter. No signing, unlock, build, Archive copy, or automatic successor ran. The exact original failure is an unlabeled AssertionError. Source inspection localizes it to the first disk guard before the manager subprocess: admission fields are valid, no probe subprocess was spawned, the active deadline remained open, and peak RSS was 16,203,776 bytes. The independently recorded closure free space was 3,847,979,008 bytes, below the unchanged 6,979,321,856-byte running floor and 6,996,099,072-byte full entry requirement. This source-based diagnosis does not relabel a later disk observation as an entry measurement. No guard or adapter correction is proposed.

## Actual execution and closure

- GCP provider `job_c670c6660109`: entry 00:56:04.221591 UTC, PID 1510685/PG 1510684; original deadline 00:57:04.221591 UTC. Natural exit 1 at 00:56:10.317737 UTC.
- Mac2 launcher 85559/PG 85550; child 85562/PG 85562; worker 85563 entered 00:56:06.026626 and ended 00:56:06.027023 UTC. No worker probe groups or lock paths were acquired.
- Mac2 physical receipt at 00:56:09.699772 UTC proves the three recorded PIDs and two PGs absent twice. The GCP relay recorded its known children absent twice, then the provider terminated naturally.
- Mac1 exporter never entered. Wire/read/sent bytes are zero. No signing-input file creation was reached; only the owned control/evidence namespace was created.

The original aggregate `PHYSICAL-CLOSURE.json` remains `HANDOFF_REQUIRED`: its unchanged implementation requires two host roles, while this run entered only Mac2. `SCOPE-RECONCILIATION.json` supplements that original result with the actual sole-host FULL and provider terminal; it does not rewrite the aggregate or claim a successful transfer. All actually entered phase scopes returned. Retained bytes are not reclaimed-byte credit.

## Release status

- Ten private signing inputs: **NOT TRANSFERRED**; actual attempt 01 is preserved as FAILED before payload.
- Archive five-pin copy 02: **NOT RUN**, no reservation.
- New-source iOS callback BFT/native and Archive/sign/export/publication: **NOT RUN**, separate original gates and fresh allocation still required.
- The historical preserved-products transfer 03 and frozen57 Mac build/sign/UI evidence remain in their separately qualified scopes. This refusal provides no iOS or publication acceptance.

All receipt bytes are copied from existing outputs or the two exact existing Mac receipt files; no additional Mac observation was recomputed. No private profile payload is present in this packet.
