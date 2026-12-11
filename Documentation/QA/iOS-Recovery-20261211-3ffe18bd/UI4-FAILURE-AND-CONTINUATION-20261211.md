# UI4 attempt01 failure and narrow continuation02

## Actual result

UI4 attempt01 ran once under admission0e966906cf1dcd6ab6154f4703064471d3367c13101221397d09f3ebcdab47b0. Provider job job_e6e6b3f676a7 started03:14:02Z and its wrapper exited0 after117.6 seconds. The actual UI phase RESULT is FAILED: provider exit0 is controller completion, not application acceptance.

The newly owned iPhone18Pro/iOS27.0 device43964F76-ABD8-4318-A137-E47DE085AC63 was created and bootstatus passed in48.79 seconds. The next original command was:

```text
/usr/bin/xcrun simctl spawn 43964F76-ABD8-4318-A137-E47DE085AC63 defaults write -g AppleLanguages -array en
```

It hit its unchanged30-second limit,03:15:04.421792Z through03:15:35.582481Z. The existing controller sent SIGTERM only to its owned command group42918, observed exit143 and preserved stopReason TIMEOUT. The last command observation was unavailable because its observation deadline was exhausted; that remains null, not zero. The command's own52-byte raw output is only “Child process terminated with signal15: Terminated”. No lower-level cause is established by that message.

System locale configuration, appearance setup and the xcodebuild UI test command were never reached. Zero test bodies ran; no ui-RUN.json or test xcresult exists. The original30-second failure, source and receipt bytes remain unchanged.

## Physical closure and custody

Device shutdown exited0 at03:15:53Z; controller/wrapper ended03:15:59Z. External observations03:18:02/08 confirmed all9 recorded PIDs and8 process groups absent with ESRCH, both locks free, and the exact device Shutdown twice. Source710 and original app products remained exact.

RESULT SHA8fc9c77ab507d1f025e8ee8bb87ad744c4b9b5a38f6ca7550c327d78ff14af79; PHYSICAL-CLOSURE SHAb153cd99ed12c919257ab359b7ea804a0ac10843542ac2d4fb3fc3083a75125a. Root accepted closure and returned only the future2GiB/3GiB allocation. Retained device data1,271,140,352B and logs114,688B remain charged; no erase or cleanup occurred.

The complete top-level receipt/log/source mirror plus two retained preference snapshots is /mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/ios-ui-four-01:34 files/151,162B, manifest919843d6f8059642635ead734e99a569c76167de99ab588574a74dfa8ec6984f. The separate provider, read-only device and late-creator receipts are retained alongside it. Original and preserved BFT Products remain on Mac1.

## Observed language and original case requirements

The first post-timeout Shutdown preference read found AppleLanguages=[en-FR], AppleLocale=en_FR in .GlobalPreferences.plist,338B, SHA127cdd0807b23205236cade9446025b607365e587b28d4972615ca19f1b2de2c. Its03:15:50 modification follows the timeout. There is no pre-write snapshot, so this is neither proof of exact [en]/en_US setup nor proof that the failed command had no effect.

The two settings tests explicitly launch Notebook with en/en_US or he/he_IL. The mixed-note test explicitly launches he/he_IL and uses a fresh UUID library/debug file. The Shortcuts test launches Notebook en/en_US but activates the external system Shortcuts app without locale arguments; its English system controls make an English global context necessary.

en-FR is an observed English language-family value. The candidate retains the actual regional value and checks English family before and after boot. It does not relabel it en_US. Existing Xcode27 help ed511aba4f5afe11e8d10941f1b66616156ff8127d32f1d2ffbe624328540196 explicitly documents -testLanguage and -testRegion. The candidate supplies -testLanguage en -testRegion US through the supported XCTest invocation rather than repeating the timed-out direct defaults writes.

