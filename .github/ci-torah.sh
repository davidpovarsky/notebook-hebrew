#!/bin/bash
# Temporary, for ci-torah-inspector.yml. Full logs go to out/; the run's own log has the errors only.
set -uo pipefail
[ -f corpus.env ] && source corpus.env
mkdir -p out
root=$PWD out=$PWD/out status=0
flags=(-skipPackagePluginValidation -skipMacroValidation)
[ -n "${GIT_CONFIG_GLOBAL:-}" ] && flags+=(-scmProvider system)

xcb() { # name, folder, arguments
  local name=$1 folder=$2; shift 2
  echo "== $name"
  # A test that hangs is failed, so that the ones after it run.
  local limits=(); case " $* " in *" test "*) limits=(-test-timeouts-enabled YES -default-test-execution-time-allowance 300 -maximum-test-execution-time-allowance 300);; esac
  # Our own Mac's disk is shared and nearly full: nothing here is debugged or indexed.
  [ -n "${TORAH_FULL_APP:-}" ] && case " $* " in *" test-without-building "*) ;; *) limits+=(COMPILER_INDEX_STORE_ENABLE=NO GCC_GENERATE_DEBUGGING_SYMBOLS=NO);; esac
  (cd "$folder" && xcodebuild "$@" "${flags[@]}" ${limits[@]+"${limits[@]}"} -resultBundlePath "$out/$name.xcresult") > "$out/$name.log" 2>&1
  local code=$?
  grep -aE "error:|Fatal error|Restarting after|warning: unre|\*\* |Executed .* tests|Test run with|✘|failed \(" "$out/$name.log" | sort -u | head -120
  echo "== $name exit $code; test cases passed $(grep -acE "^Test Case .* passed" "$out/$name.log"), failed $(grep -acE "^Test Case .* failed" "$out/$name.log"), skipped $(grep -acE "^Test Case .* skipped" "$out/$name.log"), started $(grep -acE "^Test Case .* started" "$out/$name.log")"
  [ $code = 0 ] || { status=1; tail -25 "$out/$name.log"; }
  return $code
}
simulator() { # name part
  # On our own Mac others have simulators too, so the run names its own.
  local own=TORAH_SIMULATOR_${1%% *}; [ -n "${!own:-}" ] && { echo "${!own}"; return; }
  xcrun simctl list devices available -j | python3 -c '
import json,sys
rows=[d for r,v in json.load(sys.stdin)["devices"].items() if r.endswith("iOS-27-2") for d in v if d["name"].startswith(sys.argv[1])]
print(rows[0]["udid"])' "$1"
}

pictures() { # result name
  xcrun xcresulttool export attachments --path "$out/$1.xcresult" --output-path "$out/attachments-$1"
  python3 - "$out/attachments-$1" <<'PY'
import json, pathlib, sys
folder = pathlib.Path(sys.argv[1])
for test in json.loads((folder / "manifest.json").read_text()):
    for item in test["attachments"]:
        name = item["suggestedHumanReadableName"]
        if name.startswith(("iphone-", "ipad-")):
            (folder / item["exportedFileName"]).rename(folder / (name.split("_")[0] + ".png"))
PY
  rm -rf "$out/$1.xcresult"
}

