#!/bin/bash
# Makes the embedded libssh2 acceptable to App Store Connect. Run it on the built app before signing:
#   prepare-frameworks.sh <path to Notebook.app>
# Its publisher ships an arm64e slice made with the iOS 16.2 SDK and no usable MinimumOSVersion, and Apple refuses the
# upload for each (errors 91011 and 90066). Apps run the arm64 slice, so nothing used is removed.
set -euo pipefail
framework="$1/Frameworks/libssh2.framework"
binary="$framework/libssh2"
if lipo -archs "$binary" | grep -qw arm64e; then
  lipo -remove arm64e -output "$binary.arm64" "$binary"
  mv "$binary.arm64" "$binary"
  chmod 755 "$binary"
fi
plutil -replace MinimumOSVersion -string 26.0 "$framework/Info.plist"
[ "$(lipo -archs "$binary")" = arm64 ]
[ "$(plutil -extract MinimumOSVersion raw "$framework/Info.plist")" = 26.0 ]
