# Closed Notebook 402 simulator build restore

Exact product/test source: 402f4c3fc5c2e48c2e639e91b720e4159edae7e4. This object contains the closed Notes retry regression and incremental iOS build receipts, complete build XCResult, matching Notebook app, NotebookKit framework, UI test bundle and xctestrun under Build/Products, plus exact source and product binding manifests. It excludes live source/dependency/intermediate caches, credentials and previous closed objects.

Restore to a new empty local directory on macOS:

    /usr/bin/tar --acls --xattrs --fflags -xzf pro-01-ios-402f4c3-20261201.tar.gz -C /new/empty/restore

Verify every regular-file SHA-256, symlink target, mode, file flags, ACL entry hash and extended-attribute hash against payload-manifest.json. The scoped archive runner executes this full local restore comparison and rechecks that all source artifacts stayed unchanged. Preserve the Build/Products relative layout. Verify the xctestrun, app, framework and UI-test binary against revisions/402f4c3/artifact-bindings.json. If relocating execution, inspect and update only explicit test-root/product path bindings in a separately recorded copy, retain the original xctestrun, and record exact Xcode/runtime/owned simulator selection.

The bb927 live DerivedData now holds source402 and may be reused later; this immutable closure preserves the actual matching artifacts. Historical e137 English/Hebrew UI passes and 9c cancellation bootstrap failure retain their original source attribution. No UI test ran on402. Cancellation and physical-device gates remain open. This is an ad-hoc simulator build, not a distribution archive or TestFlight upload.

Encrypted offload has not been retried because the earlier shared Drive query-quota failure remains unresolved. Local originals and this verified restore proof remain retained. Reuse the immutable object when the archive owner clears that gate; do not rebuild or rerun tests merely for transfer.
