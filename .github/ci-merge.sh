#!/bin/bash
# Temporary, for ci-notebook-merge.yml. Never merge it.
set -uo pipefail
eval "$(cat corpus.env)"
mkdir -p out; out=$PWD/out dd=$RUNNER_TEMP/dd
xcb() { # name, folder, arguments
  local name=$1 folder=$2; shift 2
  (cd "$folder" && xcodebuild "$@" -skipPackagePluginValidation -skipMacroValidation COMPILER_INDEX_STORE_ENABLE=NO) > "$out/$name.log" 2>&1
  local code=$?
  grep -aE "error:|Fatal error|\*\* |Executed .* tests|Test run with|✘|failed \(" "$out/$name.log" | sort -u | head -150
  echo "== $name exit $code; passed $(grep -acE "^Test Case .* passed" "$out/$name.log"), failed $(grep -acE "^Test Case .* failed" "$out/$name.log")"
  [ $code = 0 ] || tail -25 "$out/$name.log"
  return $code
}
case $1 in
apps) bash "$0" app-ios; ios=$?; git checkout -q -- Notebook Notebook.xcodeproj; bash "$0" app-macos; mac=$?; echo "app-ios $ios, app-macos $mac"; [ $ios = 0 ] && [ $mac = 0 ] ;;
compare) # the tests that failed, on the merged branch and on the release it starts from
  only=(); for t in AppleNotesAutomaticDestinationTests CodeBlockTests HandwrittenNoteTests HebrewEditorTests NoteDocumentTests QuickLookTests SpotlightTests TypingRulesTests SearchIndexTests LinkFollowingTests; do only+=(-only-testing:NotebookKitTests/$t); done
  kit() { xcb "$1" Packages/NotebookKit test -scheme NotebookKit-Package -destination "platform=macOS,arch=arm64" -derivedDataPath "$dd-$1" -test-timeouts-enabled YES -maximum-test-execution-time-allowance 300 CODE_SIGN_IDENTITY=- "${only[@]}"; }
  kit merged; merged=$?
  git fetch -q --depth=1 origin release/notebook-original-design-2026122401
  git rm -rq --cached Packages/NotebookKit && rm -rf Packages/NotebookKit && git checkout -q FETCH_HEAD -- Packages/NotebookKit
  kit base; echo "merged $merged, base $?" ;;
app-ios) python3 .github/ci-merge-public.py &&
  xcb app-ios . build-for-testing -project Notebook.xcodeproj -scheme NotebookUITests -configuration Debug -destination "generic/platform=iOS Simulator" -derivedDataPath "$dd" ARCHS=arm64 CODE_SIGN_IDENTITY=- || exit 1
  app=$(ls -d "$dd"/Build/Products/Debug-iphonesimulator/Notebook*.app | grep -v Runner | head -1)
  xcrun assetutil --info "$app/Assets.car" > "$out/assets.json"; cp "$app"/AppIcon*.png "$out"/ ; ls "$app" | head -60 ;;
app-macos) python3 .github/ci-merge-public.py &&
  xcb app-macos . build -project Notebook.xcodeproj -scheme Notebook -configuration Debug -destination "platform=macOS,arch=arm64" -derivedDataPath "$dd" ARCHS=arm64 CODE_SIGNING_ALLOWED=NO ;;
tests-kit) xcb kit Packages/NotebookKit test -scheme NotebookKit-Package -destination "platform=macOS,arch=arm64" -derivedDataPath "$dd" -test-timeouts-enabled YES -default-test-execution-time-allowance 300 -maximum-test-execution-time-allowance 300 CODE_SIGN_IDENTITY=- ;;
tests-hanlin) xcb hanlin Packages/NotebookHanlinIntegration test -scheme NotebookHanlinIntegration -destination "platform=macOS,arch=arm64" -derivedDataPath "$dd" CODE_SIGN_IDENTITY=- ;;
esac
