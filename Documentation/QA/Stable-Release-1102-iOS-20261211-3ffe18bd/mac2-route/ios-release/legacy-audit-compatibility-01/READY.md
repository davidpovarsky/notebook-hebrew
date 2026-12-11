# Private release-root audit compatibility

This is an explicitly new QA compatibility copy of the retained 2,036-byte audit587b. Its only executable change replaces the historical release-root literal with the exact owned Mac2 candidate-source-03/ios-release path. The original helper, original plan and exact inverse proof are retained here. Frozen product57f8 tooling, caller arguments, localization checks, output schema and publication controller are unchanged.

The original validate_and_upload.py invokes this helper and then reads the receipt from NOTEBOOK_RELEASE_ROOT. The corrected copy now writes to that same private root. PLAN.publication.original.prepared.json changes only the expected helper SHA. No controller contains a literal587b assertion; it reads this expected hash from the plan.

Stage the exact corrected file as ios-release/audit_app_bundle.py only under a later file-staging grant, with actual owner/hash readback. This source fix grants no Archive, signing, upload or native test. Actual private helper custody and remaining IPA, audit and callback receipts remain unbound.
