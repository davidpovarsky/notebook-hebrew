# UIKit arrow affinity diagnostic — CI01 infrastructure failure

Frozen source14050a391cea4867a7d4b98644ee671a7238fdb7; controller980f6aad86fa02ae68d2ecf7e25c58299749149d. GitHub run49152408560, attempt1, job151202088352, runner1000033771.

## Actual outcome and the incorrect closure claim

The coordinator failed during submit-build. The unchanged helper still emitted label com.notebook.qa.editor-uikit-caret3.s14050a391cea-49152408560-1-build and a ProgramArguments path ending Tools/Validation/editor-uikit-caret3/build_only.py. That path was absent from the narrow sparse checkout. The retained GUI stderr283B records Python failing to open it. No original BUILD-WORKER, BUILD-RESULT, TEST-WORKER or RESULT receipt was created; no Products were created. BFT and Native remain NOT_RUN and no affinity diagnostic records exist.

The submit child PID/PG2046 returned0, was reaped, and its recorded group was empty. This proves completion of the bootstrap command only. The actual launchd worker PID/birth and actual submitted-label unload were not captured.

PHYSICAL-CLOSURE.json is preserved byte-exact, including its original OWNED_SCOPE_PHYSICALLY_CLOSED status. Its GUI checks refer only to the unsubmitted arrow-affinity1 label. Its process samples cover the recorded submit/coordinator scopes, not an unrecorded launchd worker. Independent qualification therefore records GUI_UNLOAD_NOT_PROVEN and qualifiedFullPhysicalClosure=false. Provider terminal/close-step success does not repair this evidence gap; no retrospective full physical closure is claimed.

Both Ilan preparation and Gilad source review missed the two hard-coded literals while treating byte identity of submit0987 as sufficient. The narrow successorb048276d changes only those namespace references and trigger bindings, with the same source14050, original assertion set,0.5 tolerance and strict one-method900/360 route. It enters a distinct hosted VM and does not modify this failed attempt.

## Verified custody

All21 producer-index files,13 exact control hashes and449 source inputs (9039445B, Git mode/blob/SHA/size) were independently checked. QUALIFICATION-01.json18c923c5 reports the limited outcome above. Original PHYSICAL-CLOSURE SHA256 is3d47d472ef8e096d8059492cb8c0a302c4a5dc4a815c38d9263cab614c9240c5.

Artifact16692631159 is406565B with SHA256fc6bf694e6c6c0c12912432d720bf3b11cb077fabde21e7021e37e20dea6cab3. Full job raw is691695B/SHA2564d76c18b833a88573791a307aa452f903e8ccd0e1cb2cf69f2a01e2b7da12450. The archive remains retained at /mnt/development/projects/evidence/notebook-uikit-arrow-affinity1-ci-ilan-3ebed39c/fresh01/. This Git proof contains every original producer receipt, full job log and provider/trigger/custody records; archive is not duplicated. The separate GCP custody worker has two independent absence samples and allocation0.

No source defect, Native acceptance, shared Mac allocation, old301 restoration or release conclusion follows from this controller failure.
