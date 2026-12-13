# Original complete app preparation

The existing Fastlane app archive did not prepare the new full20 Hanlin SDK or
the original UnifiedDocuments submodule. The new entry uses the unchanged
installer and its exact original native_artifacts.py sidecar. Both are verified
before use. Explicit SDK roots follow the Swift manifests and are checked
read-only against the complete committed app lock; default input is installed
through the original route. Existing different or modified default document
source is preserved and rejected. Python 3.12 is selected in the existing CI
workflow; signing, archive versions and upload implementation are unchanged.

Validation: Python and YAML syntax; original and candidate Fastfile Ruby syntax
on Mac1; actual original sidecar import; original read-only SDK13dc/union10
rejection against the full20 app lock. The first check did not reach profile
validation because this sparse workspace had not materialized the already
committed installer. Its original failure is retained separately, followed by
the actual profile rejection after exact Git-object materialization.
Daniel independently reviewed the corrected source.

No release workflow, Fastlane execution, cold full20 installation, Apple app
compilation or Native test was run by these checks. The stale native-catalog
blocker remains separate. SDK producer8b23 run49136308144 attempt2 was requested
only after a new hosted Apple job actually obtained a runner; it is not qualified
by the preparation checks recorded here.