case $1 in
tests-macos|tests-ios)
  if [ $1 = tests-macos ]; then destination="platform=macOS,arch=arm64"; signing=(CODE_SIGN_IDENTITY=-)
  else xcrun simctl list devices available | head -40; destination="id=$(simulator "iPhone 18 Pro")"; signing=(); fi
  dd=$RUNNER_TEMP/dd
  if [ $1 = tests-ios ]; then
    xcb torah-build Packages/NotebookTorahIntegration build-for-testing -scheme NotebookTorahIntegration -destination "generic/platform=iOS Simulator" -derivedDataPath "$dd/torah" ARCHS=arm64 || exit 1
    # The assistant package's tests on iOS run in "the real Notebook Application", a host the repository doesn't have.
    : xcb hanlin-build Packages/NotebookHanlinIntegration build-for-testing -scheme NotebookHanlinIntegration -destination "generic/platform=iOS Simulator" -derivedDataPath "$dd/hanlin" ARCHS=arm64 || exit 1
  fi
  # A package's tests run in a bare xctest, which doesn't look for the bundles of other packages beside itself.
  if [ $1 = tests-macos ]; then products=Debug platform=macOS; else products=Debug-iphonesimulator platform=iOS; fi
  export TEST_RUNNER_PACKAGE_RESOURCE_BUNDLE_PATH=$dd/torah/Build/Products/$products
  # The ownership suite needs a real app around it, which is the native host after this: together they are all the tests.
  xcb torah Packages/NotebookTorahIntegration test -scheme NotebookTorahIntegration -destination "$destination" -derivedDataPath "$dd/torah" \
    -skip-testing:NotebookTorahIntegrationTests/NotebookWorkspaceTorahOwnershipTests ${signing[@]+"${signing[@]}"}
  unset TEST_RUNNER_PACKAGE_RESOURCE_BUNDLE_PATH
  python3 .github/ci-torah-host.py &&
    xcb torah-host Packages/NotebookTorahIntegration/NativeTests/$platform test -project NotebookTorahNativeHost.xcodeproj -scheme NotebookTorahNativeHost \
      -destination "$destination" -derivedDataPath "$dd/torah-host" ARCHS=arm64 || status=1
  # On the Mac only: some of this package's tests import AppKit.
  if [ $1 = tests-macos ]; then
    xcb kit Packages/NotebookKit test -scheme NotebookKit-Package -destination "$destination" -derivedDataPath "$dd/kit" \
      -only-testing:NotebookKitTests/NoteAddressTests -only-testing:NotebookKitTests/WorkspaceAddressTests -only-testing:NotebookKitTests/NotebookPageTextTests -only-testing:NotebookKitTests/NotebookDatesTests -only-testing:NotebookKitTests/NotebookNamesTests ${signing[@]+"${signing[@]}"}
  fi
  [ $1 = tests-ios ] || xcb hanlin Packages/NotebookHanlinIntegration test -scheme NotebookHanlinIntegration -destination "$destination" -derivedDataPath "$dd/hanlin" ${signing[@]+"${signing[@]}"}
  ;;
app-ios)
  [ -n "${TORAH_FULL_APP:-}" ] || python3 .github/ci-torah-public.py || exit 1
  xcb app-ios . build-for-testing -project Notebook.xcodeproj -scheme NotebookUITests -configuration Debug -destination "generic/platform=iOS Simulator" \
    -derivedDataPath "$RUNNER_TEMP/dd" ARCHS=arm64 CODE_SIGN_IDENTITY=- &&
    tar -cf products.tar -C "$RUNNER_TEMP/dd/Build" Products
  # The same without the search engine, for what the panel says then.
  unset OTZARIA_ORIGINAL_ZAYIT_XCFRAMEWORK
  eval "$(python3 Tools/Torah/prepare-corpus.py --without-search)"
  xcb app-ios-nosearch . build-for-testing -project Notebook.xcodeproj -scheme NotebookUITests -configuration Debug -destination "generic/platform=iOS Simulator" \
    -derivedDataPath "$RUNNER_TEMP/dd" ARCHS=arm64 CODE_SIGN_IDENTITY=- &&
    tar -cf products-nosearch.tar -C "$RUNNER_TEMP/dd/Build" Products
  ;;
