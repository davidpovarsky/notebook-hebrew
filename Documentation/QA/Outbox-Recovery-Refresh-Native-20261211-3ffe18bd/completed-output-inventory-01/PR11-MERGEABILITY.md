# PR11 mergeability: source-only diagnosis

The authenticated raw GitHub PR response reports mergeable=true and mergeable_state=clean, with the unchanged c846 head and base2caa. The normalized connector previously reported false. No source conflict is established by that earlier value; the reason and timing of the discrepancy were not instrumented.

Independent Git reads used common ancestor57f8 and both the API-reported base2caa and current authenticated origin/base8f2fb53e. The seven c846 paths have no overlap with the 1,907/2,068 base changes. The four existing product/test/localization blobs on base are exactly their ancestor blobs; the three added QA paths are absent. There are no directory/file path-prefix collisions.

No merge, merge-tree, rebase, cherry-pick, ref/index mutation or product edit was performed. PR11 remains Draft/open/unmerged. The exact response and blob identities are in PR11-MERGEABILITY.json.
