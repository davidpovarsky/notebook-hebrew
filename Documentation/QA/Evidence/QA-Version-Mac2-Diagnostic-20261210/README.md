# Mac2 local QA version diagnostic preparation

This is a prepared, unexecuted adaptation of the exact c9750284 version helper. It uses the already verified Mac2 original QA app as its source and writes only a new qa-team-signature-mac2-02 copy. Root owns fresh resource admission, the existing signing environment and actual execution; notes_sync owns any later native GUI acceptance.

The focused diff changes only the hostname, source and output paths, and Mac1-only copy01 inventory assertions/receipt fields. The local original source inventory is retained before signing, recorded again after signing and required to remain identical. This helper makes no claim about Mac1 copies.

All original helper functions are AST-identical. The five original Info.plist hashes, derived build2026121001, marketing version1.5.2, QA bundle identifier, original keychain/identity mechanism, signature, entitlements and App Intents metadata checks remain. The new plan reserves192MiB new disk and256MiB RSS for a finite250second outer phase; this preparation does not admit or execute that phase.

Python syntax compilation and the exact focused diff were checked on GCP only. No Mac file was staged, no signing or app launch occurred, and the version-selection hypothesis has no native success claim.
