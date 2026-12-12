# Exact read-only reconciliation of the failed folder attempt

The original create-folder attempt is retained as UNCERTAIN_DO_NOT_RETRY_WRITE. Its native call returned parser error -2741 at characters5343:5349. Those characters are exactly the local loop variable `offset`; its only other occurrence is the corresponding argument lookup.

## Correction

The separate corrected script replaces only the two whole-word local identifiers with `attachmentIndex`. Every other byte is unchanged. Original06bb is7,707bytes; corrected a429660e is7,725bytes. The original30 staged files, producer8d12 and manifest4e26 stay unchanged.

## One read

After a fresh unchanged public nonprompting permission check in the same no-H Aqua501 caller, the only Notes command is the fixed `inspect-folder` argv in PLAN.folder-reconcile.json. It selects the D7-qualified explicit account and exact new UUID folder. The actual call also compiles the corrected source, so no separate osacompile operation is needed.

The result records zero, one, ambiguous or unknown from exact native output. It reads no note body or attachment content. Low-level AppleEvent count is not instrumented. No create/write, original producer invocation, automatic retry, adoption or successor is authorized.

The five original canonical journal files remain byte-identical with complete membership before and after. A result of NOT_FOUND does not remove, reset or supersede the old intent. Any future corrective write needs its own explicit receipt contract and authority.

## Finite execution

This reuses the reviewed direct provider, private-group inventory, protected-data snapshot, automatic independent physical closure and API custody pattern from25e. All eleven outer helpers are byte-exact. The bound source with the unadmitted example is125821bytes under the unchanged131,072-byte cap. Original120/100/20seconds,.25GiB RAM/32MiB NEW and OS/ordinary/live-peer floors remain. No GCP filesystem operation is present.

Load the nine files pinned by DIRECT-DISPATCH.js and call `bindDirectFolderReconciliation(files, freshAdmission)` only under a separate Root read-only grant. ADMISSION.folder-reconcile.example.json remains false/unadmitted. Apple is the sole runtime operator.

## Preserved failed predecessor

Commit 2d06af4790cba423b95be92c722058ce0e4819ed; invocation 0631eea0c8354fcba8d19afe9c2482ad; canonical path `/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-rich-fixtures-283615b0-6031-4a7d-b555-bb2f9fc22b2c/rich-native-283615b0-6031-4a7d-b555-bb2f9fc22b2c`. The failed operation's resource closure and natural provider0 are not folder acceptance. SOURCE-PROOF.json and the plan pin all raw result/FULL/provider and canonical journal hashes.
