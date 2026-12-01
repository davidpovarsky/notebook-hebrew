#!/usr/bin/env bash
# Sole Apple owner only. Run workspace 13 + durability 6 at one final source pin.
set -euo pipefail
if [[ $# -ne 2 || ! "$1" =~ ^[0-9a-f]{40}$ || "$2" != /* ]]; then
    echo "usage: bash validate-draft-recovery.sh <exact-source-sha> <new-absolute-evidence-directory>" >&2
    exit 64
fi
managed_expected_sha="$1"
managed_validation_dir="$2"
managed_actual_sha="$(git rev-parse HEAD)"
[[ "$managed_actual_sha" == "$managed_expected_sha" ]]
git diff HEAD --quiet
[[ -z "$(git status --porcelain)" ]]
mkdir "$managed_validation_dir"
[[ "$(uname -s)" == "Darwin" ]]
managed_target="$(uname -m)-apple-macosx27.0"
xcrun swiftc --version > "$managed_validation_dir/toolchain.txt"
printf '%s\n' "$managed_target" > "$managed_validation_dir/target.txt"
managed_common=(
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDocumentClient.swift
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDocumentController.swift
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookWorkspaceOperations.swift
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDraftRecovery.swift
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookWorkspaceController.swift
)
managed_durability=(
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDraftStore.swift
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDraftPersistence.swift
)
xcrun swiftc -target "$managed_target" -swift-version 6 -parse-as-library "${managed_common[@]}" \
    Experiments/ManagedWorkspace/ManagedNotebookWorkspaceProbe.swift \
    -o "$managed_validation_dir/workspace-probe" \
    > "$managed_validation_dir/workspace-compile.log" 2>&1
"$managed_validation_dir/workspace-probe" > "$managed_validation_dir/workspace-probe.log" 2>&1
xcrun swiftc -target "$managed_target" -swift-version 6 -DDEBUG -parse-as-library \
    "${managed_common[@]}" "${managed_durability[@]}" \
    Experiments/ManagedWorkspace/ManagedNotebookDraftDurabilityProbe.swift \
    -o "$managed_validation_dir/durability-probe" \
    > "$managed_validation_dir/durability-compile.log" 2>&1
"$managed_validation_dir/durability-probe" > "$managed_validation_dir/durability-probe.log" 2>&1
# SwiftPM generates Bundle.module. This stand-in models only its type, not
# resource loading. Actual Theme.swift and the Apple SwiftUI SDK are checked.
# NotebookKit declares Swift language mode 5; core/probe compilation above is 6.
cat > "$managed_validation_dir/ResourceBundleAccessor.swift" <<'SWIFT'
import Foundation
extension Bundle { static var module: Bundle { .main } }
SWIFT
xcrun swiftc -target "$managed_target" -swift-version 5 -typecheck \
    "${managed_common[@]}" "${managed_durability[@]}" \
    Packages/NotebookKit/Sources/NotebookKit/Files/ManagedNotebookDocumentEditor.swift \
    Packages/NotebookKit/Sources/NotebookKit/UI/Theme.swift \
    Packages/NotebookKit/Sources/NotebookKit/UI/ManagedNotebookWorkspaceView.swift \
    "$managed_validation_dir/ResourceBundleAccessor.swift" \
    > "$managed_validation_dir/swiftui-typecheck.log" 2>&1
python3 - "$managed_expected_sha" "$managed_validation_dir" <<'PY'
from pathlib import Path
import hashlib,json,sys
pin,out=sys.argv[1],Path(sys.argv[2])
workspace=(out/'workspace-probe.log').read_text()
durability=(out/'durability-probe.log').read_text()
assert 'PASS managed-workspace 13/13' in workspace
assert '"scenarios":6,"passed":6,"nativeMutations":0' in durability
receipt={
 'source':pin,'workspace_scenarios':13,'durability_scenarios':6,
 'swiftui_typecheck':'PASS','resource_lookup':'compile-only Bundle.module type stand-in',
 'mounted_app_acceptance':False,'physical_iPad_protection_acceptance':False,
 'logs':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
         for p in sorted(out.iterdir()) if p.suffix=='.log' or p.name in ('toolchain.txt','target.txt')}
}
(out/'native-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
PY
