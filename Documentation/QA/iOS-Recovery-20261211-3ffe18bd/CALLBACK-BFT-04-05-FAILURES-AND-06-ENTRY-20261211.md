# Callback BFT: preserved compiler failures and actual BFT06 entry

This checkpoint is current as of 2026-12-11 07:37:04 UTC. BFT06 is actually compiling. No callback runtime pass is claimed. The original two native cases require a qualified NotebookKitTests product and a separate fresh native admission. The accepted application UI run remains 4/4 PASS and was not rerun.

## Actual failure history

BFT04 used c220bde4c2043c4e8a34d4f7d34c50f958bbbd9f. Xcode exited65: TestRun.watching called FileWatcher.whenWatching, which exists only in the production macOS branch. RESULT9fab0a9b47065ac91f056224009349a912c4717ea20e8f21af2a2efe88f50633 records zero callback runtime cases. Physical closure2b37f4394be12639b010108db12222a8e9787c0fe590eda9f293628b61d42e9b observed9 known PIDs/46 PGs absent twice, free locks and a finished lease.

Root reviewed the production FileWatcher: macOS FSEvents startup is asynchronous and exposes whenWatching; iOS registers NSFilePresenters synchronously in init. Commit65203cfe2a664382a56fc1b03234ad08fc0a60d4 adds only three lines around the existing TestRun.watching callback body, retaining the API, callers, original Mac body and Objective-C support.

BFT05 then exited65 because FileAttributeTests.swift18/32 used URLResourceValues.tagNames, unavailable on iOS. RESULTcf10d7c10161d22269b077d9958d4d3379e6f9a249110871f8735db494e63368 records zero callback runtime cases. Physical closure42550f834829d3c0282fea784ad390d1a041c24937ed7776969940e174cfb5ef observed8 known PIDs/46 PGs absent twice, free locks and a finished65 lease. Full logs, diagnoses and terminal receipts for both failures are retained with this checkpoint; no output cleanup occurred.

Root independently reviewed FileAttributeTests. Commitedb2179257b477514e4be40f0aa945084aa71105 adds only five lines: macOS conditionals around Finder-tag setup and Finder-tag assertion, plus an explanatory comment. POSIX setxattr/getxattr and all save, todo completion and link rewrite assertions remain active on iOS. No mixed suite was excluded wholesale.

## Explicit source equivalence

SOURCE-edb21792.json has SHA2560dfd6554ec49fcb6369f438e80452361f8e3ebf3164e4295230df917a83781a2 and710 inputs. All605 inputs outside NotebookKit Tests remain byte/mode identical to frozenf0b1de974750e5430bdfc747a3568e60aaba4f57. The53 changed test inputs retain every original1181 method name and original assertion. The callback file is unchanged at SHA2564f0350c9e15055f92d35a1c5ff5b8902af7e3fd6dc01eecc87dc2c195a3a3c13. This new test-source identity does not relabel the full source as f0. Release production source remains independently immutable.

## BFT06 dispatch and resource qualification

The stage is /Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-callback-source-v7-edb21792-06; evidence is its sibling ios-callback-bft-06. Exact source, controller, observer, prepared/phase plans and launcher identities are in the included Source-and-Binding and admission receipts. The observer changes only the source literal; its equality guard and original limits remain intact.

Actual admissionc3fc9f67b150ab94bf61913f93fd4fbc5423e138827fc944616494d583d69fcb was created07:34:11.019931Z with deadline08:04:11.019931Z. The earlier unentered07:30:04 admission1455a393 was preserved. Fresh actual fit was disk10,824,785,920B, RAM47% of16GiB rounded estimate, pressure1. The join includes Apple128MiB NEW/1GiB RAM and metadata128MiB NEW/.5GiB RAM, own3GiB NEW/3GiB RAM and original OS1GiB/1GiB.

Sentinel Mac1 was offline. Root authorized the existing strict GCP-to-scaleway-mac SSH path; no trust/key/service changes or foreign restarts occurred. The original finite launcher still invokes normal m1 Aqua. There is no Sentinel job ID for BFT05/06. BFT06 actual transport9186/PG9186, launcher9187, wrapper9188/PG9188, controller9189, managed9260/PG9260 and Xcode9268 were observed. The managed build entered07:34:14.329843Z, using actual job key79512a1e4d83dcd7462ea639 and shared package e4c21eb7ee12213e52f381db. Four immutable pins were requalified; only eight owned source trees were copied and the shared repositories remained unchanged.

The original generic iOS Simulator destination, both architectures, jobs2,1500 command/1800 whole/180 closure bounds remain. No compiled-cache hit, aggregate simulator RAM hard cap or automatic native successor is claimed. External physical closure remains pending at this checkpoint.

## Independent native source review

Received from native_quality agent-af45d770115c4c7ab4c437f1f53aaf42: source GO for current v7 controller9ca7/prepared e83c/native7fad/observer8bfd/launcher818d. No test-iterations, retry-on-failure, run-until-failure or repetition flag exists. The valid maximum-concurrent-test-simulator-destinations1 is a concurrency limit. Native runs once, serial, with the two original exact selectors. Source and manifest bindings are coherent. Actual BFT PASS, descriptor/product custody and external physical closure remain required. This review made no edits, tests or Mac calls.

## Evidence byte preservation

Raw compiler logs and raw unified diffs retain their original whitespace and SHA256 identities. The source/configuration/Markdown whitespace check excludes only those .log/.diff data artifacts; no product or runtime assertion is changed by that publication check.
