# Read-only marker representation diagnostic

This separate25-action QA workflow observes the one synthetic note created by the single native v4 attempt. It cannot create, append, delete, save files, invoke Notebook, change settings, or retry the write.

The v4 native run at19:34:09–19:36:39 UTC stopped at the pre-Append create-marker count guard. Independent direct native readback at19:37:30 UTC found the exact synthetic title, CREATE marker once and APPEND zero times in the newly created note. Native HTML SHA256:0c83456dc86a5d3155d22a96fa67f73738f43e8e19509061e6ad64aad7c24515. Native receipt SHA256:f5429d4ad31953adf6fdef6c636ecce4c569b624d2b3cb203d0b9ef864cf6fda. Those observations do not establish why the Shortcuts Match guard failed. No Append or v4 replay is authorized by this diagnostic.

The native Find Notes predicate uses Contains over the complete unique title NBQ edd324e7 04 Outbound text. Exact count1, exact title and exact synthetic Probe folder are checked before any body read. It uses a native Note entity, never a fabricated entity mapping from a scripting database ID.

Make Markdown receives that captured Note. Both native Match actions use the same exact literal marker, case-sensitive flag and Markdown token-string input as v4. Their actual outputs and counts are returned with explicit labels. The Make Markdown result is included between scope-specific delimiters without replacement, unescaping, trimming, regex changes or a success gate. A zero count is data, not permission to write.

## Native gate

The Notes/Shortcuts GUI owner must first verify the imported name/UUID/count, exact native predicate and nonempty count/title/folder guards. Inspect Make Markdown input and each Match pattern/body token before one bounded read-only run. Capture the returned output bytes to a fresh owned file, preserve the full file and SHA, then inspect the delimited Markdown and actual count/results. Do not normalize the diagnostic into a PASS. Preserve all old v4 artifacts/workflow and the new native Note unchanged.

This graph uses no Save File action or file-list CLI output; it returns plain diagnostic text using the already observed text-output route. Compilation/signing/graph tests remain separate from native acceptance. Shipping172, Resume4, compiler/SDK and public catalogue are unchanged.

## Actual compile/sign receipt

Source e70b4698c8249133be4916b754b7d83fa3e8b4c6 / SHA256 0dbd3b131d7163814832b65d83d9524702909c2793bcb1dbb8a5addb6214a4f8. Actual GCP job job_2f8c6a167bc9 at19:41:44–19:41:49 UTC passed compilation,3/3 graph tests and signing via approved174bd. Signed25,217B SHA256 c7ef551915f63ec3017260784ea9f74beaa0a9b9df5edd59932b7ff430714470; unsigned SHA256 8f60714f84cbc8d90e49bef0ff0a70ff9656f96e6764cf29eeb1f82f387bdc0b. All recorded GCP child processes are closed. Native import/run remains open.
