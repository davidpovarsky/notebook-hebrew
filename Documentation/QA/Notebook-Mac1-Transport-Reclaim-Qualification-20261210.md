# Mac1 transport-copy reclaim qualification

**Read-only complete. No files deleted. The bounded scope does not provide the requested 128–256 MiB.**

At 2026-12-10T21:42:55.010624+00:00, six exact regular files occupied **65,691,648 allocated bytes (62.65 MiB)** in the PRO-02 namespace. Four have existing encrypted fresh-restore proof and account for **29,446,144 allocated bytes (28.08 MiB)**. The other two remain conditional and retained because this pass established matching GCP container bytes, without establishing the required separate full metadata-restore gate.

## Measured exact files

All paths below are relative to `/Users/m1/builds/notebook-sync-quality-d2f85ca0/`. The machine receipt records full paths, device/inode, owner, mode, link count, flags, mtime, xattr names and SHA-256.

| File | Allocated bytes | Disposition |
|---|---:|---|
| `app-evidence-archive/notebook-ios-bft-f0b1de97-d2f85ca0.tar.gz` | 540,672 | Closed duplicate; existing encrypted restore proof; proposed only |
| `iphone-ui-evidence-archive/notebook-iphone-ui-attempts01-03-f0b1de97-d2f85ca0.tar.gz` | 135,168 | Closed duplicate; existing encrypted restore proof; proposed only |
| `native-evidence-archive/notebook-native-1436-f0b1de97-d2f85ca0.tar.gz` | 159,744 | Closed duplicate; existing encrypted restore proof; proposed only |
| `mac-qa-artifact-from-mac2-01/notebook-macos-qa-f0b1de97-d2f85ca0.tar.gz` | 28,610,560 | Closed transport container included in verified encrypted Mac QA archive; proposed only |
| `qa-team-signature-mac2-transfer-02/received/notebook-qa-version-2026121001-d2f85ca0.tar.gz` | 28,585,984 | GCP byte/mode/mtime duplicate exists; retain pending full required restore qualification |
| `inputs/SOURCE-1436d4df.tar.gz` | 7,659,520 | GCP byte-identical container exists; retain pending full required restore qualification |

No app bundle is a candidate. The original, signed01 and new02 restored apps, all registration-sensitive copies, raw Notes fixtures/ledger/S07, protected processes/caches and foreign work were excluded.

## Source and restore evidence

BFT/UI remote restore is recorded in `Evidence/Archive-20261210/BFT-UI-REMOTE-RESTORE.json`, SHA-256 `bf247589475e9e80f3a5b1fdfd408ef8eef5071cdf1b19af3504c72070ee7cf4`. Native host evidence restore is recorded in `NATIVE-REMOTE-RESTORE03.json`, SHA-256 `409a7afd14135cea4a48c9926525b08a15697b0a182a2bd88a5ef1bbe77555d6`.

The original Mac QA transport container has SHA-256 `108a9f1835443fbdb9c5050ad7d92a6c28052d17499ef9e0dc167d2392763b5b`. It remains as a verified member of encrypted archive `dev_archive_crypt:evidence/notebook-hebrew/20261210-sync-macqa-d2f85ca0-f0b1de97/notebook-macos-qa-evidence-f0b1de97-d2f85ca0.tar.gz`, archive SHA-256 `a1774d54030cbba77af947bf036dd0757db6f9eb9ad05a3229be2eaf9848e19e`. Existing result `4dcbc4695e3a26bb0c8fd51542522040c1714156092ec8707baa6b4d7536258c` records successful PUT, fresh GET and full metadata/content verification; closure `1edbb6797ddf92e103346fe3eea0e75982ab99b960bf9194aaf6553d3ae7584a` records absence twice and a free archive lock.

A current read of the existing GCP extracted container confirmed the same 28,610,428 bytes and SHA-256. The Mac1 outer container mtime reflects intake. The GCP extracted outer mtime differs from the archived integer by 16 ns; this is recorded explicitly, and no exact Linux metadata claim is made. Native portable payload and encrypted Mac restore proofs remain intact.

## Active handles and bounds

One exact six-file `lsof -nP -Fpcfn -- ...` probe returned exit1, empty stdout and empty stderr: no observed open handles at the timestamp above. Every file was unchanged during hashing; all are uid501/gid20, mode0644, single-link regular files, flags0, with no xattr names. The successful read-only helper used 17,580,032 bytes peak RSS and 0.55 seconds; it wrote no persistent Mac data. The preceding metadata attempt stopped because this native Python lacks `os.listxattr`; the corrected probe used existing `/usr/bin/xattr -s`, and both outcomes are retained in the receipt.

The initial free-space sample was 5,771,157,504 bytes at 21:39:56.907973 UTC. It is a shared-volume observation, not a reclaim result. APFS allocated-byte sums do not guarantee equal free-space growth because snapshots or shared extents may retain blocks.

## Retention and decision

No deletion is authorized by this report. Root must review exact candidates and refresh file identity/handles before any removal under its coordinated ownership. Preserve all source evidence, manifests, GCP/encrypted copies and application bundles. This investigation does not justify a broader scan, cache cleanup, account change, new upload or removal of raw fixtures. **Actual reclaimed bytes: 0.**

Full evidence: `Evidence/Mac1-Transport-Reclaim-20261210/QUALIFICATION.json`.
