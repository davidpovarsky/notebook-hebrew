#!/usr/bin/env bash
# Sole Apple owner. Only the seven new recovery boundaries and affected SwiftUI.
set -euo pipefail
if [[ $# -ne 2 || ! "$1" =~ ^[0-9a-f]{40}$ || "$2" != /* ]]; then
    echo "usage: bash validate-creation-recovery-v2.sh <exact-source-sha> <new-absolute-evidence-directory>" >&2
    exit 64
fi
managed_expected_sha="$1"
managed_evidence="$2"
[[ "$(git rev-parse HEAD)" == "$managed_expected_sha" ]]
git diff HEAD --quiet
[[ -z "$(git status --porcelain)" ]]
[[ "$(uname -s)" == "Darwin" ]]
mkdir "$managed_evidence"
managed_target="$(uname -m)-apple-macosx27.0"
xcrun swiftc --version > "$managed_evidence/toolchain.txt"
printf '%s\n' "$managed_target" > "$managed_evidence/target.txt"
managed_core=(
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDocumentClient.swift
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDocumentController.swift
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookWorkspaceOperations.swift
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDraftRecovery.swift
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookWorkspaceController.swift
)
xcrun swiftc -target "$managed_target" -swift-version 6 -parse-as-library \
    "${managed_core[@]}" Experiments/ManagedWorkspace/ManagedNotebookCreationRecoveryProbe.swift \
    -o "$managed_evidence/creation-recovery-probe" \
    > "$managed_evidence/creation-recovery-compile.log" 2>&1
"$managed_evidence/creation-recovery-probe" > "$managed_evidence/creation-recovery-probe.log" 2>&1
# Only SwiftPM's resource-accessor type is stood in. Actual resource lookup,
# iOS app composition and the real Pinkha owner are separate acceptance gates.
cat > "$managed_evidence/ResourceBundleAccessor.swift" <<'SWIFT'
import Foundation
extension Bundle { static var module: Bundle { .main } }
SWIFT
xcrun swiftc -target "$managed_target" -swift-version 5 -typecheck \
    "${managed_core[@]}" \
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDraftStore.swift \
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDraftPersistence.swift \
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDocumentEditor.swift \
    Packages/NotebookKit/Sources/NotebookKit/UI/Theme.swift \
    Packages/NotebookKit/Sources/NotebookKit/UI/ManagedNotebookWorkspaceView.swift \
    "$managed_evidence/ResourceBundleAccessor.swift" \
    > "$managed_evidence/swiftui-typecheck.log" 2>&1
python3 - "$managed_expected_sha" "$managed_evidence" <<'PY'
from pathlib import Path
import hashlib,json,sys
pin,out=sys.argv[1],Path(sys.argv[2])
assert 'PASS managed-creation-recovery 7/7' in (out/'creation-recovery-probe.log').read_text()
receipt={
 'source':pin,'new_creation_recovery_scenarios':7,
 'swiftui_typecheck':'PASS',
 'evidence_kind':'controlled consumer state-machine and Apple SDK typecheck',
 'historical_workspace13_and_durability6':'accepted on frozen9ee; not rerun or claimed retested here',
 'pinkha_required_source':'a1076ca71809806d6f7982ae4ac8cc35ca221416',
 'resource_lookup':'compile-only Bundle.module accessor type stand-in',
 'actual_pinkha_adapter_compile':False,'mounted_app_acceptance':False,
 'physical_iPad_protection_acceptance':False,
 'logs':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
         for p in sorted(out.iterdir()) if p.suffix=='.log' or p.name in ('toolchain.txt','target.txt')}
}
(out/'native-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
PY
