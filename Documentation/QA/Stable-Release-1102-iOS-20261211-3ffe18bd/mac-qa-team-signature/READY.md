# Original Mac QA team-copy signing for 1102

Prepared source only. No Mac call, signing operation, app launch or registration change occurred.

Use chosen product `57f8ff693807700e6dc9f177a845c5f1ebc38a91`, version1.5.2/build2026121102 and source710 manifest731751dd. The actual app path, members, inventory hashes, build result and physical closure are deliberately null until the current original Mac build supplies them.

## Exact producer

`sign-qa-copy.prepared.py` is original signer811cb7 with exactly six bindings: fresh root/output paths, an explicitly unbound SRC, source57f8, input build assertion1102 and result version1102. The five original functions and all signing/verification logic are unchanged. The full delta and inverse proof are retained.

**There is no version rewrite.** Original Info.plist operations change only the existing QA display-name keys; all other final main Info.plist values must equal the input. The source app remains unchanged. Actual input versions for the main app and four extensions come from the new build receipt; no0702/1001 Info.plist hash or member-count assumption is imported.

Original plan d40eb1a4 is resource provenance only. It belonged to a later0702→1001 diagnostic using helper546dc. That helper and its version-edit behavior are not used. Original811 PASS753fc and physical97acf are historical workflow evidence, not1102 qualification.

## Bounds and entry

Preserve:

- Original signing-loop check:180 seconds.
- Original execution envelope:210 seconds; whole operation250 seconds.
- Additional disk192MiB and RAM.25GiB.
- Literal original free-disk floor **8GiB+192MiB =8,791,261,184 bytes**.
- Original pressure<4 and free-memory percentage≥28.
- Existing normal m1/UID501 Aqua identity, teamNA6HPWARQ2 and authorized Apple Distribution identity from APPLE_CODESIGN_SHA1.
- Original keychain path; no credential, keychain, profile, account or trust change.

Root joins all actual peers and any higher current OS reserves. The original literal disk floor cannot be replaced with a lower generic reserve. The helper reports peak RSS; current aggregate capacity and the outer210/250 envelope remain the execution owner's responsibility. This packet introduces no new wrapper or runtime admission.

Before dispatch, bind only the actual qualified build path to SRC as an absolute pathlib.Path. Verify its source57f8/710, actual app inventory and build/physical receipts, then seal the actual controller hash and actual plan/admission. Preserve lexical absence of output app, START and RESULT, and no conflicting writer or same-bundle GUI phase. The original1001 copy and all its state remain untouched.

Future output is:

`/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/mac-qa-team-signature-01/Notebook.app`

The actual controller is staged separately at:

`/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/control-mac-qa-sign-01/sign-qa-copy.actual.py`

Under the existing admitted route, the command uses normal501/Aqua, sources the existing signing environment, and invokes that actual file once. Existing subprocess/codesign bounds and targeted closure are unchanged. Do not run the unbound prepared file. There is no automatic retry, app launch, source build or native successor.

## Required real result

Require PASS, all actual team identities and strict bundle signatures, unchanged entitlements and App Intents metadata, unchanged input inventory, full output inventory, and independent physical closure of the controller and every recorded own process/group. Preserve every failure/partial output; process completion alone is not QA acceptance.

This establishes only the team's signed local QA copy. Native application behavior, Shortcuts routing, ACK/outbox, App Groups, physical devices and TestFlight remain separate acceptance.
