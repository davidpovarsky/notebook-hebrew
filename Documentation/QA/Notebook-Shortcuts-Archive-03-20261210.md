# Shortcuts archive phase03 — actual quota failure, 10 December 2026

## Outcome

The separately admitted phase ran once on the original Mac2 account and original archive helper. Its first PUT failed with Google Drive403 RATE_LIMIT_EXCEEDED while resolving the original Development Archive root. The controller stopped immediately after the helper returned exit2. There is **no verified remote object or fresh GET receipt** for either capsule. This does not change the earlier five accepted archives.

| Capsule | Bytes | SHA256 | Actual phase03 result |
|---|---:|---|---|
| v4 and raw export source evidence | 80,380 | 5e9978dfde767e16026281920fa1d06fd6e08d4ae651eec18f6118f97158252b | First PUT failed; no GET |
| Marker comparison source evidence | 69,332 | 2c36f5b8728fc2e33899d610096542d27bd3df0f6dae9ef6a33ff337067c1a24 | Staged and hash-verified; PUT/GET not attempted |

Both immutable original capsules and staged copies remain. No source or remote object was deleted. No account, OAuth client, remote route or helper configuration was changed. The original helper's own fixed rclone retry options are visible in the retained command failure; the controller issued no additional PUT, phase restart or fallback attempt.

## Admission and bounded execution

Root admission SHA2562a74df815dfb7dcf754b5933e33b6d52808b105a993a668a9e09013870397071 binds the exact runnerc988dbfc80458e053dec0aaa5e6809acc24e585dbd2254f6843511b04d54cda3 and PLAN5f15d3ed2fad575da38003a2152472aa3a88c019beee5bde2eb185e040ddd49a. The absolute phase ran from20:35:39.205462 with an unchanged20:45:39.205462 UTC deadline,64MiB new disk and256MiB RSS, including15seconds reserved for closure.

Fresh outer entry at20:36:21.254100 UTC measured20,803,211,264B free disk,70% free memory on17,179,869,184B physical RAM, pressure1 and zero swap. The required disk floor including peers was17,426,494,259B; required available RAM including peers, own allowance and OS allowance was10,200,547,328B. Both passed again immediately before stage/launch. The runner's original additional resource guards also passed.

All six staged files were independently hash-read back. Exactly one runner was launched at20:37:12.235869 UTC as PID/PGID13741. Actual staging Sentinel job was18d4b277fe1f4bf89f6356ee48cfcf0f. The runner ended after4.299seconds,97.381seconds after the fixed phase start, with FAILED_RETAINED and controller exit1.

Sampled peak owned RSS was109,789,184B. Sampled workspace size was172,082B; retained final files after closure were177,699B. Zero capsules reached verified status. These measured values are not new performance acceptance claims.

## Physical closure and retained proof

At20:38:40.543077 and20:38:41.636438 UTC, runner13741, helper13746, child13748 and helper process group13746 were absent. The operation lock was reacquired and released. The resulting closure receipt records all owned processes absent twice; no unrelated process was stopped. This lane released its queue and resource reservations after that evidence.

- Actual RESULT.json SHA256:76b22ebafe093d78ca2f0c6c5273df1911e330a8fdbb5a866a1a5221b8a22c84.
- PHYSICAL-CLOSURE.json SHA256:b3ba74df474808fca717c706f82875e144e385ae1641c80de306e7aa09a46f67.
- First PUT stderr SHA256:173591b098ab723d18abb57ff9acb964d1e2b0822e058e8f26f2e48b8122fbe7.
- Closed transfer manifest SHA256:d5c50aec30421b49f4f76cc2e762ffc80646f13f0d14840e0e74a343eb57c5bb.

The closed Mac phase is retained at /Users/m1/builds/notebook-shortcuts-archive-d2f85ca0-03. Fifteen closed files totaling27,987B were independently restored to /mnt/development/projects/evidence/notebook-live-controls-d2f85ca0/archive-queue-03/native with exact hashes, modes and mtime; source UID/GID were recorded rather than applied across hosts. The two original capsules were not duplicated in this receipt transfer. Curated receipts and unmodified failure logs are under Evidence/Shortcuts-Archive-Refresh-20261210/Native-03.

This Mac-to-GCP evidence transfer is not a successful encrypted remote archive PUT/GET. The remote durability gate for the two capsules remains open because of the observed external quota refusal. The earlier19:12 quota failure remains separately preserved. No additional retry has been scheduled by this lane.
