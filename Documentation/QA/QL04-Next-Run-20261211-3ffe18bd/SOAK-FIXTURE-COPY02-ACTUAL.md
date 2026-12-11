# Fresh original 1043-file soak fixture — actual copy accepted

This is file-only staging. No app, GUI, Notes configuration or soak was started.

The one authorized copy ran on Mac2 at 2026-12-11T10:23:14.484926Z and completed at 10:23:15.192219Z (0.709894084 seconds). It copied 1,043 files, 60,794,019 logical bytes, to the new isolated library. All source and destination content hashes and modes matched; every corresponding destination inode differs from its source. The original accepted golden library is unchanged.

| Item | Exact identity |
| --- | --- |
| Source library | `/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-5f215a58-35aa-476b-b3f3-5e45277adf96/library` |
| Fresh isolated library | `/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-soak-2h-3ffe18bd/library` |
| Mac receipt directory | `/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/soak-fixture-1043-02` |
| Actual result SHA-256 | `56ebb6c1993a442087b4dc6d76487847ce6e1e09212fb1a93ab2592f23b23eff` |
| Manifest SHA-256 | `1a5f839ceb528f26b89cf9a6bddf2b9c37b7ad55e0ff3ede945ed4f65bdc40ec` |
| Isolation proof SHA-256 | `ab7c7e9f77b1ef1b729c369be0eeab636556d53ab0dce732d4aedf3e0ea7fc7f` |
| External physical closure SHA-256 | `412b6f8cdb6d5988cc6e97c34897671c7ce90f4225ad8573a0626637a75a746b` |

The actual controller/group 20209 and recorded children were absent in both independent observations at 10:23:47.419439Z and 10:23:49.542315Z. The 128 MiB new-disk / 0.25 GiB RSS allocation is returned. Retained files remain charged: 64,757,760 allocated file bytes and 64,888,832 tracked new allocated bytes. Peak observed own RSS was 23,691,264 bytes. Latest disk was 28,238,385,152 bytes free, RAM 58%, pressure 1.

## Original conditions retained

The root grant `msg-f031d482cd1642a4ae4c2915b2e72cbf` admitted only this 60-second file copy (50 active / 10 closure), with the original 128 MiB / 0.25 GiB own forecasts, 4 GiB disk / 2 GiB RAM OS reserves, and the then-current conservative Inspector 6 GiB disk / 3 GiB RAM forecast. The previous Cherri scope was retired only after the root read its actual physical and lease handback. Entry observed pressure 1, 28,307,812,352 bytes free disk and 9,792,525,434 bytes estimated available RAM; required values were 10,871,635,968 and 5,637,144,576 bytes.

The expired first start window and subsequent resource refusal 01 are preserved unchanged in the preceding evidence commit. Neither copied files nor launched the app. No partial overwrite, hard link, source mutation, download, build or service action was used.

## Next accepted scope

Recovery200 had already passed: 200 actual cycles, 180 normal and 20 forced-after-save closes, result 757596b8 and external physical closure 8adb3094. Its evidence remains separate from the long-soak cohort. The native-quality worker owns the cumulative 2h → 8h → 24h producer extension; the accompanying review is source-only. All phase plans must bind the successful 02 manifest and isolation receipts. Root admission remains separately required for every finite observer. No 2h, 8h or 24h native elapsed credit is claimed by this staging or source review.

Existing QL04 and STRESS tasks received the actual Recovery200 milestone once (Asana stories 1221410484930541 and 1221410285205011). Neither task was completed; unmet soaks, S11 and full 54-scenario acceptance remain open.
