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
  grep -aE "BoardFileTests.*(passed|failed)|Boards/.*warning:|define ITORAH|error:.*Board" "$out/$name.log" | cut -c1-300 | sort -u | head -60; echo "ITORAH_BOARD in the log: $(grep -ac "DITORAH_BOARD" "$out/$name.log")"
  return $code
}
case $1 in
app-ios) python3 .github/ci-merge-public.py &&
  xcb app-ios . build-for-testing -project Notebook.xcodeproj -scheme NotebookUITests -configuration Debug -destination "generic/platform=iOS Simulator" -derivedDataPath "$dd" ARCHS=arm64 CODE_SIGN_IDENTITY=- || exit 1
  app=$(ls -d "$dd"/Build/Products/Debug-iphonesimulator/Notebook*.app | grep -v Runner | head -1)
  xcrun assetutil --info "$app/Assets.car" > "$out/assets.json"; cp "$app"/AppIcon*.png "$out"/ ; ls "$app" | head -60 ;;
kit-ios) xcb kit-ios Packages/NotebookKit build -scheme NotebookKit -destination "generic/platform=iOS Simulator" -derivedDataPath "$dd-ios" ARCHS=arm64 CODE_SIGNING_ALLOWED=NO ;;
app-macos) python3 .github/ci-merge-public.py &&
  xcb app-macos . build -project Notebook.xcodeproj -scheme Notebook -configuration Debug -destination "platform=macOS,arch=arm64" -derivedDataPath "$dd" ARCHS=arm64 CODE_SIGNING_ALLOWED=NO ;;
tests-kit) xcb kit Packages/NotebookKit test -scheme NotebookKit-Package -destination "platform=macOS,arch=arm64" -derivedDataPath "$dd" -test-timeouts-enabled YES -default-test-execution-time-allowance 300 -maximum-test-execution-time-allowance 300 CODE_SIGN_IDENTITY=- ;;
tests-hanlin) xcb hanlin Packages/NotebookHanlinIntegration test -scheme NotebookHanlinIntegration -destination "platform=macOS,arch=arm64" -derivedDataPath "$dd" CODE_SIGN_IDENTITY=- ;;
esac
