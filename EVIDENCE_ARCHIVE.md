# Evidence archive

This repository holds product code, tests and real documentation only.
Agent evidence, validation captures, QA run outputs and logs are stored outside the code repository.

| | |
|---|---|
| Enforcement date | 2026-12-21 |
| Branch | `integration/notebook-editor-source-closure-20261211-5d1c1ec6` |
| Parent commit | `a9123dc1e41cc1429c2976aa7429b8d75c6f5692` |
| Files offloaded | 2525 (53,130,628 bytes) |
| Server archive | `/mnt/development/projects/agent-evidence/repo-offload-20261221/notebook-hebrew/integration__notebook-editor-source-closure-20261211-5d1c1ec6/evidence.tar.zst` |
| Archive SHA256 | `2824bd93c9dccf5aa6947a35a3ba19afad35d9b76d242b0d699fdb2646301005` |
| Manifest | `/mnt/development/projects/agent-evidence/repo-offload-20261221/notebook-hebrew/integration__notebook-editor-source-closure-20261211-5d1c1ec6/MANIFEST.tsv` |

Restore any offloaded file: `git checkout a9123dc1e41cc1429c2976aa7429b8d75c6f5692 -- <path>` (history is unchanged), or extract the archive.

Files referenced by code, scripts, CI workflows, Xcode/SPM/build manifests or agent instructions,
team docs (`ai-team`), license/provenance files, top-level guides and every path that exists in the
upstream project are kept in place.

New evidence and logs: write them to `/mnt/development/projects/agent-evidence/notebook-hebrew/<task>/` or to the
untracked `.reports/` folder of your worktree, and reference them from Asana by path and SHA256.
`.gitignore` and `.github/workflows/evidence-hygiene-guard.yml` (on both `pull_request` and `push`) enforce this.

See [`CODE_ATLAS.md`](CODE_ATLAS.md) and `.github/code-atlas/current/` for the live repository catalog.
