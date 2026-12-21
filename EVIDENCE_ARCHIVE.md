# Evidence archive

This repository holds product code, tests and real documentation only.
Agent evidence, validation captures, QA run outputs and logs are stored outside the code repository.

| | |
|---|---|
| Offload date | 2026-12-15 |
| Branch | `feat/notebook-pro01-gilad-v3-20261213` |
| Last commit that still contained the offloaded files | `b1c6e9f01e657f9d16ea88318ef92a9ced493510` |
| Files offloaded | 20583 (472,835,039 bytes) |
| Server archive | `/mnt/development/projects/agent-evidence/repo-offload-20261215/notebook-hebrew/feat__notebook-pro01-gilad-v3-20261213/evidence.tar.zst` |
| Archive SHA256 | `002610d1292fd4c8c0a2b0b805371c93c34054553fe58f82059ec03f6d006583` |
| Manifest | `/mnt/development/projects/agent-evidence/repo-offload-20261215/notebook-hebrew/feat__notebook-pro01-gilad-v3-20261213/MANIFEST.tsv` |

Restore a file: `git checkout b1c6e9f01e657f9d16ea88318ef92a9ced493510 -- <path>` (history is unchanged), or extract the archive.

Files that are referenced by code, scripts, CI workflows, Xcode/SPM manifests or agent instructions,
team docs (`ai-team`), license/provenance files, top-level guides and every path that exists in the
upstream project were kept in place.

New evidence and logs: write them to `/mnt/development/projects/agent-evidence/<repo>/` or to the
untracked `.reports/` folder of your worktree, and reference them from Asana by path and SHA256.
`.gitignore` and `.github/workflows/evidence-hygiene-guard.yml` enforce this.

`CODE_ATLAS.md` maps describe their recorded reference versions; offloaded evidence paths listed there
are available at the commit above.

<!-- hygiene-guard-v2-20261221 -->
Guard upgraded on `2026-12-21`: `.github/workflows/evidence-hygiene-guard.yml` now enforces cleanliness on both `pull_request` and `push` (blocking new evidence/logs, `* (2).*` duplicates, and new top-level case collisions).
