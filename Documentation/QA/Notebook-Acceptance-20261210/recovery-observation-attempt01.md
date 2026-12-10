# Recovery200 attempt01: preserved observation failure

The first actual Recovery200 cohort failed before any edit, save, background,
restart or forced termination. It verified **zero cycles**. This is an observer
failure, with no established document-open or product failure.

## Source and actual scope

- Product: `f0b1de974750e5430bdfc747a3568e60aaba4f57`.
- Failed runner: `2e12b2966b28e464f98e0739a90509e24c0cda381752ea49375b4455da2916c9`.
- Actual interval: 2026-12-10 19:51:14.147126–19:51:24.708922 UTC.
- Controller/app/AX child: 9140/9156/9167, all physically absent twice afterward.
- Mac evidence root: `/Users/m1/builds/notebook-sync-quality-d2f85ca0/evidence/mac2-recovery-200-03`.
- Original RESULT: `attempt-01/RESULT.json`, SHA256 `83435a4bffcd113ee5001001b98298723878fbad7c9cc4efaf73bfaa3f7677a6`.
- Physical closure: `attempt-01/PHYSICAL-CLOSURE.json`, SHA256 `ae3e631a83250e3e8ee972c08783ffbfd4f26c3d26844bdb6a6c74e5ddb16907`.

The original command file contains four `windows` queries followed by one
`open recovery-he.md`. Its SHA256 is
`293e8325f0e807e332b3ad83aed5e5d586f77a1e7f0627afdf43554dbb6f5120`.
The log contains only the initial main-window readiness record. Original `open`
does not emit an acknowledgement, so this absence establishes neither success
nor failure. No post-open screenshot or exact body observation was obtained.
Both synthetic source documents remained unchanged. The observed peak combined
RSS was 285,802,496 bytes; five resource samples recorded pressure 1 and zero
swap, with no sampler gap in this short run.

## Source-bound diagnosis

Original `DebugRemote.swift` SHA256
`f5ce23ee419b95e92cc60e68a2c5ff7f9039cc279c1f33015dd79744144558bd`
appends relative `open` filenames to the first workspace location. Original
`Workspace.swift` SHA256
`0ae124c3fcc354676b9cd07056be76e6bdfcfa6af2a524109620c6fcf2fe6f51`
sets that location to the explicitly supplied `-NotebookLibrary` path. There is
no demonstrated path-resolution defect and no path/source change is justified.

The first native System Events text read selected the exact numeric PID 9156,
rechecked that index, then read the document text area. Its six-second child
limit expired. `run(check=False)` permits a nonzero exit result but does not
suppress timeouts. The timeout escaped `wait_text` immediately, so its existing
twenty-second readiness window never performed a second read. A narrowly scoped
unified-log read returned an empty result; no TCC or security cause is established.

## Minimal successor

Successor runner SHA256:
`f2663e2abb31df122a83963c9eecd3dd6edbf735a7a2e7b387390b83f5968890`.

The child retains the original six-second cap and exact owned-group
TERM/wait-two-seconds, then KILL/wait-two-seconds cleanup. Only a timeout whose
child termination was confirmed is given a distinct exception type. Only the
read-only `wait_text` observation catches it. Each new read receives at most the
remaining time in the original twenty-second window; exact text returned after
that deadline cannot pass. Timeout observations are retained immediately. Any
uncertain cleanup or other read error remains fatal and is recorded.

No open, edit, save or other mutation is retried. Source, assertions, expected
document text, signing, child cleanup and the hard cohort limit are unchanged.
The original failed attempt and immutable runner remain intact. This successor
has **no native runtime acceptance** until a separately admitted actual cohort.

The focused mocked validation has two passing cases: timeout then exact body
after confirmed child closure; and uncertain child cleanup remaining fatal
without a second read. Receipt SHA256:
`980a21db7d194f4421b11132dcc4b36ae09ef0db6ab333746a87efb6d8bf2113`.
These checks have zero Apple/application acceptance credit. They are retained
as `runners/recovery_observation_preflight.py` and
`runners/recovery_observation_preflight.json`.

## Independent sidebar handoff

The closed PDF/1000-document capsule remains immutable at
`/mnt/development/projects/notebook-native-evidence-d2f85ca0/mac-pdf-scale-20261210/fresh-extraction`.
Its original Mac dispatcher is
`/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-5f215a58-35aa-476b-b3f3-5e45277adf96/commands/pdf-scale-02.commands`.
The original source inspector includes `rows`/`clickrow`, which can materialize
cells. A genuine native search/wheel baseline is therefore required before
attributing the observed sidebar gap to the product. The qualified row-990
screenshot, early excluded screenshot, raw logs and exact library were handed
to PRO-01 with instructions to copy into its own scope and obtain fresh native
admission. Handoff IDs: `msg-aa4d188dfe124cb5812cc3121e328875` and
`msg-3211bdd30665401fa4100d39ff5cf930`.
