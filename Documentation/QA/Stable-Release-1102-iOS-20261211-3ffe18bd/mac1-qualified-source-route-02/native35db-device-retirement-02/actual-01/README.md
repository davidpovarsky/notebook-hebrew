# Exact 35DB retirement02: refused before deletion, full return

The one granted phase entered Mac1 at08:05:24.637865 UTC (outer95292/PG95285, worker95304/PG95303). It refused at08:05:28.248881 before any delete intent or command because the newly added no-follow target-parent walk could not open the DCIM component of the bound internal photo-preview target.

| Evidence | Actual value |
| --- | --- |
| Source | 3b8f7f645fd94289f9c65bd797760b4a81a5a078 |
| RESULT | eedd4f1475a304de0bd68f32078e0d24b410751d53da5de5dc1dc1c0b2f367f8 |
| Timely physical return | ce513d026a0c8cc409e85db64e2d1bcbbd12100e33c19e2ad903fac59f172036 at08:05:35.486820 UTC |
| Provider | job_7d8063a31d03, natural exit0 at08:05:35.788876 UTC |
| Original deadline | 08:07:22.718348 UTC |
| Closure | 24 recorded PIDs/23 groups absent twice; all three authentic locks free twice; known GCP children naturally terminal and absent twice |
| Deleted devices | 0; deleteDispatched=false |
| Current exact device | Still present, Shutdown, same lastUsedAt |
| Free disk at physical | 5,721,292,800 bytes; no reclaim attribution |
| Current operation scopes | Mac0, GCP0 after natural provider terminal |

The six-row metadata has only one target containing DCIM: data/Media/PhotoData/MISC/PreviewWellImage.jpg points lexically within this device to data/Media/PhotoData/Thumbnails/V2/DCIM/100APPLE/IMG_0006.HEIC/5005.JPG. The exact observed row and the code-to-error mapping are retained in REFUSAL-SOURCE-DIAGNOSIS.json. No new diagnosis or target-content read was run.

This attempt imposed target-parent existence while checking for symlink-parent escape. It did not establish retirement eligibility or reclaim capacity. The worker's protectedRetentionVerified flag remains false because it did not reach the complete before/after success route; the physical receipt preserves that distinction and only attests to the immutable native/previous receipts and returned process/lock scope.

All prior attempts remain unchanged. Any narrow dangling-target correction belongs to separate reviewed source and a new runtime grant. No automatic retry, simulator action or successor occurred. Raw receipt copies are byte-exact in native/ and indexed by ACTUAL-CUSTODY.json.
