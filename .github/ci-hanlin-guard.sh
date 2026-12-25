#!/bin/bash
# Temporary, for ci-diagnostics.yml. Never merge it.
set -uo pipefail
eval "$(cat corpus.env)"
mkdir -p out; out=$PWD/out dd=$RUNNER_TEMP/dd-$1
xcb() { # name, folder, arguments
  local name=$1 folder=$2; shift 2
  (cd "$folder" && xcodebuild "$@" -skipPackagePluginValidation -skipMacroValidation COMPILER_INDEX_STORE_ENABLE=NO) > "$out/$name.log" 2>&1
  local code=$?
  grep -aE "error:|Fatal error|\*\* |Executed .* tests|✘|failed \(" "$out/$name.log" | sort -u | head -150
  echo "== $name exit $code; passed $(grep -acE "^Test Case .* passed" "$out/$name.log"), failed $(grep -acE "^Test Case .* failed" "$out/$name.log")"
  [ $code = 0 ] || tail -25 "$out/$name.log"
  return $code
}
case $1 in
tests-save) xcb kit Packages/NotebookKit test -scheme NotebookKit-Package -destination "platform=macOS,arch=arm64" -derivedDataPath "$dd" -test-timeouts-enabled YES -default-test-execution-time-allowance 300 -maximum-test-execution-time-allowance 300 CODE_SIGN_IDENTITY=- \
  $(for t in NewNoteIntentTests NotebookOperationTests NoteDocumentTests NoteLoadingTests NoteHistoryTests SharedNotesTests TickTodoIntentTests WidgetDataTests AppleNotesImportTests ICloudDownloadTests NotebookEmbeddedContentPendingInputTests; do echo "-only-testing:NotebookKitTests/$t"; done) ;;
app-ios) xcb app-ios . build-for-testing -scmProvider system -project Notebook.xcodeproj -scheme NotebookUITests -configuration Debug -destination "generic/platform=iOS Simulator" -derivedDataPath "$dd" ARCHS=arm64 CODE_SIGN_IDENTITY=- ;;
esac
