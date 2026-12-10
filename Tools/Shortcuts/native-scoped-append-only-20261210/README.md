# Append once to the existing synthetic Note — source preparation

This is a new, separate QA-only workflow. It does not rerun or modify Create/Append v4, comparison30, shipping172/Resume4, the compiler or Notebook. No Create, Notebook action, ACK, settings change, deletion or workflow recursion is present.

## Evidence and two distinct preconditions

Actual comparison30 returned1496bytes at20:47 UTC: the whole-Note Markdown path was empty, whereas the original shipping Body projection (shown as Content natively) returned the unescaped CREATE marker plus a trailing LF, with CREATE1/APPEND0. This confirms a QA input-projection difference; production172 already uses the original Body projection.

The independent native preflight must establish exact Note p67, folder p42, count1, exact title/folder and raw121byte HTML SHA b19f9214c6085a199ca98bc766f1a20608fd5ece30d68ed820147225e6d99f80. These are real scripting IDs and raw Notes HTML; they are not serialized as guessed AppEntities and the Shortcut does not claim to compute that raw HTML hash.

Inside the workflow, the full unique title Contains query must return exactly one candidate. Exact title and folder gates precede Body access. The graph then compares the precise observed Body-projected Markdown, without trimming or normalization, and requires CREATE1/APPEND0. The native HTML and Body-projected Markdown differ: HTML includes the title/div markup, whereas the observed Markdown contains only the body marker and LF. The separate guards are explicit in native-provenance.json and ONE-DISPATCH-CONTRACT.json.

## One write and fresh readback

After all preconditions, Get Variable passes the single native Repeat Item as an ActionOutput to the already native-authored Append carrier. Only that carrier's UUID and target output UUID/name change; its descriptor, exact literal APPEND_ONCE input and native parameter shape remain intact. The native editor must show the actual target Note link and Append operation before execution.

The first loop contains at most one candidate and exactly one Append. It ends before a second native Find. The postflight repeats count1/exact title/exact folder gates on that fresh result, uses the original Body projection and requires CREATE1/APPEND1. Its returned observation still requires independent direct p67 ID/body readback; it is not a Notebook commit or ACK.

## Required native gate

notes_sync owns native import and any run. Wait for ZIP55 physical closure, import only this distinct exact basename, verify UUID/action count, and inspect both Find predicates, metadata/count guards, Body/Content tokens, Match inputs/counts and the actual Append target/literal. Before one dispatch, perform the independent exact ID/raw HTML preflight and create the durable one-dispatch journal. Existing markers, different bytes/IDs, scope ambiguity, unresolved target, an unexpected permission request or failed native field gate prohibit the write.

Dispatch at most once. Immediately retain any returned bytes and exact hashes in permanent regular files. Timeout, cancellation, empty output or failed postflight are uncertain outcomes: preserve evidence and inspect p67; never automatically rerun or create another note. After the fresh graph readback, independently read the same p67 directly and the complete exact p42 scope to establish one note and exactly one copy of each marker.

Native execution is NOT_RUN at preparation. Graph tests, compilation and signing are structural evidence only.

## Actual compile/sign preparation

Source4f156cc3014b79d9134198ef09f1d10727cd166f (SHA3645543d41f78a5ba47d91fed50cd767019250585df6db7003e7645c22a91622) compiled67 actions. Approved Cherri174bd actual job job_03886b0c16ab4465882c77a1b37d913b ran20:55:46–20:55:52 UTC: compilation, three graph tests and signing all exited0; recorded GCP children538180/538190/538192 were absent after wait. Signed28,353B SHA c16d24ec1ee29b14e708da60813883f0749bd0849500d5a91308f77b71dd688c; unsigned56,041B SHA29b7adfabe6a41c6761f04834b17c67b5d849bc593a977832cc1be69309b5f1c. Closed RESULT SHAb4e51ae80f9c82d060ce50e8a52ed30e8e9d5b180058c4d06107989cd88dad6e. Native import, field acceptance, append and independent readback remain NOT_RUN.
