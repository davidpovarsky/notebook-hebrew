# Notebook research probes

These scripts are research fixtures, not a production MiniApps SDK, editor, datastore or security validator.

## Recorded run

Google development-server, Linux x86_64, 2026-12-01 UTC. The existing receipts record the precise timestamps. Node v24.22.0 executed the original pinned Pinto TypeScript without installing packages. Python used only its standard library and synthetic Hebrew/English counters.

- Actual upstream source probe: **22 PASS, 0 FAIL; 0 network calls**.
- Portable artifact contract: **14 PASS, 0 FAIL**.
- No native builds, devices, paid service, model calls or external application writes were used.

The upstream checkout was separate from Notebook:
https://github.com/pinto-notes/pinto-notes at 46590fa571998a843f4f2f400fec06b9a29fe57b.
No Pinto source is vendored here. Its source license is MIT; project manifests and bundled dependency licenses remain separate.

## Reproduce intentionally

From the Notebook repository root, using an unchanged checkout of the specified Pinto commit:

~~~bash
node Tools/Research/pinto-source-probe.mjs /absolute/path/to/pinto-notes /tmp/pinto-research-receipt.json
python3 Tools/Research/miniapp-artifact-contract.py --receipt /tmp/miniapp-research-receipt.json --example /tmp/miniapp-research-example.json
~~~

Use new receipt paths to preserve the original dated evidence. The Node script checks the exact source revision and unchanged source file before importing it. It exercises exported pure functions and disables fetch; it does not run compilation/build/render functions. One successful check deliberately demonstrates that static source lint misses computed network access. It never executes that expression, and makes no runtime-escape claim.

The Python script models immutable state revisions, expected-base writes, retained stale candidates, pointer publication, restoration, a complete portable envelope, hash verification, path/symlink rejection, quotas and preservation of unknown fields. It uses one process on local temporary disk. Its interruption is injected in-process before pointer publication. It is not a distributed transaction or crash/power-loss test.

## Evidence files

- Documentation/Research/Evidence-20261201/pinto-source-probe.json
- Documentation/Research/Evidence-20261201/miniapp-artifact-contract.json
- Documentation/Research/Evidence-20261201/portable-example.json
- Documentation/Research/Evidence-20261201/source-manifest.json
- Documentation/Research/Evidence-20261201/research-validation.json

The portable example is contract-fixture-only, not a runnable app or accepted production format. Hashes establish integrity, not authorship/safety. No iCloud, WebDAV, Swift, WebKit, A2UI renderer or Hanlin runtime is executed. Production development must reuse the canonical Hanlin SDK and Notebook document writer; do not promote this fixture into a second engine.

Read Documentation/Research/Pinto-Wave4-Review-20261201.md and MiniApps-Hanlin-SDK-20261201.md for findings and acceptance gates.