shots)
  udid=$(simulator "$([ $2 = iPad ] && echo "iPad Pro 11" || echo "iPhone 18 Pro")")
  xcrun simctl boot "$udid"; xcrun simctl bootstatus "$udid" -b > /dev/null
  xcrun simctl spawn "$udid" defaults write com.apple.keyboard.preferences DidShowContinuousPathIntroduction -bool true
  xcrun simctl status_bar "$udid" override --time 9:41 --batteryState discharging --batteryLevel 100
  export TEST_RUNNER_TORAH_LIBRARY=$PWD/engine-cache/library/Otzaria
  look() { # name, products, tests
    mkdir -p "$RUNNER_TEMP/$1" && tar -xf "products/$2.tar" -C "$RUNNER_TEMP/$1" || { status=1; return; }
    local products=$RUNNER_TEMP/$1/Products app bundle; shift 2
    app=$(ls -d "$products"/Debug-iphonesimulator/Notebook*.app | grep -v Runner | head -1)
    bundle=$(plutil -extract CFBundleIdentifier raw "$app/Info.plist")
    xcrun simctl install "$udid" "$app"
    export TEST_RUNNER_TORAH_SHARED_FOLDER=$(xcrun simctl get_app_container "$udid" "$bundle" group.com.davidpovarsky.itorah)
    echo "shared: $TEST_RUNNER_TORAH_SHARED_FOLDER"
    xcb "$name" . test-without-building -xctestrun "$(ls "$products"/*.xctestrun | head -1)" -destination "id=$udid" -parallel-testing-enabled NO "$@"
    pictures "$name"
  }
  export TEST_RUNNER_TORAH_APPEARANCE_IS_SET=1
  suite=NotebookUITests/TorahInspectorUITests light=() dark=()
  for test in testPanelInHebrewDark testPanelInEnglishDark testLibraryOnTheDeviceInEnglish; do
    light+=(-skip-testing:$suite/$test) dark+=(-only-testing:$suite/$test)
  done
  xcrun simctl ui "$udid" appearance light
  if [ -n "${TORAH_ONLY:-}" ]; then # only these, in light
    only=(); for test in $TORAH_ONLY; do only+=(-only-testing:$suite/$test); done
    name=shots look a products "${only[@]}"; rm -rf "$out"/*.xcresult; exit $status
  fi
  name=shots look a products -only-testing:$suite "${light[@]}"
  xcrun simctl ui "$udid" appearance dark
  name=shots-dark look a products "${dark[@]}"
  xcrun simctl ui "$udid" appearance light
  if [ $2 = iPhone ]; then
    export TEST_RUNNER_TORAH_WITHOUT_SEARCH=1
    name=shots-nosearch look b products-nosearch -only-testing:NotebookUITests/TorahInspectorUITests/testSearchIsNotAvailableInHebrew \
      -only-testing:NotebookUITests/TorahInspectorUITests/testSearchIsNotAvailableInEnglish
  fi
  ;;
app-macos)
  [ -n "${TORAH_FULL_APP:-}" ] || python3 .github/ci-torah-public.py || exit 1
  xcb app-macos . build -project Notebook.xcodeproj -scheme Notebook -configuration Debug -destination "platform=macOS,arch=arm64" \
    -derivedDataPath "$RUNNER_TEMP/dd" ARCHS=arm64 CODE_SIGNING_ALLOWED=NO || exit 1
  # Our Mac has nobody signed in at its screen: the app goes to one that has.
  [ -n "${TORAH_FULL_APP:-}" ] && { tar -czf mac-app.tgz -C "$RUNNER_TEMP/dd/Build/Products/Debug" Notebook.app; exit $?; }
  mkdir -p "$out/mac"
  if ! swiftc .github/ci-torah-mac.swift -o "$RUNNER_TEMP/mac-pictures" ||
     ! "$RUNNER_TEMP/mac-pictures" "$RUNNER_TEMP/dd/Build/Products/Debug/Notebook.app" "$out/mac"; then
    echo "error: the Mac pictures are not all there"; status=1
  fi
  ;;
*) echo "error: no job $1"; exit 1 ;;
esac
rm -rf "$out"/*.xcresult
exit $status
