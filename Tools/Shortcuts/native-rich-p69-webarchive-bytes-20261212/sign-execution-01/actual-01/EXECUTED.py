"""NEW bounded GCP exact-file HUBSIGN binding; one sign command, no compile.
The authenticated original sign CLI and manifest are reused with new declared bounds.
Five finite persistence/deadline/stop helpers remain exact from original40151.
No Notes, Mac, native import/run, automatic retry, or successor is invoked.
"""
from pathlib import Path
import os,sys,json,hashlib,time,datetime,subprocess,select,signal,shutil,stat,base64,plistlib,resource
AD=json.loads("{\"phase\":\"p69-carrier-sign-01\",\"owner\":\"/root/apple_notes_sync\",\"planSHA256\":\"edf959f97a2801015322b3db178bd1e2f260c43cd3f921e389c571d86c9f2b32\",\"rootAllocationConfirmed\":true,\"rootAdmissionReference\":\"ROOT-GCP-P69-SIGN-1425-3ffe18bd; Root and Native final source GO for corrected1425926b; Storage29files API exact; prior501e undispatched static defect preserved\",\"compilerOwnerAcceptanceReference\":\"Root Notebook release/consumer owner current explicit acceptance of unchanged174bddee87313445c3ce16e2e27af696bbe118f5/a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7 for this isolated p69 carrier; no fresh upstream ACK claimed or required\",\"compilerSourceSHA\":\"174bddee87313445c3ce16e2e27af696bbe118f5\",\"compilerBinarySHA256\":\"a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7\",\"createdAtUTC\":\"2026-12-12T18:13:04.389+00:00\",\"startByUTC\":\"2026-12-12T18:13:34.389+00:00\",\"absoluteDeadlineUTC\":\"2026-12-12T18:14:04.389+00:00\",\"peerAdditionalBudgetBytes\":4194304,\"peerAdditionalRAMBytes\":805306368,\"peerJoinReference\":\"Fresh GCP capacity/account/absence 2026-12-12T18:12:44.718990+00:00; current Root sign grant; Main bdb38f17 no Mac2 interval, own scope0 reply c95c99a6 at18:12:18. Root/Native/Storage source/API only; ordinary.5GiB RAM plus conservative .25GiB/4MiB GCP metadata peer; no other own execution.\",\"peerScopes\":[{\"owner\":\"ordinary\",\"RAMBytes\":536870912,\"NEWBytes\":0},{\"owner\":\"conservative GCP metadata peer\",\"RAMBytes\":268435456,\"NEWBytes\":4194304,\"evidence\":\"Current source/custody work conservatively joined; not a standing active claim\"},{\"owner\":\"Notebook other execution\",\"RAMBytes\":0,\"NEWBytes\":0,\"evidence\":\"Accepted compile fully returned; no Mac/ASC/import phase\"}],\"compileResultSHA256\":\"19bea3d494965dfccbd7abffd795b67d79922bd1ffe078b5a1ab9db5a0a33ae4\",\"compilePhysicalSHA256\":\"f10500d802c4ef330155797a3af65d018c4ddd42c33d3888e4bd1c2d31ec9ca2\",\"compileProviderSHA256\":\"b8a60d9b10f73ece0802aa6de7bb1f29fcea2968207822b4f2c51f0e9f84fd7f\"}")
PLAN=json.loads("{\"schema\":\"NotebookP69SignOnly.v1\",\"state\":\"SOURCE_ONLY_NOT_ADMITTED\",\"phase\":\"p69-carrier-sign-01\",\"owner\":\"/root/apple_notes_sync\",\"hostID\":\"host_d9371d7904a92eba\",\"linkID\":\"link_6b037fa8537081919acb0c7a2cb11e3e\",\"executionUID\":999,\"executionGID\":991,\"evidenceRoot\":\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-sign-bootstrap-01/output\",\"compilerPath\":\"/mnt/development/projects/evidence/notebook-live-controls-d2f85ca0/tooling-174bd/cherri\",\"compilerSourceSHA\":\"174bddee87313445c3ce16e2e27af696bbe118f5\",\"compilerBinarySHA256\":\"a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7\",\"compilerBytes\":28461192,\"compilerBuildReceiptPath\":\"/mnt/development/projects/evidence/notebook-live-controls-d2f85ca0/tooling-174bd/COMPILER-BUILD.json\",\"compilerBuildReceiptSHA256\":\"89330a8e39181aa0c7905a66187873facb20fd371a66d85b2712a3b68f90dcdf\",\"sourceCommit\":\"d5d5d922d56747ec41a44ee2fd852d5f6d9d08e7\",\"sourceDirectory\":\"Tools/Shortcuts/native-rich-p69-webarchive-bytes-20261212\",\"sourceFilename\":\"Notebook QA 283615b0 F-RICH WebArchive bytes v1.cherri\",\"unsignedFilename\":\"Notebook QA 283615b0 F-RICH WebArchive bytes v1.unsigned.shortcut\",\"sourceSHA256\":\"790aba7e575d2af15ed3a6f5d98b9720d05dcf04142f9c5f5d24aa29caf1456a\",\"sourceBytes\":35865,\"contractSHA256\":\"01ae47dfda6cce65655111452dc4517c63a1103278cef8b99f5fa3b9901519a2\",\"actionCount\":41,\"originalPostREADMECompilerAcceptanceSHA256\":\"8344742f3ed48cf7d10c4c0132d5ba8cfabf737e210be468c483298db88d5fe4\",\"historicalAcceptanceIsNotCurrent\":true,\"currentCompilerOwnerAcceptanceReference\":null,\"wholeSeconds\":60,\"activeSeconds\":40,\"closureSeconds\":20,\"commandMaximumSeconds\":30,\"aggregateNewBytes\":2097152,\"ownRAMBytes\":268435456,\"operatingDiskReserveBytes\":100663296,\"operatingRAMReserveBytes\":1073741824,\"ordinaryRAMMinimumBytes\":536870912,\"unsignedMaximumBytes\":262144,\"logMaximumBytes\":32768,\"boundsProvenance\":\"NEW sign-only60whole/40active/20closure; one command<=30s, own256MiB RAM/2MiB aggregateNEW. Declared by Root for this new binding, not a claim about historical HUBSIGN resource ceilings. Original compile and native routes remain unchanged.\",\"originalFiniteHelperSourceCommit\":\"81ddfd2830dbee72256df6cdfd2d948660eb0361\",\"originalFiniteHelperCallerSHA256\":\"40151d081cfa3a7412e2565dbad8aff6ea72d166e36fb10d138c00249ad35780\",\"reusedExactHelpers\":[\"used\",\"save\",\"persist\",\"remaining\",\"stop_local\"],\"physicalSHA256\":\"aa4a9301bfbe0534a39dd308bb9d6b2c698c5b9bce64aeff7e54785017383f0c\",\"workerSHA256\":\"78c3225a4b945c99ae63b0a364963b9539e93251422668412470c11c38c042c2\",\"currentPeerJoinReference\":null,\"runtimeAuthority\":null,\"compilerRebuild\":false,\"MacCalls\":0,\"NotesCalls\":0,\"automaticRetry\":false,\"automaticSuccessor\":false,\"sourceAndCompilerBeforeAfterRequired\":true,\"wholeGraphEqualityRequired\":true,\"providerNaturalTerminalRequired\":true,\"protectedOriginalState\":\"All compile source/unsigned/compiler/receipts remain read-only and before-after bound. No Mac, Notes, Notebook, Shortcut import/run, original fixture or ledger operation.\",\"metadataTerminalReserveBytes\":65536,\"executionSupplementaryGroupID\":1003,\"bootstrapParent\":\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-sign-bootstrap-01\",\"bootstrapParentUID\":999,\"bootstrapParentGID\":1003,\"bootstrapParentMode\":\"0o2700\",\"parentAllocationIncluded\":true,\"identityCorrectionEvidence\":\"Reuse corrected compile02 actor999/effective primaryGID991/supplementary1003. Only a new exclusive sign bootstrap parent999:1003 mode2700 is created by root; old parentroot:1003 mode2755 and compile outputs remain unchanged.\",\"shortcutName\":\"Notebook QA 283615b0 F-RICH WebArchive bytes v1\",\"signedFilename\":\"Notebook QA 283615b0 F-RICH WebArchive bytes v1.shortcut\",\"manifestFilename\":\"EXACT-FILE-SIGNING.json\",\"signedMaximumBytes\":262144,\"manifestMaximumBytes\":16384,\"originalSignRouteCommit\":\"7cfe7984b7f3a2ae67b4d3f024f1278f808761b4\",\"originalExactFileSigningCommit\":\"122842942cac31da01f5224487c18a56d7a33b0a\",\"originalExactFileSigningReceiptSHA256\":\"8f6208e4dd301fb211e645439610e7aaf7e563e7b2fabbe87808851a731ac884\",\"originalExactFileManifestSHA256\":\"d8fa3d3829ced1e0105b2c92682cb395deb29bc5804a930915de829edcb1e1c9\",\"originalSigningMethod\":\"HUBSIGN_REMOTE_SERVICE\",\"originalSigningService\":\"Shortcuty Sign\",\"historicalSigningResourceLimitsClaimed\":false,\"finiteBaseCommit\":\"abc75a7f9750c00f63d4b7f384bffc9df686501c\",\"finiteBaseWorkerSHA256\":\"3d8dc384a273c028f6c67a888f646c0d84c3a2099540edcb0b48b576307b208d\",\"finiteBasePhysicalSHA256\":\"c7a1f7ce2e8eaf506b6341dff41f361630d578d90ff5bd4e0331bda6d919b020\",\"expectedCompileEvidenceRoot\":\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-compile-bootstrap-02/output\",\"actualCompileCustody\":{\"repository\":\"davidpovarsky/notebook-hebrew\",\"commit\":\"0b1308e320ba9e2fb767cc3590d546c6cf7463fa\",\"directory\":\"Tools/Shortcuts/native-rich-p69-webarchive-bytes-20261212/compile-execution-02/actual-01\",\"resultSHA256\":\"19bea3d494965dfccbd7abffd795b67d79922bd1ffe078b5a1ab9db5a0a33ae4\",\"physicalSHA256\":\"f10500d802c4ef330155797a3af65d018c4ddd42c33d3888e4bd1c2d31ec9ca2\",\"providerSHA256\":\"b8a60d9b10f73ece0802aa6de7bb1f29fcea2968207822b4f2c51f0e9f84fd7f\",\"providerJobID\":\"job_d5a5d4091725\",\"providerFinishedAt\":\"2026-12-12T17:56:48.101683+00:00\"},\"actualUnsigned\":{\"path\":\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-compile-bootstrap-02/output/Notebook QA 283615b0 F-RICH WebArchive bytes v1.unsigned.shortcut\",\"bytes\":32357,\"sha256\":\"3f2dd582be8d82cb625eb0cc7e94599a2b95c68ad10bb68e74a2d7d83ec415bc\",\"device\":2049,\"inode\":8766699,\"uid\":999,\"gid\":1003,\"mode\":420,\"nlink\":1,\"mtimeNS\":\"1797098206821551575\",\"identitySource\":\"Raw compile RESULT retains mtimeNS as an integer; this descriptive plan uses a decimal string without precision loss.\"},\"actualSourcePath\":\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-compile-bootstrap-02/output/Notebook QA 283615b0 F-RICH WebArchive bytes v1.cherri\",\"maximumSignCalls\":1,\"compileCalls\":0,\"unsignedBeforeAfterRequired\":true,\"signatureVerificationTier\":\"AEA1_HEADER_PASS\",\"transportCorrection\":{\"previousCommit\":\"501e3cae35a9957de74847f0a1cfa7ad7810e337\",\"previousStatus\":\"UNENTERED_STATIC_ARGUMENT_SIZE_FAILURE\",\"sourceFromQualifiedCompilePath\":true,\"originalSourceInputPinRetained\":true,\"maximumIndividualArgumentBytesExclusive\":131072}}")
CONTRACT=json.loads("\"{\\n  \\\"schema\\\": \\\"NotebookFRichCarrierSource.v1\\\",\\n  \\\"name\\\": \\\"Notebook QA 283615b0 F-RICH WebArchive bytes v1\\\",\\n  \\\"scope\\\": \\\"283615b0-6031-4a7d-b555-bb2f9fc22b2c\\\",\\n  \\\"sourceSHA256\\\": \\\"790aba7e575d2af15ed3a6f5d98b9720d05dcf04142f9c5f5d24aa29caf1456a\\\",\\n  \\\"sourceBytes\\\": 35865,\\n  \\\"actionCount\\\": 41,\\n  \\\"originalCommit\\\": \\\"122842942cac31da01f5224487c18a56d7a33b0a\\\",\\n  \\\"originalSourceSHA256\\\": \\\"eada5becd0681b34db4fc0d59506044662b5b511ec1c75707604cfb96b89a9a2\\\",\\n  \\\"originalIndicesRetained\\\": [\\n    0,\\n    1,\\n    2,\\n    3,\\n    4,\\n    5,\\n    6,\\n    7,\\n    8,\\n    13,\\n    14,\\n    15,\\n    16,\\n    17,\\n    18,\\n    19,\\n    20,\\n    21,\\n    22,\\n    31,\\n    32,\\n    33,\\n    34,\\n    41,\\n    42,\\n    43,\\n    44,\\n    45,\\n    46,\\n    47,\\n    48,\\n    49,\\n    50,\\n    59,\\n    60,\\n    61,\\n    62,\\n    63,\\n    64,\\n    65,\\n    66\\n  ],\\n  \\\"originalIndicesChanged\\\": [\\n    0,\\n    1,\\n    4,\\n    5,\\n    16,\\n    19,\\n    47,\\n    48,\\n    62,\\n    63,\\n    66\\n  ],\\n  \\\"originalConverterExactlyEqual\\\": true,\\n  \\\"originalEncoderExactlyEqual\\\": true,\\n  \\\"converterSHA256\\\": \\\"7a139833f1365b705c8f79f6e2a1fd11de4057393752ef8219bf4a2bf20dc0f9\\\",\\n  \\\"encoderSHA256\\\": \\\"e31364752f275c77ecc4ba39d4c1e27eb8f9bfd6a4dcd35c941787e472d3db1d\\\",\\n  \\\"backwardActionOutputReferences\\\": 17,\\n  \\\"balancedControlFlow\\\": true,\\n  \\\"sourceIdentity\\\": {\\n    \\\"accountID\\\": \\\"x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICAccount/p6\\\",\\n    \\\"folderID\\\": \\\"x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICFolder/p68\\\",\\n    \\\"folderName\\\": \\\"NSQ-20261210-283615b0-6031-4a7d-b555-bb2f9fc22b2c\\\",\\n    \\\"noteID\\\": \\\"x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICNote/p69\\\",\\n    \\\"title\\\": \\\"\u05e2\u05e9\u05d9\u05e8 / Rich\\\",\\n    \\\"expectedWholeFolderCount\\\": 1\\n  },\\n  \\\"scopeRule\\\": \\\"Exact native title filter, inventory count1, folder guard, title-presence guard, output count1; sourceID is a fixed genuine synthetic binding requiring independent before/after identity readback.\\\",\\n  \\\"canonicalCreateSuccessAdopted\\\": false,\\n  \\\"createIntentMustNotBeRetried\\\": true,\\n  \\\"sourceIdentityEvidenceCommit\\\": \\\"ea62f6895a267fbeaf6b294b7a1223bf8bdb60f2\\\",\\n  \\\"nativeReadResultSHA256\\\": \\\"5d68ca9cf9ac577abda2100f7a98b5623f8e09b0709c25d1a5ad1b064ea32b5c\\\",\\n  \\\"attachmentObservation\\\": {\\n    \\\"count\\\": 1,\\n    \\\"id\\\": \\\"x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICAttachment/p70\\\",\\n    \\\"name\\\": \\\"missing value\\\",\\n    \\\"typeOrTableIdentityProven\\\": false\\n  },\\n  \\\"limits\\\": {\\n    \\\"maxOutputBytes\\\": 2097152,\\n    \\\"maxDecodedBytesPerRecord\\\": 524288,\\n    \\\"maxDecodedBytesTotal\\\": 524288,\\n    \\\"nativeSeconds\\\": 60,\\n    \\\"wholeEnvelopeSeconds\\\": 110,\\n    \\\"maxNewDiskBytes\\\": 8388608,\\n    \\\"maxRSSBytes\\\": 268435456\\n  },\\n  \\\"compile\\\": \\\"NOT_RUN\\\",\\n  \\\"sign\\\": \\\"NOT_RUN\\\",\\n  \\\"import\\\": \\\"NOT_RUN\\\",\\n  \\\"nativeRun\\\": \\\"NOT_RUN\\\",\\n  \\\"notebookImportOrACKAccepted\\\": false,\\n  \\\"richFidelityAccepted\\\": false,\\n  \\\"currentCompilerOwnerAcceptance\\\": \\\"Must be recovered or obtained for the actual pinned compile\\\",\\n  \\\"runtimeAuthorization\\\": \\\"No native runtime grant is supplied by this source packet\\\",\\n  \\\"noActions\\\": [\\n    \\\"Save/Open picker\\\",\\n    \\\"Notes mutation\\\",\\n    \\\"Notebook/AppIntent\\\",\\n    \\\"ledger/outbox\\\",\\n    \\\"network\\\",\\n    \\\"nested shortcut\\\"\\n  ]\\n}\\n\"")
PHYSICAL=json.loads("\"\\\"\\\"\\\"New GCP-only independent closure binding; no signer or Mac action.\\\"\\\"\\\"\\nimport os,sys,json,time,datetime\\nREQ=json.loads(sys.argv[1])\\nend=REQ[\\\"deadlineEpoch\\\"]\\nknown=set(REQ[\\\"knownPIDs\\\"]);groups=set(REQ[\\\"knownPGIDs\\\"])\\nassert len(known)<=4 and len(groups)<=4\\ndef census():\\n rows=[]\\n for name in os.listdir(\\\"/proc\\\"):\\n  if not name.isdigit():continue\\n  try:\\n   s=open(\\\"/proc/\\\"+name+\\\"/stat\\\").read()\\n   tail=s.rsplit(\\\")\\\",1)[1].split()\\n   pid=int(name);pg=int(tail[2])\\n   if pid in known or pg in groups:rows.append({\\\"pid\\\":pid,\\\"ppid\\\":int(tail[1]),\\\"pgid\\\":pg,\\\"state\\\":tail[0]})\\n  except FileNotFoundError:continue\\n  except ProcessLookupError:continue\\n  except BaseException:raise\\n return rows\\nchecks=[]\\nfor i in range(2):\\n assert time.time()+.6<end\\n checks.append({\\\"at\\\":datetime.datetime.now(datetime.timezone.utc).isoformat(),\\\"remaining\\\":census()})\\n if i==0:time.sleep(.5)\\nfull=all(not x[\\\"remaining\\\"] for x in checks) and time.time()<end\\nrecord={\\\"schema\\\":\\\"NotebookP69SignPhysical.v1\\\",\\\"outcome\\\":\\\"FULL_SIGNER_GROUP_RETURN\\\" if full else \\\"HANDOFF_REQUIRED\\\",\\\"checks\\\":checks,\\\"knownPIDs\\\":sorted(known),\\\"knownPGIDs\\\":sorted(groups),\\\"providerNaturalTerminalRequired\\\":True,\\\"deadlineEpoch\\\":end}\\nprint(json.dumps(record,sort_keys=True),flush=True)\\nsys.exit(0 if full else 1)\\n\"")
COMPILE=json.loads("{\"resultRaw\":\"{\\n  \\\"MacCalls\\\": 0,\\n  \\\"NotesCalls\\\": 0,\\n  \\\"at\\\": \\\"2026-12-12T17:56:46.964949+00:00\\\",\\n  \\\"automaticRetry\\\": false,\\n  \\\"automaticSuccessor\\\": false,\\n  \\\"compileDispatched\\\": true,\\n  \\\"compilerBinarySHA256\\\": \\\"a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7\\\",\\n  \\\"compilerExitCode\\\": 0,\\n  \\\"compilerSourceSHA\\\": \\\"174bddee87313445c3ce16e2e27af696bbe118f5\\\",\\n  \\\"controllerPGID\\\": 1775047,\\n  \\\"controllerPID\\\": 1775059,\\n  \\\"graph\\\": {\\n    \\\"actionCount\\\": 41,\\n    \\\"compiledGraphSHA256\\\": \\\"2732a42d7f319c2f9567a7bb85ba6d664391b20cc3b41114393015fccd7a61c5\\\",\\n    \\\"compilerUnchanged\\\": true,\\n    \\\"currentCompilerOwnerAcceptanceReference\\\": \\\"Root Notebook release/consumer owner current explicit acceptance of unchanged174bddee87313445c3ce16e2e27af696bbe118f5/a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7 for this p69 carrier; no fresh upstream ACK claimed or required\\\",\\n    \\\"nativeRun\\\": false,\\n    \\\"sourceUnchanged\\\": true,\\n    \\\"unsigned\\\": {\\n      \\\"bytes\\\": 32357,\\n      \\\"device\\\": 2049,\\n      \\\"gid\\\": 1003,\\n      \\\"inode\\\": 8766699,\\n      \\\"mode\\\": 420,\\n      \\\"mtimeNS\\\": 1797098206821551575,\\n      \\\"nlink\\\": 1,\\n      \\\"path\\\": \\\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-compile-bootstrap-02/output/Notebook QA 283615b0 F-RICH WebArchive bytes v1.unsigned.shortcut\\\",\\n      \\\"sha256\\\": \\\"3f2dd582be8d82cb625eb0cc7e94599a2b95c68ad10bb68e74a2d7d83ec415bc\\\",\\n      \\\"uid\\\": 999\\n    },\\n    \\\"wholeGraphEqual\\\": true\\n  },\\n  \\\"maximumObservedOwnRSSBytes\\\": 41267200,\\n  \\\"outcome\\\": \\\"COMPILE_GRAPH_VALIDATED\\\",\\n  \\\"schema\\\": \\\"NotebookP69CompileResult.v1\\\",\\n  \\\"signCalls\\\": 0,\\n  \\\"sourceSHA256\\\": \\\"790aba7e575d2af15ed3a6f5d98b9720d05dcf04142f9c5f5d24aa29caf1456a\\\",\\n  \\\"unsigned\\\": {\\n    \\\"bytes\\\": 32357,\\n    \\\"device\\\": 2049,\\n    \\\"gid\\\": 1003,\\n    \\\"inode\\\": 8766699,\\n    \\\"mode\\\": 420,\\n    \\\"mtimeNS\\\": 1797098206821551575,\\n    \\\"nlink\\\": 1,\\n    \\\"path\\\": \\\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-compile-bootstrap-02/output/Notebook QA 283615b0 F-RICH WebArchive bytes v1.unsigned.shortcut\\\",\\n    \\\"sha256\\\": \\\"3f2dd582be8d82cb625eb0cc7e94599a2b95c68ad10bb68e74a2d7d83ec415bc\\\",\\n    \\\"uid\\\": 999\\n  }\\n}\\n\",\"physicalRaw\":\"{\\n  \\\"allocatedBytes\\\": 233472,\\n  \\\"at\\\": \\\"2026-12-12T17:56:48.069659+00:00\\\",\\n  \\\"futureAllocationReturnedOnlyAfterProvider\\\": true,\\n  \\\"independent\\\": {\\n    \\\"checks\\\": [\\n      {\\n        \\\"at\\\": \\\"2026-12-12T17:56:47.004679+00:00\\\",\\n        \\\"remaining\\\": []\\n      },\\n      {\\n        \\\"at\\\": \\\"2026-12-12T17:56:47.517283+00:00\\\",\\n        \\\"remaining\\\": []\\n      }\\n    ],\\n    \\\"deadlineEpoch\\\": 1797098261.559,\\n    \\\"knownPGIDs\\\": [\\n      1775060\\n    ],\\n    \\\"knownPIDs\\\": [\\n      1775060\\n    ],\\n    \\\"observerExitCode\\\": 0,\\n    \\\"observerPGID\\\": 1775066,\\n    \\\"observerPID\\\": 1775066,\\n    \\\"outcome\\\": \\\"FULL_COMPILER_GROUP_RETURN\\\",\\n    \\\"providerNaturalTerminalRequired\\\": true,\\n    \\\"schema\\\": \\\"NotebookP69CompilePhysical.v1\\\"\\n  },\\n  \\\"outcome\\\": \\\"FULL_RECORDED_CHILD_RETURN\\\",\\n  \\\"outerChecks\\\": [\\n    {\\n      \\\"at\\\": \\\"2026-12-12T17:56:47.535684+00:00\\\",\\n      \\\"remaining\\\": []\\n    },\\n    {\\n      \\\"at\\\": \\\"2026-12-12T17:56:48.053125+00:00\\\",\\n      \\\"remaining\\\": []\\n    }\\n  ],\\n  \\\"providerNaturalTerminalRequired\\\": true,\\n  \\\"retainedBytesNotFreed\\\": true,\\n  \\\"withinWholeDeadline\\\": true\\n}\\n\",\"providerRaw\":\"{\\n  \\\"ok\\\": true,\\n  \\\"job\\\": {\\n    \\\"id\\\": \\\"job_d5a5d4091725\\\",\\n    \\\"type\\\": \\\"job_result\\\",\\n    \\\"source\\\": \\\"exec@host_d9371d7904a92eba\\\",\\n    \\\"severity\\\": \\\"info\\\",\\n    \\\"tool\\\": \\\"exec\\\",\\n    \\\"host\\\": \\\"host_d9371d7904a92eba\\\",\\n    \\\"status\\\": \\\"succeeded\\\",\\n    \\\"exit_code\\\": 0,\\n    \\\"created_at\\\": 1797098205.7436426,\\n    \\\"started_at\\\": \\\"2026-12-12T17:56:45.783508+00:00\\\",\\n    \\\"finished_at\\\": \\\"2026-12-12T17:56:48.101683+00:00\\\",\\n    \\\"duration_s\\\": 2.32,\\n    \\\"error\\\": null,\\n    \\\"output_truncated\\\": false,\\n    \\\"timeout_s\\\": 60,\\n    \\\"read\\\": false,\\n    \\\"notified\\\": {\\n      \\\"telegram\\\": null,\\n      \\\"resend\\\": null\\n    },\\n    \\\"notify_spec\\\": {},\\n    \\\"output\\\": \\\"{\\\\\\\"phase\\\\\\\": \\\\\\\"P69_EXCLUSIVE_BOOTSTRAP_PARENT\\\\\\\", \\\\\\\"at\\\\\\\": \\\\\\\"2026-12-12T17:56:45.995010+00:00\\\\\\\", \\\\\\\"path\\\\\\\": \\\\\\\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-compile-bootstrap-02\\\\\\\", \\\\\\\"device\\\\\\\": 2049, \\\\\\\"inode\\\\\\\": 8766687, \\\\\\\"uid\\\\\\\": 999, \\\\\\\"gid\\\\\\\": 1003, \\\\\\\"mode\\\\\\\": \\\\\\\"0o2700\\\\\\\", \\\\\\\"allocatedBytes\\\\\\\": 4096, \\\\\\\"existingDirectoriesChanged\\\\\\\": false}\\\\n{\\\\\\\"phase\\\\\\\": \\\\\\\"P69_COMPILE_PROVIDER_ENTRY\\\\\\\", \\\\\\\"at\\\\\\\": \\\\\\\"2026-12-12T17:56:46.744936+00:00\\\\\\\", \\\\\\\"pid\\\\\\\": 1775059, \\\\\\\"pgid\\\\\\\": 1775047, \\\\\\\"deadlineUTC\\\\\\\": \\\\\\\"2026-12-12T17:57:43.559+00:00\\\\\\\", \\\\\\\"evidence\\\\\\\": \\\\\\\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-compile-bootstrap-02/output\\\\\\\"}\\\\n{\\\\\\\"phase\\\\\\\": \\\\\\\"P69_COMPILE_CHILD_ENTRY\\\\\\\", \\\\\\\"at\\\\\\\": \\\\\\\"2026-12-12T17:56:46.783433+00:00\\\\\\\", \\\\\\\"pid\\\\\\\": 1775060, \\\\\\\"pgid\\\\\\\": 1775060}\\\\n{\\\\\\\"phase\\\\\\\": \\\\\\\"P69_COMPILE_TERMINAL\\\\\\\", \\\\\\\"outcome\\\\\\\": \\\\\\\"PASS\\\\\\\", \\\\\\\"evidence\\\\\\\": \\\\\\\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-compile-bootstrap-02/output\\\\\\\", \\\\\\\"result\\\\\\\": {\\\\\\\"schema\\\\\\\": \\\\\\\"NotebookP69CompileResult.v1\\\\\\\", \\\\\\\"outcome\\\\\\\": \\\\\\\"COMPILE_GRAPH_VALIDATED\\\\\\\", \\\\\\\"at\\\\\\\": \\\\\\\"2026-12-12T17:56:46.964949+00:00\\\\\\\", \\\\\\\"controllerPID\\\\\\\": 1775059, \\\\\\\"controllerPGID\\\\\\\": 1775047, \\\\\\\"sourceSHA256\\\\\\\": \\\\\\\"790aba7e575d2af15ed3a6f5d98b9720d05dcf04142f9c5f5d24aa29caf1456a\\\\\\\", \\\\\\\"compilerSourceSHA\\\\\\\": \\\\\\\"174bddee87313445c3ce16e2e27af696bbe118f5\\\\\\\", \\\\\\\"compilerBinarySHA256\\\\\\\": \\\\\\\"a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7\\\\\\\", \\\\\\\"compileDispatched\\\\\\\": true, \\\\\\\"automaticRetry\\\\\\\": false, \\\\\\\"automaticSuccessor\\\\\\\": false, \\\\\\\"signCalls\\\\\\\": 0, \\\\\\\"MacCalls\\\\\\\": 0, \\\\\\\"NotesCalls\\\\\\\": 0, \\\\\\\"unsigned\\\\\\\": {\\\\\\\"path\\\\\\\": \\\\\\\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-compile-bootstrap-02/output/Notebook QA 283615b0 F-RICH WebArchive bytes v1.unsigned.shortcut\\\\\\\", \\\\\\\"device\\\\\\\": 2049, \\\\\\\"inode\\\\\\\": 8766699, \\\\\\\"bytes\\\\\\\": 32357, \\\\\\\"mode\\\\\\\": 420, \\\\\\\"uid\\\\\\\": 999, \\\\\\\"gid\\\\\\\": 1003, \\\\\\\"nlink\\\\\\\": 1, \\\\\\\"mtimeNS\\\\\\\": 1797098206821551575, \\\\\\\"sha256\\\\\\\": \\\\\\\"3f2dd582be8d82cb625eb0cc7e94599a2b95c68ad10bb68e74a2d7d83ec415bc\\\\\\\"}, \\\\\\\"graph\\\\\\\": {\\\\\\\"wholeGraphEqual\\\\\\\": true, \\\\\\\"actionCount\\\\\\\": 41, \\\\\\\"compiledGraphSHA256\\\\\\\": \\\\\\\"2732a42d7f319c2f9567a7bb85ba6d664391b20cc3b41114393015fccd7a61c5\\\\\\\", \\\\\\\"unsigned\\\\\\\": {\\\\\\\"path\\\\\\\": \\\\\\\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-compile-bootstrap-02/output/Notebook QA 283615b0 F-RICH WebArchive bytes v1.unsigned.shortcut\\\\\\\", \\\\\\\"device\\\\\\\": 2049, \\\\\\\"inode\\\\\\\": 8766699, \\\\\\\"bytes\\\\\\\": 32357, \\\\\\\"mode\\\\\\\": 420, \\\\\\\"uid\\\\\\\": 999, \\\\\\\"gid\\\\\\\": 1003, \\\\\\\"nlink\\\\\\\": 1, \\\\\\\"mtimeNS\\\\\\\": 1797098206821551575, \\\\\\\"sha256\\\\\\\": \\\\\\\"3f2dd582be8d82cb625eb0cc7e94599a2b95c68ad10bb68e74a2d7d83ec415bc\\\\\\\"}, \\\\\\\"sourceUnchanged\\\\\\\": true, \\\\\\\"compilerUnchanged\\\\\\\": true, \\\\\\\"currentCompilerOwnerAcceptanceReference\\\\\\\": \\\\\\\"Root Notebook release/consumer owner current explicit acceptance of unchanged174bddee87313445c3ce16e2e27af696bbe118f5/a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7 for this p69 carrier; no fresh upstream ACK claimed or required\\\\\\\", \\\\\\\"nativeRun\\\\\\\": false}, \\\\\\\"compilerExitCode\\\\\\\": 0, \\\\\\\"maximumObservedOwnRSSBytes\\\\\\\": 41267200}, \\\\\\\"physical\\\\\\\": {\\\\\\\"at\\\\\\\": \\\\\\\"2026-12-12T17:56:48.069659+00:00\\\\\\\", \\\\\\\"outcome\\\\\\\": \\\\\\\"FULL_RECORDED_CHILD_RETURN\\\\\\\", \\\\\\\"independent\\\\\\\": {\\\\\\\"checks\\\\\\\": [{\\\\\\\"at\\\\\\\": \\\\\\\"2026-12-12T17:56:47.004679+00:00\\\\\\\", \\\\\\\"remaining\\\\\\\": []}, {\\\\\\\"at\\\\\\\": \\\\\\\"2026-12-12T17:56:47.517283+00:00\\\\\\\", \\\\\\\"remaining\\\\\\\": []}], \\\\\\\"deadlineEpoch\\\\\\\": 1797098261.559, \\\\\\\"knownPGIDs\\\\\\\": [1775060], \\\\\\\"knownPIDs\\\\\\\": [1775060], \\\\\\\"outcome\\\\\\\": \\\\\\\"FULL_COMPILER_GROUP_RETURN\\\\\\\", \\\\\\\"providerNaturalTerminalRequired\\\\\\\": true, \\\\\\\"schema\\\\\\\": \\\\\\\"NotebookP69CompilePhysical.v1\\\\\\\", \\\\\\\"observerPID\\\\\\\": 1775066, \\\\\\\"observerPGID\\\\\\\": 1775066, \\\\\\\"observerExitCode\\\\\\\": 0}, \\\\\\\"outerChecks\\\\\\\": [{\\\\\\\"at\\\\\\\": \\\\\\\"2026-12-12T17:56:47.535684+00:00\\\\\\\", \\\\\\\"remaining\\\\\\\": []}, {\\\\\\\"at\\\\\\\": \\\\\\\"2026-12-12T17:56:48.053125+00:00\\\\\\\", \\\\\\\"remaining\\\\\\\": []}], \\\\\\\"providerNaturalTerminalRequired\\\\\\\": true, \\\\\\\"futureAllocationReturnedOnlyAfterProvider\\\\\\\": true, \\\\\\\"retainedBytesNotFreed\\\\\\\": true, \\\\\\\"withinWholeDeadline\\\\\\\": true, \\\\\\\"allocatedBytes\\\\\\\": 233472}, \\\\\\\"physicalSHA256\\\\\\\": \\\\\\\"f10500d802c4ef330155797a3af65d018c4ddd42c33d3888e4bd1c2d31ec9ca2\\\\\\\", \\\\\\\"noAutomaticSuccessor\\\\\\\": true}\\\"\\n  }\\n}\\n\",\"resultSHA256\":\"19bea3d494965dfccbd7abffd795b67d79922bd1ffe078b5a1ab9db5a0a33ae4\",\"physicalSHA256\":\"f10500d802c4ef330155797a3af65d018c4ddd42c33d3888e4bd1c2d31ec9ca2\",\"providerSHA256\":\"b8a60d9b10f73ece0802aa6de7bb1f29fcea2968207822b4f2c51f0e9f84fd7f\",\"sourcePath\":\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-compile-bootstrap-02/output/Notebook QA 283615b0 F-RICH WebArchive bytes v1.cherri\",\"unsignedPath\":\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/p69-webarchive-compile-bootstrap-02/output/Notebook QA 283615b0 F-RICH WebArchive bytes v1.unsigned.shortcut\"}")
ACTUAL_SOURCE=globals().get("ACTUAL_SOURCE")
assert isinstance(ACTUAL_SOURCE,bytes)
ad=AD;ev=Path(PLAN["evidenceRoot"]);CAP=PLAN["aggregateNewBytes"];RESERVE=64*1024
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
end=datetime.datetime.fromisoformat(ad["absoluteDeadlineUTC"]).timestamp();active=end-20
created=datetime.datetime.fromisoformat(ad["createdAtUTC"]).timestamp()
assert ad["rootAllocationConfirmed"] is True and ad["owner"]==PLAN["owner"]=="/root/apple_notes_sync"
assert ad["phase"]==PLAN["phase"] and ad["planSHA256"]==hashlib.sha256(json.dumps(PLAN,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
assert ad["rootAdmissionReference"] and ad["peerJoinReference"] and ad["compilerOwnerAcceptanceReference"]
assert ad["compilerSourceSHA"]==PLAN["compilerSourceSHA"] and ad["compilerBinarySHA256"]==PLAN["compilerBinarySHA256"]
assert end-created==60 and datetime.datetime.fromisoformat(ad["startByUTC"]).timestamp()-created==30
assert created<=time.time()<=datetime.datetime.fromisoformat(ad["startByUTC"]).timestamp() and active-time.time()>32
assert type(ad["peerAdditionalBudgetBytes"]) is int and ad["peerAdditionalBudgetBytes"]>=0
assert type(ad["peerAdditionalRAMBytes"]) is int and ad["peerAdditionalRAMBytes"]>=536870912
assert isinstance(ad["peerScopes"],list) and os.geteuid()==999 and os.getegid()==991 and 1003 in os.getgroups()
assert isinstance(COMPILE,dict) and set(COMPILE)=={"resultRaw","physicalRaw","providerRaw","resultSHA256","physicalSHA256","providerSHA256","sourcePath","unsignedPath"}
assert ad["compileResultSHA256"]==COMPILE["resultSHA256"] and ad["compilePhysicalSHA256"]==COMPILE["physicalSHA256"] and ad["compileProviderSHA256"]==COMPILE["providerSHA256"]
assert str(ev.parent)==PLAN["bootstrapParent"] and not os.path.lexists(ev) and ev.parent.is_dir() and not ev.parent.is_symlink()
parent=os.lstat(ev.parent)
assert (parent.st_uid,parent.st_gid,stat.S_IMODE(parent.st_mode))==(999,1003,0o2700) and not any(ev.parent.iterdir())
assert hashlib.sha256(CONTRACT.encode()).hexdigest()==PLAN["contractSHA256"]
assert hashlib.sha256(PHYSICAL.encode()).hexdigest()==PLAN["physicalSHA256"]
assert shutil.disk_usage(ev.parent).free>=PLAN["operatingDiskReserveBytes"]+CAP+ad["peerAdditionalBudgetBytes"]
def memavailable():
 rows=dict(line.split(":",1) for line in Path("/proc/meminfo").read_text().splitlines())
 return int(rows["MemAvailable"].split()[0])*1024
assert memavailable()>=PLAN["operatingRAMReserveBytes"]+PLAN["ownRAMBytes"]+ad["peerAdditionalRAMBytes"]
def leaf(path,expected=None,maximum=None):
 p=Path(path);s=os.lstat(p)
 assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
 if maximum is not None:assert s.st_size<=maximum
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  first=os.fstat(fd);assert (first.st_dev,first.st_ino,first.st_size,first.st_mtime_ns)==(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
  h=hashlib.sha256()
  while True:
   b=os.read(fd,65536)
   if not b:break
   h.update(b)
  last=os.fstat(fd);cur=os.lstat(p)
  assert (last.st_dev,last.st_ino,last.st_size,last.st_mtime_ns)==(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)==(cur.st_dev,cur.st_ino,cur.st_size,cur.st_mtime_ns)
 finally:os.close(fd)
 row={"path":str(p),"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mode":stat.S_IMODE(s.st_mode),"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"mtimeNS":s.st_mtime_ns,"sha256":h.hexdigest()}
 if expected is not None:assert row["sha256"]==expected
 return row
compiler=Path(PLAN["compilerPath"]);compiler_before=leaf(compiler,PLAN["compilerBinarySHA256"],PLAN["compilerBytes"])
assert compiler_before["bytes"]==PLAN["compilerBytes"] and os.access(compiler,os.X_OK)
# Validate completed compile custody before creating any sign output or dispatching.
def compile_custody():
 assert all(COMPILE[k+"SHA256"]==PLAN["actualCompileCustody"][k+"SHA256"] for k in ("result","physical","provider"))
 assert COMPILE["sourcePath"]==PLAN["actualSourcePath"] and COMPILE["unsignedPath"]==PLAN["actualUnsigned"]["path"]
 raw={}
 for kind,limit in (("result",16384),("physical",32768),("provider",65536)):
  s=COMPILE[kind+"Raw"];assert isinstance(s,str) and 0<len(s.encode())<=limit
  assert hashlib.sha256(s.encode()).hexdigest()==COMPILE[kind+"SHA256"]
  raw[kind]=json.loads(s)
 r=raw["result"];ph=raw["physical"];outer=raw["provider"]
 assert r["schema"]=="NotebookP69CompileResult.v1" and r["outcome"]=="COMPILE_GRAPH_VALIDATED"
 assert r["compileDispatched"] is True and r["compilerExitCode"]==0 and "error" not in r and "persistenceError" not in r
 assert r["sourceSHA256"]==PLAN["sourceSHA256"] and r["compilerSourceSHA"]==PLAN["compilerSourceSHA"] and r["compilerBinarySHA256"]==PLAN["compilerBinarySHA256"]
 assert r["signCalls"]==r["MacCalls"]==r["NotesCalls"]==0 and r["automaticRetry"] is False and r["automaticSuccessor"] is False
 assert ph["outcome"]=="FULL_RECORDED_CHILD_RETURN" and ph["withinWholeDeadline"] is True and "persistenceError" not in ph
 independent=ph["independent"];checks=ph["outerChecks"]
 assert independent["outcome"]=="FULL_COMPILER_GROUP_RETURN" and independent["observerExitCode"]==0
 assert len(independent["checks"])==2 and all(x["remaining"]==[] for x in independent["checks"])
 assert len(checks)==2 and all("error" not in x and x["remaining"]==[] for x in checks)
 assert outer["ok"] is True
 job=outer["job"]
 assert job["host"]==PLAN["hostID"] and job["source"]=="exec@"+PLAN["hostID"] and job["id"].startswith("job_")
 assert job["status"]=="succeeded" and job["exit_code"]==0 and job["error"] is None and job["output_truncated"] is False and job["timeout_s"]==60
 terminal=[]
 for line in job["output"].splitlines():
  if line.startswith("{"):
   item=json.loads(line)
   if item.get("phase")=="P69_COMPILE_TERMINAL":terminal.append(item)
 assert len(terminal)==1
 term=terminal[0]
 assert term["outcome"]=="PASS" and term["result"]==r and term["physical"]==ph and term["physicalSHA256"]==COMPILE["physicalSHA256"] and term["noAutomaticSuccessor"] is True
 finished=datetime.datetime.fromisoformat(job["finished_at"]).timestamp()
 assert datetime.datetime.fromisoformat(job["started_at"]).timestamp()<=finished<=independent["deadlineEpoch"]+2
 root=Path(PLAN["expectedCompileEvidenceRoot"])
 assert term["evidence"]==str(root) and Path(COMPILE["sourcePath"])==root/PLAN["sourceFilename"] and Path(COMPILE["unsignedPath"])==root/PLAN["unsignedFilename"]
 for directory in (root,*root.parents):assert directory.is_dir() and not directory.is_symlink()
 for filename,kind,limit in (("RESULT.json","result",16384),("PHYSICAL-CLOSURE.json","physical",32768)):
  row=leaf(root/filename,COMPILE[kind+"SHA256"],limit)
  assert row["uid"]==999 and row["gid"]==1003 and row["bytes"]==len(COMPILE[kind+"Raw"].encode())
 source=leaf(COMPILE["sourcePath"],PLAN["sourceSHA256"],PLAN["sourceBytes"])
 unsigned=leaf(COMPILE["unsignedPath"],r["unsigned"]["sha256"],PLAN["unsignedMaximumBytes"])
 assert source["uid"]==unsigned["uid"]==999 and source["gid"]==unsigned["gid"]==1003 and source["bytes"]==PLAN["sourceBytes"]
 assert unsigned==r["unsigned"]==r["graph"]["unsigned"] and unsigned["sha256"]==PLAN["actualUnsigned"]["sha256"] and unsigned["bytes"]==PLAN["actualUnsigned"]["bytes"] and r["graph"]["wholeGraphEqual"] is True and r["graph"]["actionCount"]==41
 assert str(unsigned["mtimeNS"])==PLAN["actualUnsigned"]["mtimeNS"]
 assert r["graph"]["sourceUnchanged"] is True and r["graph"]["compilerUnchanged"] is True
 assert r["graph"]["currentCompilerOwnerAcceptanceReference"] and r["graph"]["nativeRun"] is False
 return source,unsigned,r["graph"],job["id"]
source_before,unsigned_before,compile_graph,compile_job=compile_custody()
source_path=Path(COMPILE["sourcePath"]);unsigned_path=Path(COMPILE["unsignedPath"])
# Reuse the exact completed compile source; do not duplicate it in the transport.
source_identity=tuple(source_before[k] for k in ("device","inode","bytes","mode","uid","gid","nlink","mtimeNS"))
source_fd=os.open(source_path,os.O_RDONLY|os.O_NOFOLLOW)
try:
 source_stat=os.fstat(source_fd)
 assert (source_stat.st_dev,source_stat.st_ino,source_stat.st_size,stat.S_IMODE(source_stat.st_mode),source_stat.st_uid,source_stat.st_gid,source_stat.st_nlink,source_stat.st_mtime_ns)==source_identity
 source_raw=b""
 while len(source_raw)<PLAN["sourceBytes"]+1:
  chunk=os.read(source_fd,min(65536,PLAN["sourceBytes"]+1-len(source_raw)))
  if not chunk:break
  source_raw+=chunk
 source_stat=os.fstat(source_fd)
 assert (source_stat.st_dev,source_stat.st_ino,source_stat.st_size,stat.S_IMODE(source_stat.st_mode),source_stat.st_uid,source_stat.st_gid,source_stat.st_nlink,source_stat.st_mtime_ns)==source_identity
finally:os.close(source_fd)
assert len(source_raw)==PLAN["sourceBytes"]==35865 and hashlib.sha256(source_raw).hexdigest()==PLAN["sourceSHA256"]
assert leaf(source_path,PLAN["sourceSHA256"],PLAN["sourceBytes"])==source_before
SOURCE=source_raw.decode("utf-8","strict")
ev.mkdir(mode=0o700);procs=[];handles=[]
def used():return sum(p.stat().st_size for p in ev.iterdir() if p.is_file())
def save(name,b,terminal=False,physical=False):
 limit=CAP if physical else (CAP-32*1024 if terminal else CAP-RESERVE)
 if terminal:assert len(b)<=16*1024
 if physical:assert len(b)<=32*1024
 assert used()+len(b)<=limit,"Original GCP metadata cap"
 with (ev/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return hashlib.sha256(b).hexdigest()
def persist(name,obj,terminal=False,physical=False):
 return save(name,(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode(),terminal,physical)
def remaining(cap=1,work=False):
 r=(active if work else end)-time.time();assert r>0,"Original phase deadline exhausted";return min(cap,r)
def stop_local(p):
 for sig,seconds in ((signal.SIGTERM,1),(signal.SIGKILL,.5)):
  if p.poll() is not None:break
  try:os.killpg(p.pid,sig)
  except ProcessLookupError:pass
  try:p.wait(timeout=max(.01,min(seconds,end-time.time())))
  except subprocess.TimeoutExpired:pass

def footprint():
 parent=os.lstat(ev.parent)
 assert stat.S_ISDIR(parent.st_mode) and not ev.parent.is_symlink() and (parent.st_uid,parent.st_gid,stat.S_IMODE(parent.st_mode))==(999,1003,0o2700)
 assert list(ev.parent.iterdir())==[ev]
 total=parent.st_blocks*512+ev.stat().st_blocks*512
 for p in ev.iterdir():
  s=os.lstat(p)
  assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and s.st_uid==999 and s.st_gid==1003
  total+=s.st_blocks*512
 return total
def census(pids,groups):
 rows=[]
 for name in os.listdir("/proc"):
  if not name.isdigit():continue
  try:
   s=Path("/proc",name,"stat").read_text();tail=s.rsplit(")",1)[1].split();pid=int(name);pg=int(tail[2])
   if pid in pids or pg in groups:
    rss=int(Path("/proc",name,"statm").read_text().split()[1])*os.sysconf("SC_PAGE_SIZE")
    rows.append({"pid":pid,"ppid":int(tail[1]),"pgid":pg,"birthTicks":int(tail[19]),"rssBytes":rss})
  except (FileNotFoundError,ProcessLookupError):continue
 return rows
def limit_child():
 resource.setrlimit(resource.RLIMIT_FSIZE,(PLAN["signedMaximumBytes"],PLAN["signedMaximumBytes"]))
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def graph_from_source(text):
 lines=text.splitlines();prefix="native.workflow(native.plist(";suffix="), exact: true)"
 assert lines[0].startswith(prefix) and lines[0].endswith(suffix)
 header=plistlib.loads(json.loads(lines[0][len(prefix):-len(suffix)]).encode())
 actions=[];dec=json.JSONDecoder()
 for line in lines[1:]:
  assert line.startswith("native.action(")
  item=line[len("native.action("):];identifier,n=dec.raw_decode(item)
  rest=item[n:];prefix2=", parameters: native.plist(";suffix2="))"
  assert rest.startswith(prefix2) and rest.endswith(suffix2)
  parameters=plistlib.loads(json.loads(rest[len(prefix2):-len(suffix2)]).encode())
  actions.append({"WFWorkflowActionIdentifier":identifier,"WFWorkflowActionParameters":parameters})
 assert len(actions)==41 and "WFWorkflowActions" not in header
 header["WFWorkflowActions"]=actions;return header
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
save("ADMISSION.actual.json",(json.dumps(ad,sort_keys=True,indent=2)+"\n").encode())
save("EXECUTED.py",ACTUAL_SOURCE)
save("SOURCE-CONTRACT.json",CONTRACT.encode())
save("PHYSICAL.py",PHYSICAL.encode())
for kind in ("result","physical","provider"):save("COMPILE-"+kind.upper()+".raw.json",COMPILE[kind+"Raw"].encode())
persist("COMPILER-BEFORE.json",compiler_before)
persist("SOURCE-BEFORE.json",source_before)
persist("UNSIGNED-BEFORE.json",unsigned_before)
# Read the original unsigned bytes without modifying/recompiling them.
unsigned_raw=unsigned_path.read_bytes()
assert len(unsigned_raw)==unsigned_before["bytes"] and hashlib.sha256(unsigned_raw).hexdigest()==unsigned_before["sha256"]
expected_graph=graph_from_source(SOURCE);actual_graph=plistlib.loads(unsigned_raw)
assert actual_graph==expected_graph and hashlib.sha256(canonical(actual_graph)).hexdigest()==compile_graph["compiledGraphSHA256"]
assert len(actual_graph["WFWorkflowActions"])==41 and actual_graph["WFWorkflowName"]==PLAN["shortcutName"]
assert leaf(unsigned_path,unsigned_before["sha256"],PLAN["unsignedMaximumBytes"])==unsigned_before
assert footprint()<CAP-PLAN["signedMaximumBytes"]-PLAN["manifestMaximumBytes"]-PLAN["logMaximumBytes"]-512*1024
result={"schema":"NotebookP69SignResult.v1","outcome":"FAILED","at":now(),"controllerPID":os.getpid(),"controllerPGID":os.getpgrp(),"sourceSHA256":PLAN["sourceSHA256"],"compilerSourceSHA":PLAN["compilerSourceSHA"],"compilerBinarySHA256":PLAN["compilerBinarySHA256"],"signDispatched":False,"automaticRetry":False,"automaticSuccessor":False,"signCalls":0,"compileCalls":0,"MacCalls":0,"NotesCalls":0,"compilePredecessor":{"resultSHA256":COMPILE["resultSHA256"],"physicalSHA256":COMPILE["physicalSHA256"],"providerSHA256":COMPILE["providerSHA256"],"providerJobID":compile_job},"inputsPreserved":False,"logCaptureComplete":False}
p=None;checks=[];physical={};physical_sha=None;output=ev/PLAN["signedFilename"];manifest_path=ev/PLAN["manifestFilename"];maxrss=0;logged=0
print(json.dumps({"phase":"P69_SIGN_PROVIDER_ENTRY","at":now(),"pid":os.getpid(),"pgid":os.getpgrp(),"deadlineUTC":ad["absoluteDeadlineUTC"],"evidence":str(ev)}),flush=True)
try:
 argv=[str(compiler),"sign",str(unsigned_path),"--output="+str(output),"--source-file="+str(source_path),"--compiler-sha="+PLAN["compilerSourceSHA"],"--manifest-out="+str(manifest_path),"--hubsign","--share=anyone","--no-ansi"]
 assert all(len(a.encode("utf-8"))<131072 for a in argv),"Signer argument exceeds Linux single-argument bound"
 assert not os.path.lexists(output) and not os.path.lexists(manifest_path) and active-time.time()>32
 assert leaf(unsigned_path,unsigned_before["sha256"],PLAN["unsignedMaximumBytes"])==unsigned_before and leaf(source_path,PLAN["sourceSHA256"])==source_before and leaf(compiler,PLAN["compilerBinarySHA256"],PLAN["compilerBytes"])==compiler_before
 persist("SIGN-INTENT.json",{"at":now(),"argv":argv,"oneInvocation":True,"sourceBefore":source_before,"unsignedBefore":unsigned_before,"compilerBefore":compiler_before,"compilePredecessor":result["compilePredecessor"]})
 remaining(work=True)
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=limit_child)
 procs.append(p);result.update(signDispatched=True,signCalls=1)
 persist("SIGN-PROCESS.json",{"at":now(),"pid":p.pid,"pgid":p.pid,"identity":census({p.pid},{p.pid})})
 print(json.dumps({"phase":"P69_SIGN_CHILD_ENTRY","at":now(),"pid":p.pid,"pgid":p.pid}),flush=True)
 for name in ("SIGN-STDOUT.log","SIGN-STDERR.log"):handles.append((ev/name).open("xb",buffering=0))
 for pipe in (p.stdout,p.stderr):os.set_blocking(pipe.fileno(),False)
 streams={p.stdout.fileno():handles[0],p.stderr.fileno():handles[1]};logged=0;command_end=min(active-2,time.time()+PLAN["commandMaximumSeconds"])
 while streams or p.poll() is None:
  allowance=min(remaining(.1,work=True),command_end-time.time());assert allowance>0,"Sign deadline exhausted"
  assert shutil.disk_usage(ev.parent).free>=PLAN["operatingDiskReserveBytes"]+ad["peerAdditionalBudgetBytes"]
  assert memavailable()>=PLAN["operatingRAMReserveBytes"]+ad["peerAdditionalRAMBytes"]
  owned=census({os.getpid(),p.pid},{p.pid});rss=sum(x["rssBytes"] for x in owned);maxrss=max(maxrss,rss)
  assert rss<=PLAN["ownRAMBytes"],"Own RSS cap"
  assert footprint()<=CAP-RESERVE,"Aggregate NEW cap"
  rd,_,_=select.select(list(streams),[],[],allowance)
  for fd in rd:
   b=os.read(fd,16384)
   if b:
    logged+=len(b);assert logged<=PLAN["logMaximumBytes"],"Complete log cap"
    streams[fd].write(b)
   else:del streams[fd]
 result["logCaptureComplete"]=True
 assert p.returncode==0,"Signer did not return natural zero"
 for h in handles:h.flush();os.fsync(h.fileno());h.close()
 handles=[]
 signed=leaf(output,maximum=PLAN["signedMaximumBytes"]);manifest_row=leaf(manifest_path,maximum=PLAN["manifestMaximumBytes"])
 assert signed["uid"]==manifest_row["uid"]==999 and signed["gid"]==manifest_row["gid"]==1003 and signed["bytes"]>4
 raw=output.read_bytes();manifest_raw=manifest_path.read_bytes()
 assert len(raw)==signed["bytes"] and hashlib.sha256(raw).hexdigest()==signed["sha256"] and raw[:4]==b"AEA1"
 assert len(manifest_raw)==manifest_row["bytes"] and hashlib.sha256(manifest_raw).hexdigest()==manifest_row["sha256"]
 manifest=json.loads(manifest_raw)
 expected_fields={"schemaVersion":"1.4","compilerCommitSha":PLAN["compilerSourceSHA"],"signingMethod":"HUBSIGN_REMOTE_SERVICE","serviceName":"Shortcuty Sign","shortcutName":PLAN["shortcutName"],"sourceFile":source_path.name,"sourceSha256":PLAN["sourceSHA256"],"unsignedFile":unsigned_path.name,"unsignedPlistSha256":unsigned_before["sha256"],"unsignedByteSize":unsigned_before["bytes"],"nativeActionCount":41,"signedFile":output.name,"signedArtifactSha256":signed["sha256"],"signedByteSize":signed["bytes"],"headerMagic":"AEA1","verificationTier":"AEA1_HEADER_PASS"}
 assert manifest==expected_fields,"Exact signing manifest differs"
 source_after=leaf(source_path,PLAN["sourceSHA256"]);compiler_after=leaf(compiler,PLAN["compilerBinarySHA256"],PLAN["compilerBytes"]);unsigned_after=leaf(unsigned_path,unsigned_before["sha256"],PLAN["unsignedMaximumBytes"])
 assert source_after==source_before and compiler_after==compiler_before and unsigned_after==unsigned_before
 persist("SOURCE-AFTER.json",source_after);persist("COMPILER-AFTER.json",compiler_after);persist("UNSIGNED-AFTER.json",unsigned_after)
 save("SIGNED.base64.json",(json.dumps({"bytes":len(raw),"sha256":signed["sha256"],"base64":base64.b64encode(raw).decode()},sort_keys=True)+"\n").encode())
 logs=[leaf(ev/name,maximum=PLAN["logMaximumBytes"]) for name in ("SIGN-STDOUT.log","SIGN-STDERR.log")]
 assert sum(x["bytes"] for x in logs)==logged<=PLAN["logMaximumBytes"]
 remaining(work=True)
 assert leaf(output,signed["sha256"],PLAN["signedMaximumBytes"])==signed and leaf(manifest_path,manifest_row["sha256"],PLAN["manifestMaximumBytes"])==manifest_row
 result.update(outcome="SIGNED_EXACT_UNSIGNED_AND_MANIFEST_VALIDATED",signed=signed,manifestFile=manifest_row,signingManifest=manifest,sourceBefore=source_before,sourceAfter=source_after,unsignedBefore=unsigned_before,unsignedAfter=unsigned_after,compilerBefore=compiler_before,compilerAfter=compiler_after,inputsPreserved=True,logs=logs,verificationTier="AEA1_HEADER_PASS",nativeImportAccepted=False,nativeRunAccepted=False,notebookAcceptance=False)
except BaseException as exc:
 result["error"]=type(exc).__name__+": "+str(exc)[:2000]
finally:
 if p is not None and p.poll() is None:stop_local(p)
 for h in handles:
  try:h.flush();os.fsync(h.fileno())
  except BaseException as exc:result["logPersistenceError"]=type(exc).__name__+": "+str(exc)[:1000]
  finally:h.close()
 result.update(at=now(),signerExitCode=p.poll() if p is not None else None,maximumObservedOwnRSSBytes=maxrss,observedLogBytes=logged)
 try:persist("RESULT.json",result,terminal=True)
 except BaseException as exc:result["persistenceError"]=type(exc).__name__+": "+str(exc)[:1000]
# Actual failed signing still reaches the retained independent physical pattern.
cp=None
try:
 assert p is None or p.poll() is not None
 req={"knownPIDs":[p.pid] if p else [],"knownPGIDs":[p.pid] if p else [],"deadlineEpoch":end-2}
 allowance=end-time.time()-3;assert allowance>2
 cp=subprocess.Popen(["/usr/bin/python3",str(ev/"PHYSICAL.py"),json.dumps(req)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);procs.append(cp)
 try:a,b=cp.communicate(timeout=allowance)
 except BaseException:stop_local(cp);raise
 assert len(a)<=16384 and len(b)<=4096 and cp.returncode==0
 physical=json.loads(a);assert physical["outcome"]=="FULL_SIGNER_GROUP_RETURN"
 physical["observerPID"]=cp.pid;physical["observerPGID"]=cp.pid;physical["observerExitCode"]=cp.returncode
except BaseException as exc:physical.update(outcome="HANDOFF_REQUIRED",error=type(exc).__name__+": "+str(exc)[:2000])
known={x.pid for x in procs}
try:
 for i in range(2):
  assert remaining(1)>.6
  checks.append({"at":now(),"remaining":census(known,known)})
  if i==0:time.sleep(.5)
except BaseException as exc:checks.append({"error":type(exc).__name__+": "+str(exc)[:1000]})
full=physical.get("outcome")=="FULL_SIGNER_GROUP_RETURN" and cp is not None and cp.returncode==0 and len(checks)==2 and all("error" not in x and not x["remaining"] for x in checks) and time.time()<=end
aggregate={"at":now(),"outcome":"FULL_RECORDED_CHILD_RETURN" if full else "HANDOFF_REQUIRED","independent":physical,"outerChecks":checks,"providerNaturalTerminalRequired":True,"futureAllocationReturnedOnlyAfterProvider":True,"retainedBytesNotFreed":True,"withinWholeDeadline":time.time()<=end}
try:
 aggregate["allocatedBytes"]=footprint();assert aggregate["allocatedBytes"]+32768<=CAP
 physical_sha=persist("PHYSICAL-CLOSURE.json",aggregate,physical=True)
 assert footprint()<=CAP
except BaseException as exc:full=False;physical_sha=None;aggregate.update(outcome="HANDOFF_REQUIRED",persistenceError=type(exc).__name__+": "+str(exc)[:1000])
success=full and result["outcome"]=="SIGNED_EXACT_UNSIGNED_AND_MANIFEST_VALIDATED" and "persistenceError" not in result and p is not None and p.returncode==0
print(json.dumps({"phase":"P69_SIGN_TERMINAL","outcome":"PASS" if success else "FAILED_OR_HANDOFF_REQUIRED","evidence":str(ev),"result":result,"physical":aggregate,"physicalSHA256":physical_sha,"noAutomaticSuccessor":True}),flush=True)
sys.exit(0 if success else 1)
