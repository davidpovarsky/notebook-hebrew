# Scoped native raw WebArchive export — 10 December 2026

This is a separate QA-only workflow for scope `edd324e7-2d29-453a-8f02-740d0aff92e7`. It does not modify the original Sync172, Resume4, their catalogue, NotesSyncKit, the compiler, Notes contents, Notebook preferences, or any ledger.

## Source and data path

The first 41 actions are byte-for-byte equivalent action dictionaries to the current inventory v2 scope implementation, which has one recorded actual native run with count3, three distinct exact titles and the exact synthetic folder. The Find Notes native comparator is **Contains** over full unique titles with **Any**; exact count/folder/distinct-title postvalidation is mandatory before any content conversion.

The next loop reuses the same captured native Note entities. The original shipping Get File of Type (`com.apple.webarchive`), Set Name and append-to-Batch-files action dictionaries and stable UUIDs are unchanged. Only the filename Text action replaces the application's reserved basename with the already scoped exact title plus `.rich.webarchive`. That Text action handles filename metadata, not file contents.

After a three-File-item guard, the native Save File action receives the File collection directly. Ask Where to Save is enabled; overwrite is disabled. No path, folder bookmark, or default target is embedded. A second count guard checks three returned items. The final text receipt says native file readback is required; it does not declare content fidelity or successful persistence.

The Save File parameter carrier is pinned to the approved compiler's actual Apple runtime snapshot. It uses WFFileParameterState for WFInput and boolean states for Ask Where to Save and overwrite. It must still be inspected in the imported native editor.

## Recovered evidence and limits

The old 49-action native export observed two converted/renamed file items but its multi-file CLI output did not return bytes or exit within 45 seconds. That failure remains in `Documentation/QA/Notebook-Mac-Native-Matrix-20261206.md`. This adapter does not use that CLI file-output path.

The prior native74 proof used direct app commit without file staging. It verified two original native WebArchive files and a PNG in its isolated app destination, not this standalone Save File sink. Earlier v7 evidence separately records a native local staging picker and file readback. Exact source receipt hashes and primary action metadata are retained in native-action-provenance.json.

Compilation, signing and graph tests do not establish native execution acceptance. At source preparation this workflow has not been imported or run.

## Required native gate

1. Preserve all failed and installed previous QA workflows. Import this distinct basename and verify its UUID and 61 actions.
2. Inspect actual Find Notes Any/nonempty full titles and the exact count/folder/three distinct-title guards. Preserve the known inventory proof; do not credit structural parity as native field acceptance.
3. Inspect the Get File of Type input as the native Repeat Item and type as com.apple.webarchive; Set Name must consume its File output; Batch files must collect the renamed File objects.
4. Inspect Save File's File collection input, Ask Where to Save enabled and overwrite disabled. Create a fresh empty owned output directory before running, then select exactly that directory in the native save picker. Stop on an unexpected destination or permission request. Never save over an existing collection.
5. The GUI owner may execute one bounded run only after all gates. Preserve partial results and uncertain outcomes; do not automatically retry after a timeout or cancel.
6. Independently inspect the actual three files with inspect_exports.py and record their byte counts/SHA256 values, WebArchive plist structure, main HTML and resource hashes. This read-only script never rewrites raw bytes.
7. Independently compare the real table/multiple paragraphs/styles and actual PNG resource against the synthetic source evidence. The title containing PDF is a placeholder: its native attachment count was zero. Do not claim an exported PDF attachment without contrary actual evidence.

Expected exact filenames are the three scoped native titles followed by .rich.webarchive. Native return count or shortcut exit0 alone is insufficient. The original Apple-produced export bytes must be retained before any parser/conversion experiment.

## Actual compile and signing receipt

Source commit a5a36f8539d60fe5223eaa7ba0e16ce24b2a9a71; source SHA256 f87ebc5e7037eba9b13820eaeb784468861be84e720ff1d7abbdd9f6dd9012d0. Approved Cherri174bd compiled61 actions, all3 graph tests passed and the signing command returned an AEA1 file in actual job job_164e956b0a64 at19:30:05–19:30:12 UTC. Signed 27453 bytes, SHA256 5ffbaa301926fa1fa94bb18368b0ec27120843f7f2ce6ecc16e519418fb86a07; unsigned SHA256 bb5928d6fbe5831f3fbe9385d1f62dff8e905c56f3acfa3da5ddae9f17cfe8f2. All recorded GCP child processes are closed. This is compile/test/sign proof only; native import/run and raw-file acceptance remain open.
