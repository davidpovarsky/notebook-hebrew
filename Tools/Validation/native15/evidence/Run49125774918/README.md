# Native15 CI3 and original13dc source qualification

Native15 run49125774918/job151117070361 actually passed 15 tests: original Access8 and Mounted7, on Notebook60cb8f5f1a24920123fe1bc163593ad2caaf13db and Hanlin621ab8ce82f122063c0c879219cfa1b1d93fd229. Xcode27.0/27A266a, macOS27 arm64, Aqua UID501, unique GitHub VM.

Both original resolution commands passed within the shared240-second budget (154.673+16.763 seconds). All four original dependency revisions matched. Build passed645.229 seconds; discovery6.331 seconds; native7.667 seconds. Every expected test passed exactly once; no missing, unexpected, failed or skipped case.

Original build/test workers and known command process groups are bound to their original receipts. Independent closure sampled at15:23:28.444694 and15:23:29.673870 UTC, observed both GUI jobs absent and the known coordinator/private groups absent, and returned next allocation0. No cleanup signal was required for these accepted native scopes.

All50 emitted original receipts/logs were read back byte-for-byte from artifact16681442087. All51 receipt-index entries passed their own byte/hash checks; the source manifest also matched1b878d89. The raw899386-byte log and original receipts are preserved here. Artifact ZIP58510358B has GitHub-matching SHA8af480f24b2fe090e7bbf069666a7458d40df41fcc72550d81577b7681aa4edc and is retained on GCP under /mnt/development/projects/notebook-native15-yoav-v3-3ebed39c/CI-RUN49125774918.

## Separate failed archive preservation

Native acceptance is independent of packaging. The original PRODUCTS-RETENTION.json remains RETENTION_FAILED with KeyError('phase'). run_owned spawned ditto before accessing missing result['phase']; its error path entered terminate_group, and its finally block accessed the same absent field. No archive-specific PID, birth, exit status or journal was recorded. Those facts are not reconstructed.

The artifact contains a57204657-byte partial Products.zip, now retained unchanged as Products.original-ci3.zip, SHA11a5f311e87ff75b0ec51b79eec2015ced53560dc77f54237a90bff02785a271. It lacks an end-of-central-directory record and fails zipfile.BadZipFile. There is no complete Products retention or future reuse qualification. The recorded prearchive manifest has817 entries/388621992 regular bytes, but those entries are not claimed recovered.

Commit6ec590d931d56772a2a49173da01a87e42a9c968 adds the retention phase and reads required phase metadata before Popen in our CI adapter. The focused missing-phase regression produced zero Popen calls and zero files. No native tests were repeated and the dispatch marker is unchanged.

## Original13dc source installation

The first GCP source attempt failed naturally and is preserved with its physical closure. Its optional shared source cache lacked ten promised Git blobs; an adjacent native_artifacts.py helper was also absent from the copied installer location, masking the initial failure.

Recovery02 used the unchanged original installer5af797, adjacent helperfad044 and original13dc10 locka8d121. It omitted only the optional --source-cache argument, allowing the original canonical remote clone path. Install exited0 in33.476226 seconds, original --check exited0 in0.540658 seconds. Both exact systemd invocations/PIDs/cgroups were observed absent twice. All736 selected original files/30223817 bytes, all806 original recorded inputs and both generated outputs matched. The ten products/15 target owners have no binaryTargets, managedNativeTargets or filesystemPackages. Allocated root75534336B; future RAM/NEW0; sources remain protected.

This is Linux source installation/check qualification, not Apple/native59 acceptance and not a repair of the separate currentApp621 catalog mismatch. Native59 remains original52PASS/7FAIL onb318 with successor13dc native NOT_RUN. Historical mounted14 has BFT only, all14 native NOT_RUN. The three cohorts remain separate in ACCEPTANCE-SCOPE-LEDGER.json.
