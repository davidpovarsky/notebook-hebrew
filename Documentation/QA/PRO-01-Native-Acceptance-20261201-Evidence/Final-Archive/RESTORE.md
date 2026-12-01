# Native evidence restore

This object contains source-bound build/UI receipts, XCResults and the closed ad-hoc simulator Products directory. It excludes live caches, signing credentials, source checkouts and the separately archived 10,000-note/S07 object.

Restore to a new empty directory using macOS bsdtar:

    /usr/bin/tar --acls --xattrs --fflags -xzf pro-01-ios-e137-9c7-20261201.tar.gz -C /new/empty/restore

Compare every regular file SHA-256, symlink target, permissions, file flags, ACL entry hashes and xattr SHA-256 by encoded attribute-name bytes with payload-manifest.json. The archive runner performed this complete local restore comparison before upload. archive-object.py additionally verifies remote bytes by readback.

The .xctestrun refers to its original native Products paths. For a future execution, select a matching Xcode/runtime and explicit relocated product paths; merely restoring the archive does not execute tests or close any open gate.

Application product source: e1377cc254eec70c45231b28285c4273b6268164. Final test-only source: 9c7df14b4281919d281388bf7cb0e12509e96161. English/Hebrew tests passed at e137. Cancellation remains unverified because the final targeted run failed before fixture startup. No physical-device pass or TestFlight upload is claimed.
