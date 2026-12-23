#!/bin/bash
# Temporary, for ci-torah-inspector.yml. Full logs go to out/; the run's own log has the errors only.
set -uo pipefail
source corpus.env
root=$PWD out=$PWD/out status=0
flags=(-skipPackagePluginValidation -skipMacroValidation)

xcb() { # name, folder, arguments
  local name=$1 folder=$2; shift 2
  echo "== $name"
  (cd "$folder" && xcodebuild "$@" "${flags[@]}" -resultBundlePath "$out/$name.xcresult") > "$out/$name.log" 2>&1
  local code=$?
  grep -E "error:|warning: unre|\*\* |Executed .* tests|Test run with|✘|failed \(" "$out/$name.log" | sort -u | head -120
  echo "== $name exit $code"
  [ $code = 0 ] || { status=1; tail -25 "$out/$name.log"; }
  return $code
}
simulator() { # name part
  xcrun simctl list devices available -j | python3 -c '
import json,sys
rows=[d for r,v in sorted(json.load(sys.stdin)["devices"].items(),reverse=True) if "iOS" in r for d in v if d["name"].startswith(sys.argv[1])]
print(rows[0]["udid"])' "$1"
}

case $1 in
tests-macos|tests-ios)
  if [ $1 = tests-macos ]; then destination="platform=macOS,arch=arm64"; signing=(CODE_SIGN_IDENTITY=-)
  else xcrun simctl list devices available | head -40; destination="id=$(simulator "iPhone")"; signing=(); fi
  dd=$RUNNER_TEMP/dd
  xcb torah Packages/NotebookTorahIntegration test -scheme NotebookTorahIntegration -destination "$destination" -derivedDataPath "$dd/torah" ${signing[@]+"${signing[@]}"}
  xcb kit Packages/NotebookKit test -scheme NotebookKit-Package -destination "$destination" -derivedDataPath "$dd/kit" \
    -only-testing:NotebookKitTests/NoteAddressTests -only-testing:NotebookKitTests/WorkspaceAddressTests -only-testing:NotebookKitTests/NotebookPageTextTests ${signing[@]+"${signing[@]}"}
  xcb hanlin Packages/NotebookHanlinIntegration test -scheme NotebookHanlinIntegration -destination "$destination" -derivedDataPath "$dd/hanlin" ${signing[@]+"${signing[@]}"}
  ;;
app-ios)
  xcb app-ios . build-for-testing -project Notebook.xcodeproj -scheme NotebookUITests -configuration Debug -destination "generic/platform=iOS Simulator" \
    -derivedDataPath "$RUNNER_TEMP/dd" ARCHS=arm64 CODE_SIGN_IDENTITY=-
  ;;
app-macos)
  xcb app-macos . build -project Notebook.xcodeproj -scheme Notebook -configuration Debug -destination "platform=macOS,arch=arm64" \
    -derivedDataPath "$RUNNER_TEMP/dd" ARCHS=arm64 CODE_SIGNING_ALLOWED=NO
  ;;
esac
rm -rf "$out"/*.xcresult/Data/tmp
exit $status