Those flags alone do not prove how every external app is configured or the precedence over explicit per-app launch arguments. Original Hebrew labels, English Shortcuts controls and every other case assertion stay intact; actual case results must establish runtime behavior.

## Explicitly reconciled device reuse

The separate03:25 read-only observation624b813c56f8bf41df9336ef39105e3fb3bfbd4e887a46c9c6af8b1604f4384e examined227 container metadata files with0 errors and0 Notebook/test-runner matches. No user Bundle/Application root, Notebook bundle or Notebook data was found. Original ownership5b09647e and the closed attempt prove creation under this owner with0 tests/no Xcode dispatch.

The candidate reuses only that exact previously booted, never-Notebook-installed and never-tested device. It is not described as never-booted or pristine. It binds the original attempt's hashes, requires current Shutdown, available matching runtime/type/name, fresh root reuse admission and no Notebook installation/data, and keeps the tests' original fresh UUID fixtures. It performs no new create or erase. A failed qualification stops without booting or installing. The current device.plist runtime and deviceType must equal the plan, and the preference hash is calculated from the exact byte buffer parsed into that observation.

The device is already Shutdown, so a boot is still necessary for any future execution; that future boot receives the same original240-second bound. No previous successful test or content write is repeated.

## Candidate changes and limits

ui4_continuation.py and PLAN.ui.continuation02.prepared.json are GCP-only preparation for a fresh ios-ui-four-02 evidence namespace. The original ui_recovery.py12c37f84, planf903c0e2, observer6b57d12a, frozen product and all three test source files are untouched.

Changes are restricted to receipt-bound owned-device reuse, read-only English-family/installation checks before and after boot, removal of the two direct defaults setup commands, and the two supported XCTest language/region arguments. Four selectors, their source bodies/assertions, serial execution, exact4-pass/0-fail/0-skip requirement, original1500/1080/240/60 phase bounds,240/300 per-test bounds, resource forecasts, margins and global guards are retained. No new helper test or native probe was run.

The separate late Cherri creator claim was not included in original peer accounting and was disclosed after dispatch. At the emergency inspection this UI phase had already ended; no matching creator process was observed then. Actual foreign entry and causation remain unproven. LATE-CREATOR-CLAIM.json841afe6536efaad4de67b2f307b312cb0d5d7b79ec840bfe731f87e4e3bd5f9e preserves that limitation separately.

No candidate boot, language write, install, test retry or Mac staging is authorized by this document. Root reviews the one candidate and joins fresh actual peers before any further native phase.

## Final independent source review and invocation

The independent /root/native_quality review is PASS AS PREPARATION for controller b5b7bc5ca65b0b634f5134a7bcc6ad31b18c8961e8ffa1af0d7156ebe7aa2299, plan 179d92a3ea9afbfe17c6c4d9eafd29c9286ac6216952b0784a45e19da83ae035, and diff e5415d6bd125b3c7592e8106c7f2be9fe286cf749cf1920186ffe303722834fd. The review resolved only the runtime/type binding and exact parsed-byte hash findings. It performed no tests or Mac commands. REVIEW.ui.continuation02.json records the scope and remaining admission/runtime qualifications.

After separate root staging and native admission, the controller has no script arguments. Its cwd is /Users/m1/builds/notebook-sync-quality-d2f85ca0/source. The future stage is /Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-qa-source-v3-ui02 and contains only ui4_continuation.py, PLAN.ui.continuation02.prepared.json, unchanged finite_observer.py and unchanged PLAN.bft.prepared.json. The existing finite launch wrapper must retain actual provider, controller and closure receipts in ios-ui-four-02. The inner normal-user Aqua invocation is:

```text
/bin/launchctl asuser 501 /usr/bin/sudo -n -u m1 /usr/bin/env PYTHONDONTWRITEBYTECODE=1 DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer /usr/bin/python3 /Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-qa-source-v3-ui02/ui4_continuation.py
```

No Mac staging, boot, install or native retry occurred while preparing or reviewing this candidate.
