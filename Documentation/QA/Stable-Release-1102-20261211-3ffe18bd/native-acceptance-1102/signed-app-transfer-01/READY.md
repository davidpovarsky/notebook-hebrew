# 1102 signed app: original receiver and new native packaging adapter

Source57f8/710 now has a genuine Mac QA build and a separate genuine team-signed copy. SIGNED-TRANSFER-BINDINGS.prepared.json binds actual build c142/cd33 and signer bb2d/4d29 separately. The signed copy has134 members and79,343,500 regular-file bytes; the build's79,086,926 bytes are not the signed inventory.

PACK-SIGNED-APP.py is explicitly NEW. It uses native /usr/bin/tar with COPYFILE_DISABLE=1 to carry the signed regular files, symlink targets and modes. It does not copy the app or alter its metadata. Actual signer RESULT.outputInventory is checked before and after; the archive's complete file/symlink/directory-mode map is checked against the same source. All source paths remain read-only. The packet namespace must be absent and no existing archive is overwritten.

Original c3f9 GCP receive/verify code is retained verbatim as ORIGINAL-GCP-CONTROLLER.py. After a real packaging PASS and FULL, REBIND-RECEIVER.py applies only actual packet/name/path/version/member-count and current peer/OS literals plus explicit file-mode equality. It refuses the original1001 package values and binds the real1102 packaging receipt. No receiver is executed or populated with fabricated packet hashes. The original6 strict team signatures,5 bundle versions, exact app bundle, safe tar paths/symlinks,134 signed members, independent closure and no-app-launch scope stay.

## Finite phase and capacity

Use the original180-second whole/150-second work envelope,128MiB NEW and0.25GiB RAM for packaging and for the receiving transfer. The native tar command itself is bounded to30seconds within that work deadline. The packager measures the actual compressed bytes and allocation and records a conservative restore estimate from the complete source tree plus2MiB metadata inside—not outside—the128MiB limit. The actual receiver still measures its real app+packet allocation against128MiB. No multi-GiB build reserve is introduced.

The original receiver's OS disk floor is4GiB. With only ordinary0.5GiB and this128MiB phase, required free disk is4,966,055,936B. Current coordination's OS RAM2.5GiB plus ordinary0.5GiB plus transfer0.25GiB totals3.25GiB. Warm/cold each retains300/270/30seconds,128MiB NEW and1GiB RAM: same disk entry floor and4GiB RAM with those current reserves. Each phase uses fresh actual peers/capacity; copied bytes remain resident and reduce later UI free space. No cache deletion is a prerequisite in this packet.

Original c3f9 sends an existing GCP packet with strict pinned scp. That route does not itself implement a no-resident-GCP stream. Do not silently claim otherwise. A packet copy on GCP needs a fresh96MiB reserve plus its actual measured bytes and small receipt allowance before the single original download. The actual packet is now PASS ec7602ac / FULL346380f4 on Mac2. It has not been downloaded to GCP or transferred to Mac1. Root selected the new minimal STREAM-SIGNED-APP.py relay. It reuses the existing cffd bounded select/os.read/os.write/deadline pattern; only packet bytes flow through a1MiB GCP memory buffer. The original c3f9 INIT/VERIFY bodies are extracted into RECEIVER-INIT.py and RECEIVER-VERIFY.py with the explicit RECEIVER-ADAPTATION.diff. The earlier unused REBIND-RECEIVER.py resident-route generator remains preparation history and is not the selected execution path.

## Concrete staging and invocation

Stage only PACK-SIGNED-APP.py, PACK-PLAN.json and a fresh actual PACK-ADMISSION.json as normal501:20 under:
/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/control-signed-app-transfer-01

Then the already admitted operator invocation is:
/bin/launchctl asuser 501 /usr/bin/sudo -n -u m1 /usr/bin/env PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/control-signed-app-transfer-01/PACK-SIGNED-APP.py

PACK-ADMISSION.example.json is deliberately false/null. No stage, packaging, transfer, GUI, native app, signing or cleanup is admitted by these files. Packaging is now actually complete. For the selected nonresident route, STREAM-PLAN.json binds its exact result, FULL and measured packet; use STREAM-SIGNED-APP.py with a separate fresh actual receiving admission. Preserve all packet/failure and closure evidence. Root owns each finite execution grant.

## Existing new-app acceptance

Original warm de0c/cold2d57 and their controllers remain byte-identical. Only their already listed literal/app/source/protection bindings will change after verified Mac1 custody. Same bundle ID means old1001 must be absent from runningApplications, not deleted: exact-path open -n, unique PID/bundleURL/executable, and exact owned normal close remain. No LaunchServices reset or bundle-ID-only launch.

Latest retained Apple owner locked receipt1be17e6f at20:01:20 binds current incoming2f26, state1e092, soleDC2C generation268CA, BOTH/batch1/automaticallyfalse, all8 managed files and the97B3aad note. The original next entry requires a fresh owner snapshot; no state reset/replay/release is allowed. Last attempted geometry phase refused AXFocusedApplication -25204 with no Settings input. GUI readiness for the next phase is UNKNOWN until qualified; no focus-guard correction is inferred.

Full member/signature/version/AppIntents/entitlement copy verification can proceed without GUI access. These checks do not pass initial automatic destination registration, four readable/nonoverlapping PDF chips, cold registration or a real post-ACK refresh. Post-ACK/draft-save and PDF attachment-openability stay separate NOT_RUN gates. No old four-window or parser result is promoted.

## Actual packaging and next stream

Actual packaging:21:21:46.675986–21:21:50.132732 UTC, provider job_4cee3a843c3f exit0. Packet28,562,789B / cb2520b52d3ee61b464d3edbd235e66089f3ae2c181df07e6c1361a692c9476a;217tar members,134signed members; packet allocation29,257,728B +restore estimate80,019,456B +2MiB metadata =111,374,336B. RESULTec7602acf327f3211a549bc5f66291c8a1a06ee5864dfd94265e572142895818; FULL346380f4bf22f523cdda521cbe26fec18a908365273da2537ede1371243cb4ef at21:22:55.173617,15PIDs/13privatePGs absent twice/operation lockfree. Raw16-file73,545B mirror is retained under actual-packaging.

The selected stream command is python3 STREAM-SIGNED-APP.py <fresh-admission.json> <fresh-GCP-evidence-namespace>. It has no actual admission. Root must join both hosts before entry. Source packet is already immutable on Mac2; receiver target is still unobserved/absent only by future guard. Sender/receiver endpoints have the same absolute work deadline and emit exact PID/PG/proof metadata; external physical return remains required on both Macs and GCP. Timeout/partial outcomes are preserved, with no retransmit/automatic app launch. The2MiB source/GCP metadata and0.25GiB RAM forecasts are per-host; Mac1 retains128MiB packet+restore budget.

## Late peer disclosure

Root received authentic message70991795 at21:33:14 stating that Hanlin pending4 V2 had actually entered Mac2 at21:15:40 asPID41203 with6GiB RAM and4GiB NEW. That forecast was not in the packaging entry join. The packaging aggregate peer-accounting fit is therefore not claimed complete; the raw actual packet hashes, inventories and own physical closure remain unchanged and no packaging was repeated. LATE-PEER-ACCOUNTING.json records this distinction. A future transfer must count this peer until an authentic FULL return is supplied.
