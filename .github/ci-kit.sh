#!/bin/bash
# Temporary, for ci-collect-old-pr-fixes.yml. Never merge it.
set -uo pipefail
eval "$(cat corpus.env)"
mkdir -p out; out=$PWD/out dd=$RUNNER_TEMP/dd
common=(-skipPackagePluginValidation -skipMacroValidation COMPILER_INDEX_STORE_ENABLE=NO ARCHS=arm64)
cd Packages/NotebookKit
case $1 in
tests) xcodebuild test -scheme NotebookKit-Package -destination "platform=macOS,arch=arm64" -derivedDataPath "$dd" "${common[@]}" CODE_SIGN_IDENTITY=- \
  -only-testing:NotebookKitTests/AppleNotesSyncCheckpointBridgeTests -only-testing:NotebookKitTests/HebrewCoreLocalizationTests -only-testing:NotebookKitTests/MarkdownTableEscapeTests > "$out/$1.log" 2>&1 ;;
ios) xcodebuild build -scheme NotebookKit -destination "generic/platform=iOS Simulator" -derivedDataPath "$dd-ios" "${common[@]}" CODE_SIGNING_ALLOWED=NO > "$out/$1.log" 2>&1 ;;
esac
code=$?
grep -aE "error:|\*\* |Executed .* tests|^Test Case .*(passed|failed)" "$out/$1.log" | sort -u | head -120
[ $code = 0 ] || tail -25 "$out/$1.log"
exit $code
