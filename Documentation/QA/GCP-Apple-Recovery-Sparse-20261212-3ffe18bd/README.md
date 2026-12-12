# Exact Recovery working-copy qualification

Status: read-only qualification complete; sparse exclusion NOT_RUN and not authorized. The working copy remains intact.

The single bounded GCP read ran from 2026-12-12T17:45:34.523573+00:00 to 2026-12-12T17:45:41.601819+00:00 and returned natural exit 0 in 7.3 seconds. It created no persistent files. The full returned output is preserved separately from the structured provider envelope.

## Qualified scope

`/mnt/development/projects/notebook-apple-evidence-delivery-3ffe18bd/Documentation/QA/Notebook-Apple-Native-Recovery-20261211`

All 3,218 regular files matched their exact HEAD Git blob and mode; the scoped index matched HEAD, status including untracked/ignored paths was empty, no symlink or special file was present, and every regular file had nlink 1. Both complete holder/mapping/command-reference censuses had zero matches and zero errors. Target metadata and Git configuration/index bytes remained equal before and after.

HEAD `81ddfd2830dbee72256df6cdfd2d948660eb0361` and subtree `1444658d1bb09b85bfc6d5d96c1781f8cae38244` were read back through GitHub API. The remote branch matches the local branch, and the immutable commit → Documentation → QA → subtree chain matches. This establishes published Git custody; it is not a fresh download of every remote blob.

Observed allocation was 58,761,216 bytes over 3,327 unique inodes, including 58,294,272 bytes in single-link regular files. Logical regular-file length was 49,503,661 bytes. No reclaim has occurred or is credited.

## Retained reversible option

The worktree already has local non-cone sparse configuration. `SPARSE.before.txt` is the exact 13-byte current pattern file. `SPARSE.proposed.txt` preserves it and adds only the anchored exclusion for this one Recovery subtree. `PLAN.prepared.json` records the exact Git command, owner identity, fresh checks, preservation conditions and rollback. No force, branch change, Git object removal or shared configuration change is authorized. This is a command plan for Root review, not an admitted mutation controller.

Rollback restores the prior complete sparse patterns at the same HEAD and verifies the 3,218 Git blob/mode identities. It requires fresh capacity and authority; it must not overwrite later unique work or run automatically after an uncertain partial result.

Git's documented `set --stdin --no-cone` interface accepts the complete newline-delimited pattern list and uses worktree-specific sparse configuration: https://git-scm.com/docs/git-sparse-checkout . Existing non-cone configuration is retained; no migration is proposed.

## Capacity and limits

The read measured 610,918,400 bytes free before and 610,930,688 bytes afterward on the 258,906,374,144-byte filesystem. These are concurrent filesystem observations, not space reclaimed by this read. Root kept the checkout intact while the original compile route uses its fresh guards. No compile or Archive floor changed.

Apple, Storage and Root released current exact-path consumers. These statements are dependency dispositions, not mutation permission. Future exclusion must recheck live ownership, exact file state and complete holders. No Mac, compile, archive or product operation was performed.
