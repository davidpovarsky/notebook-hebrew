# Notebook full-app dependency admission — 9 December 2026

The complete application resolver passed on Mac1 at Notebook `9e8c6cf6ad866466f006161c493b678e59ad4c32` / original Hanlin `4391d7f2cf0325e3a3aa46482e0bbf9829cb8be0`. This admits dependencies, not compilation, app interaction or release.

## Exact graph and raw representation

Root independently compared all24 raw generated pin records against the original app’s5 records and original Hanlin’s20 records. Their sole shared dependency is SwiftSoup: identical identity, kind, revision and version, with two original URL spellings differing only by .git. The raw app lock retains its original `https://github.com/scinfu/SwiftSoup.git` spelling. The other23 raw records match the original union literally.

The structured admission receipt strips only a terminal .git from comparison-vector URLs, using Python removesuffix. It does not rewrite the real lock. Root initially rejected a direct raw-versus-normalized comparison, inspected the representation difference, independently verified the literal source-to-raw graph, then matched the receipt’s documented representation. ROOT-REVIEW.json enumerates every affected receipt URL; no arbitrary URL replacement is admitted. All24 checkout revisions match the exact raw lock and their recorded tracked status is clean.

- Actual lock SHA-256: `819ab3a6376679e1264ed11ad0a462455a6e0889705b99f0b9b1d06685477b0f`,6486bytes.
- Raw resolver log SHA-256: `9d0dccb653ca4e345541add67c96ef240eefa769e03818a5bf20a708d59665d2`.
- Process-scoped Xcode27.2/27B52; original mac-storage profile `ios-simulator-debug-xcode27.2-f19b6fc7-b`, jobs2,8GiB incremental and4GiB OS reserve.
- Original Notebook scheme/Debug, generic iOS Simulator, resolver exit0. Only the intended app lock changed among2758 transferred inputs. No app compiler ran in this receipt.

[Complete evidence and original checkout identities](Evidence/Notebook-App-Dependency-20261209). Apple Notes retains SwiftSoup2.14.4/8397a860 and iTorahShortcutsKit927141c2. The earlier old-parser rejection stays preserved with its genuine resolver exit0.

## Clean compilation candidate

The real generated lock is committed byte-for-byte on top of `d89e9d2b91ab4c5ceac24b84fb72e1bb3fcc4fd9`. Since the resolver source, the sole production delta is explicit original `.bundledOnly` configuration on the still-inactive inline view; manifests and dependency requirements are unchanged. The compiler must bind its input manifest to the resulting clean commit and retain real results. No component/resolver receipt is a full-app build or UI pass. Raw output is preserved without whitespace normalization; source and structured reports are whitespace-checked.
