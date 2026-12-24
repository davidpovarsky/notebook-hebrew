#!/bin/bash
# Temporary, for ci-torah-inspector.yml. Full logs go to out/; the run's own log has the errors only.
set -uo pipefail
[ -f corpus.env ] && source corpus.env
mkdir -p out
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
rows=[d for r,v in json.load(sys.stdin)["devices"].items() if r.endswith("iOS-27-0") for d in v if d["name"].startswith(sys.argv[1])]
print(rows[0]["udid"])' "$1"
}

case $1 in
tests-macos|tests-ios)
  if [ $1 = tests-macos ]; then destination="platform=macOS,arch=arm64"; signing=(CODE_SIGN_IDENTITY=-)
  else xcrun simctl list devices available | head -40; destination="id=$(simulator "iPhone 18 Pro")"; signing=(); fi
  dd=$RUNNER_TEMP/dd
  if [ $1 = tests-ios ]; then
    xcb torah-build Packages/NotebookTorahIntegration build-for-testing -scheme NotebookTorahIntegration -destination "generic/platform=iOS Simulator" -derivedDataPath "$dd/torah" ARCHS=arm64
    xcb hanlin-build Packages/NotebookHanlinIntegration build-for-testing -scheme NotebookHanlinIntegration -destination "generic/platform=iOS Simulator" -derivedDataPath "$dd/hanlin" ARCHS=arm64
  fi
  xcb torah Packages/NotebookTorahIntegration test -scheme NotebookTorahIntegration -destination "$destination" -derivedDataPath "$dd/torah" ${signing[@]+"${signing[@]}"}
  xcb kit Packages/NotebookKit test -scheme NotebookKit-Package -destination "$destination" -derivedDataPath "$dd/kit" \
    -only-testing:NotebookKitTests/NoteAddressTests -only-testing:NotebookKitTests/WorkspaceAddressTests -only-testing:NotebookKitTests/NotebookPageTextTests ${signing[@]+"${signing[@]}"}
  xcb hanlin Packages/NotebookHanlinIntegration test -scheme NotebookHanlinIntegration -destination "$destination" -derivedDataPath "$dd/hanlin" ${signing[@]+"${signing[@]}"}
  ;;
app-ios)
  xcb app-ios . build-for-testing -project Notebook.xcodeproj -scheme NotebookUITests -configuration Debug -destination "generic/platform=iOS Simulator" \
    -derivedDataPath "$RUNNER_TEMP/dd" ARCHS=arm64 CODE_SIGN_IDENTITY=- &&
    tar -cf products.tar -C "$RUNNER_TEMP/dd/Build" Products
  ;;
shots)
  mkdir -p "$RUNNER_TEMP/p" && tar -xf products/products.tar -C "$RUNNER_TEMP/p" || exit 1
  products=$RUNNER_TEMP/p/Products udid=$(simulator "$([ $2 = iPad ] && echo "iPad Pro 11" || echo "iPhone 18 Pro")")
  xcrun simctl boot "$udid"; xcrun simctl bootstatus "$udid" -b > /dev/null
  xcrun simctl spawn "$udid" defaults write com.apple.keyboard.preferences DidShowContinuousPathIntroduction -bool true
  xcrun simctl status_bar "$udid" override --time 9:41 --batteryState discharging --batteryLevel 100
  app=$(ls -d "$products"/Debug-iphonesimulator/Notebook*.app | grep -v Runner | head -1)
  bundle=$(plutil -extract CFBundleIdentifier raw "$app/Info.plist")
  xcrun simctl install "$udid" "$app"
  xcrun simctl get_app_container "$udid" "$bundle" groups
  shared=$(xcrun simctl get_app_container "$udid" "$bundle" group.com.davidpovarsky.itorah)
  export TEST_RUNNER_TORAH_LIBRARY=0
  if [ -d "$shared" ]; then cp -R engine-cache/library/Otzaria "$shared/" && export TEST_RUNNER_TORAH_LIBRARY=1; fi
  run=$(ls "$products"/*.xctestrun | head -1)
  xcb shots . test-without-building -xctestrun "$run" -destination "id=$udid" -only-testing:NotebookUITests/TorahInspectorUITests
  xcrun xcresulttool export attachments --path "$out/shots.xcresult" --output-path "$out/attachments"
  python3 - "$out/attachments" <<'PY'
import json, pathlib, sys
folder = pathlib.Path(sys.argv[1])
for test in json.loads((folder / "manifest.json").read_text()):
    for item in test["attachments"]:
        name = item["suggestedHumanReadableName"]
        if name.startswith(("iphone-", "ipad-")):
            (folder / item["exportedFileName"]).rename(folder / (name.split("_")[0] + ".png"))
PY
  rm -rf "$out/shots.xcresult"
  ;;
app-macos)
  xcb app-macos . build -project Notebook.xcodeproj -scheme Notebook -configuration Debug -destination "platform=macOS,arch=arm64" \
    -derivedDataPath "$RUNNER_TEMP/dd" ARCHS=arm64 CODE_SIGNING_ALLOWED=NO
  ;;
esac
rm -rf "$out"/*.xcresult/Data/tmp
exit $status
