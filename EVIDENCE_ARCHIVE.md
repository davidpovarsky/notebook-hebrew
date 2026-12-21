# Evidence archive

This repository holds product code, tests and real documentation only.
Agent evidence, validation captures, QA run outputs and logs are stored outside the code repository.

| | |
|---|---|
| Enforcement date | 2026-12-21 |
| Branch | `codex/board02-notebook` |
| Parent commit | `a8982020139530ac6463025c443ba4842a901517` |
| Files offloaded | 4 (1,332,162 bytes) |
| Server archive | `/mnt/development/projects/agent-evidence/repo-offload-20261221/notebook-hebrew/codex__board02-notebook/evidence.tar.zst` |
| Archive SHA256 | `c8dbd9045cf17ea18469ba76a8ce6a53e683f641c77ef55418f385dc014277d2` |
| Manifest | `/mnt/development/projects/agent-evidence/repo-offload-20261221/notebook-hebrew/codex__board02-notebook/MANIFEST.tsv` |

Restore any offloaded file: `git checkout a8982020139530ac6463025c443ba4842a901517 -- <path>` (history is unchanged), or extract the archive.

Files referenced by code, scripts, CI workflows, Xcode/SPM/build manifests or agent instructions,
team docs (`ai-team`), license/provenance files, top-level guides and every path that exists in the
upstream project are kept in place.

New evidence and logs: write them to `/mnt/development/projects/agent-evidence/notebook-hebrew/<task>/` or to the
untracked `.reports/` folder of your worktree, and reference them from Asana by path and SHA256.
`.gitignore` and `.github/workflows/evidence-hygiene-guard.yml` (on both `pull_request` and `push`) enforce this.

See [`CODE_ATLAS.md`](CODE_ATLAS.md) and `.github/code-atlas/current/` for the live repository catalog.
