# Callback BFT03 admission refusal and BFT04 source-binding correction

BFT03 did not reach package preflight, dependency copy, compiler or native test execution. At 2026-12-11 06:55:08 UTC the unchanged observer correctly rejected the new c220 source because its static SOURCE literal still named f0. The source/manifest/phase plans had been rebound, but this additional identity constant was missed. The strict equality guard was not relaxed.

Actual BFT03:
- Provider job: job_2291b204c03d, FAILED / exit 1.
- Wrapper44921/PG44921 exited at06:55:08.943218 UTC, elapsed0.125698333s; provider whole duration0.29s.
- Launcher44920/PG44918. A controller PID was not recorded before the assertion; none was inferred.
- LAUNCH-RESULT SHA3c91532e2201f9622b5befb41b1872563246acaea8bdaed29d78356eba2c4c0c.
- No PREFLIGHT, CACHE-COPY, BUILD-RUN or normal RESULT was produced. ADMISSION-REFUSAL.json records this boundary explicitly.
- Refusal SHAa84bed76b5c3ab16fca30a324c9175972d0952030ab83cc79566e937a1edba8a.
- Physical closure SHAe4edc45be568a83d4b105eebe8d7bdfb2fedacde87ac0d75e620ec0deea7b7ca: both known PIDs and both owned groups absent twice, operation lock free and new workspace lock absent. No signals or foreign process action.

Root explicitly authorized one new isolated observer copy with exactly SOURCE f0-to-c220, consequent plan/controller/launcher bindings, and fresh admission for BFT04 after actual fit. Native callback execution remains a separate admission.

## Exact narrow correction

The original shared observer remains byte-identical at SHA6b57d12ac6923e4e1bf1c1edcc4766a0cf961b921393bd6b787b9c339cbf14d0. The new isolated observer SHA39aafd54f10bd939a0aae2c065ec9f61123609e6c32643d8c16a0841a369973a differs only in this literal:

```diff
-SOURCE = "f0b1de974750e5430bdfc747a3568e60aaba4f57"
+SOURCE = "c220bde4c2043c4e8a34d4f7d34c50f958bbbd9f"
```

The original equality guard, all observations, deadlines, resource checks, unavailable-state handling and physical-closure semantics remain unchanged. Inverse substitution restores the complete original observer bytes. No product or test-source bytes changed.

The new source stage is:
`/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-callback-source-v5-c220-04`.

| Binding | SHA-256 |
| --- | --- |
| Observer | 39aafd54f10bd939a0aae2c065ec9f61123609e6c32643d8c16a0841a369973a |
| Prepared plan | d797e7a974d6516c55199d740c311564513a435544452de1f2c8412b67166c71 |
| Controller | 3ca606453e561d39fac0a6d3882a42f62034b93a7b8aa105bc4a660f15f39e03 |
| BFT04 phase plan | 613da30e77cc57abb998b9d05907642a88085c45173ff63499165d63ea2ceeca |
| Native phase plan | f5fcc162bcb2408bfd174593d227183de4e6768d35f08ecee1e5bcbf906c0a1d |
| Prepared launcher | 2c6ab7c62a8ef49e0c9df31166f90a6049ef35998f726eb63640eb1d5f25cbb5 |
| Binding diff | 6087423d46259dfde7ac3fd14cb2083c7b74f2efcc5f9e206f6078c1054a456f |
| Stage receipt | 8f96a0eca3c025cc0744352915f91e9ba56752c3bcd1331517bdf7070719d45d |
| Complete identity chain | 6fc3b894e0cd27d3630fd2a596454f270035c2bf8877c0eeb770df9a0aec035f |

One complete pre-dispatch identity check verified all710 staged input bytes/modes; source manifest a68d29d8; unchanged callback4f0350; observer SOURCE; prepared/phase source identity; controller, observer, phase and launcher hashes; and the prior actual physical closure. No new helper tests or runtime acceptance were claimed.

## Actual BFT04 entry

Root delegated the precise fresh-admission write to this owner. It was created at07:00:22.614915 UTC with absolute deadline07:30:22.614915, SHA17c3a695dec7dcb99f690abb9661c260d0974a662cc07cfe25573b02dbf1b233.

Actual fresh disk was13,798,858,752 bytes. Memory availability was49% of16GiB, a rounded8,418,135,900-byte estimate, pressure1. The unchanged fit check required6,610,223,104 bytes disk and5,905,580,032 bytes RAM, including:

- Own BFT3GiB new disk/3GiB RAM, original OS margins1GiB/1GiB.
- Prospective original sign/export2GiB/.75GiB.
- Root/observer metadata128MiB/.5GiB.
- Still-pending finite Apple import32MiB/.25GiB.

No existing peer allowance was silently dropped. Original command1500s, whole1800s, closure180s, jobs2, generic iOS Simulator architectures and exact four pins remain.

Provider job job_4d38a7a7c459 was dispatched once. Actual controller46420 entered07:00:44.893419; launcher46418/PG46417, wrapper46419/PG46419. Managed build46477/PG46477 started07:00:48.503085; actual Xcode child46482 was observed at07:02:32. The original eight self-contained source repositories/checkouts were copied; four shared package repositories were reused unchanged. No compatible compiled product or prior failed bundle was claimed.

As of the retained07:02:32 observation, the actual compiler was building dependency modules for both original simulator architectures. There was no terminal result and no native test dispatch. This is a dated entry observation, not a claim that the job continues indefinitely or has passed. Subsequent actual result/product/physical-closure receipts determine acceptance.

Both attempts and their original outputs remain. The selected receipts are mirrored byte/mode-exact; mirror manifest75d738920b2e700ac5d5dc6e2dbc6013203c68db08cbc8ec1e61d1432a48cae2. Original app four-case acceptance is unaffected. The exact two existing package callbacks remain open until a qualified test bundle and separate native execution produce2passes/0failures/0skips.
