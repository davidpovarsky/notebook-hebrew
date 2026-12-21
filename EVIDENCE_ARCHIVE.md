# Evidence archive

This repository holds product code, tests and real documentation only.
Agent evidence, validation captures, QA run outputs and logs are stored outside the code repository.

| | |
|---|---|
| Enforcement date | 2026-12-21 |
| Branch | `qa/notebook-mac-debug-destination-picker-20261212-3ffe18bd` |
| Parent commit | `abddfe0dd2c734a9b769dda48efe0137ec776f78` |
| Files offloaded | 7897 (124,104,817 bytes) |
| Server archive | `/mnt/development/projects/agent-evidence/repo-offload-20261221/notebook-hebrew/qa__notebook-mac-debug-destination-picker-20261212-3ffe18bd/evidence.tar.zst` |
| Archive SHA256 | `5c5af27efa62581083010e490306ed7b5f9141ef9f226db77a9f0dbe0fc2cdcb` |
| Manifest | `/mnt/development/projects/agent-evidence/repo-offload-20261221/notebook-hebrew/qa__notebook-mac-debug-destination-picker-20261212-3ffe18bd/MANIFEST.tsv` |

Restore any offloaded file: `git checkout abddfe0dd2c734a9b769dda48efe0137ec776f78 -- <path>` (history is unchanged), or extract the archive.

Files referenced by code, scripts, CI workflows, Xcode/SPM/build manifests or agent instructions,
team docs (`ai-team`), license/provenance files, top-level guides and every path that exists in the
upstream project are kept in place.

New evidence and logs: write them to `/mnt/development/projects/agent-evidence/notebook-hebrew/<task>/` or to the
untracked `.reports/` folder of your worktree, and reference them from Asana by path and SHA256.
`.gitignore` and `.github/workflows/evidence-hygiene-guard.yml` (on both `pull_request` and `push`) enforce this.

See [`CODE_ATLAS.md`](CODE_ATLAS.md) and `.github/code-atlas/current/` for the live repository catalog.
