#!/bin/bash
# Temporary: the stages of ci-torah-ios.yml on our own Mac, in a folder and simulators of their own.
#   ci-torah-own-mac.sh <run that has the engine> <stage>...     run it from the checkout
set -uo pipefail
base=$(cd .. && pwd); run=$1; shift
mkdir -p "$base/bin" "$base/tmp" "$base/results"
ln -sf /opt/homebrew/bin/python3.12 "$base/bin/python3"
export PATH=$base/bin:/opt/homebrew/bin:$PATH RUNNER_TEMP=$base/tmp TORAH_FULL_APP=1
export DEVELOPER_DIR=/Applications/Xcode_27.2.app/Contents/Developer
# A Mac without access to the private package takes it from a copy beside the checkout; no sign-in is put there.
if [ -d "$base/iTorahShortcutsKit.git" ]; then
  printf '[url "file://%s/iTorahShortcutsKit.git"]\n\tinsteadOf = https://github.com/davidpovarsky/iTorahShortcutsKit\n[safe]\n\tbareRepository = all\n' "$base" > "$base/gitconfig"
  export GIT_CONFIG_GLOBAL=$base/gitconfig
fi
device() { # name, type
  local udid; udid=$(xcrun simctl list devices | sed -nE "s/^ *$1 \(([0-9A-F-]{36})\).*/\1/p" | head -1)
  [ -n "$udid" ] || udid=$(xcrun simctl create "$1" "$2" "com.apple.CoreSimulator.SimRuntime.${TORAH_RUNTIME:-iOS-27-2}")
  echo "$udid"
}
export TORAH_SIMULATOR_iPhone=$(device NotebookTorah-iPhone com.apple.CoreSimulator.SimDeviceType.iPhone-18-Pro)
export TORAH_SIMULATOR_iPad=$(device NotebookTorah-iPad com.apple.CoreSimulator.SimDeviceType.iPad-Pro-11-inch-M5-12GB)
say() { echo "$(date +%H:%M:%S) $*" >> "$base/status.txt"; }
prepare() {
  set -e
  [ -f "$base/engine/engine.tar" ] || gh run download "$run" -R davidpovarsky/notebook-hebrew -n engine -D "$base/engine"
  tar -xf "$base/engine/engine.tar"
  git submodule update --init --depth 1 -- Vendor/UnifiedDocuments
  hanlin=$(python3 -c 'import json; print(json.load(open("Tools/Hanlin/HanlinSDK.lock.json"))["revision"])')
  if [ ! -d Vendor/HanlinSDK/.git ]; then
    git init -q Vendor/HanlinSDK
    git -C Vendor/HanlinSDK remote add origin https://github.com/davidpovarsky/hanlin-ai.git
  fi
  # Another revision than the last run's too.
  if [ "$(git -C Vendor/HanlinSDK rev-parse -q --verify HEAD)" != "$hanlin" ]; then
    git -C Vendor/HanlinSDK fetch -q --no-tags --depth=1 origin "$hanlin"
    git -C Vendor/HanlinSDK checkout -q -f --detach "$hanlin"
  fi
  python3 -u Tools/Hanlin/prepare-app.py
  python3 Tools/Torah/prepare-corpus.py --xcframework engine-cache/MaktabahZayitSearch.xcframework > corpus.env
}
for stage in "$@"; do
  free=$(df -g /System/Volumes/Data | awk 'NR==2 {print $4}')
  # The disk is shared with other work, which must not be left without room.
  if [ "$free" -lt 10 ]; then say "$stage stopped: only $free GB free"; exit 1; fi
  say "$stage started, $free GB free"
  rm -rf out; log=$base/results/$stage.log
  case $stage in
    prepare) (prepare) > "$log" 2>&1 ;;
    app-ios) bash .github/ci-torah.sh app-ios > "$log" 2>&1 && mkdir -p products && mv products*.tar products/ ;;
    iPhone-only) TORAH_ONLY="testDatesInHebrew testDatesInEnglish testLibraryThatCannotBeReadInHebrew" bash .github/ci-torah.sh shots iPhone > "$log" 2>&1 ;;
    iPhone-panel|iPad-panel) TORAH_ONLY="testPanelInHebrewLight testPanelInEnglishLight" bash .github/ci-torah.sh shots ${stage%-panel} > "$log" 2>&1 ;;
    app-macos) rm -rf "$base/tmp/dd/Build"; bash .github/ci-torah.sh app-macos > "$log" 2>&1; built=$?; rm -rf "$base/tmp/dd/Build"; (exit $built) ;;
    iPhone|iPad) bash .github/ci-torah.sh shots $stage > "$log" 2>&1 ;;
    *) bash .github/ci-torah.sh "$stage" > "$log" 2>&1 ;;
  esac
  code=$?
  [ -d out ] && { rm -rf "$base/results/$stage"; mv out "$base/results/$stage"; }
  case $stage in iPhone|iPad) own=TORAH_SIMULATOR_$stage; xcrun simctl shutdown "${!own}" ;; esac
  say "$stage exit $code"
  case $stage in prepare|app-ios) [ $code = 0 ] || exit 1 ;; esac
done
say "ENDED"
