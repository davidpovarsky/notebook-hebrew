# Relative WebArchive resources

A relative percent-encoded image reference could fail to match a WebArchive subresource whose absolute URL contains a literal space. The importer kept the image bytes as an orphan at the end of the Markdown and replaced the intended inline image with alt text.

The fix preserves literal and resolved-absolute exact lookup priority. The existing unique percent-decoded fallback now considers both the literal reference and its fully resolved URL. Distinct matching resources remain ambiguous; another directory's matching basename is never used. There is no resource fetch, and the original archive plus every image resource remains retained.

## Actual native evidence

- Baseline e669b9be650832b3a27521e28857164cde53d609: original product unchanged, four new fixtures executed on Mac1 at 18:44:20–18:44:55 UTC. The placement case failed its two assertions; the three exact-priority, ambiguity and directory controls passed.
- Candidate 873bd530f9f11491640147bac25d73e203d8df55: four new cases plus four original whole-archive, unsafe-content, conflict and RTL table cases passed once at 18:50:18–18:50:22 UTC.
- Original NotesSyncKit package, all 37 source/fixture files and exact SwiftSoup 2.14.4 revision 8397a860c6955924b584c50c5265c6aac0970015 were verified before and after native execution.
- Independent closure at 18:51:18 UTC found controller, resolve and test process identities/groups absent, original sources and dependency unchanged, no owned native process references and the shared workspace lock available. Future owned RAM/NEW returned to zero.

Raw results, logs, manifests, finite controllers, original dependency and physical closure receipts are retained. The native process lifecycle imports the unchanged original Context9 ownership functions at SHA256 ae9e8d5200ecc56b0c02e786c1675c01aff43d870b8f6488af0832a0008272d4. The private WebArchive workspace uses the original mac-storage workspace lock and independent live capacity gates for each phase.

This acceptance covers the original conversion component. The broader S12 live Notes export, current-app import, durable ACK and end-to-end rich-content comparison remain open.

## Merged source acceptance

PR20 was normally merged into feat/notebook-pro01-gilad-v3-20261213 at 74551073486173588a236a598db3ade404d9a39c. All 37 source postimages equal the validated candidate. The first two postmerge admission checks refused before Swift because free/inactive/speculative memory was below the original 11 GiB gate; both zero-test results and independent controller closures remain retained.

After a real host load change at 19:08:45 UTC, the unchanged gate admitted postmerge03. Exactly the original eight selected cases passed at 19:09:31–19:09:34 UTC. Independent closure at 19:11:04 found all controller/resolve/test identities and groups absent, dependency/source unchanged and the workspace lock available. No resource threshold was reduced. The source and cache were retained; the next disjoint attachment-identity baseline was staged only after that closure.
