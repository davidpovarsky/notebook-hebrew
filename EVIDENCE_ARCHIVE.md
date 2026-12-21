# Evidence archive

This repository holds product code, tests and real documentation only.
Agent evidence, validation captures, QA run outputs and logs are stored outside the code repository.

| | |
|---|---|
| Enforcement date | 2026-12-21 |
| Branch | `fix/notebook-outbox-recovery-refresh-20261211-3ffe18bd` |
| Parent commit | `c84682089f25ce6381a93765da13bb0c55dea557` |
| Files offloaded | 4480 (82,759,874 bytes) |
| Server archive | `/mnt/development/projects/agent-evidence/repo-offload-20261221/notebook-hebrew/fix__notebook-outbox-recovery-refresh-20261211-3ffe18bd/evidence.tar.zst` |
| Archive SHA256 | `99aad5bd8b7d02ac5ffff8ba7e8d27d6c1d038d7f55fdb5a455b8f9b4401afc6` |
| Manifest | `/mnt/development/projects/agent-evidence/repo-offload-20261221/notebook-hebrew/fix__notebook-outbox-recovery-refresh-20261211-3ffe18bd/MANIFEST.tsv` |

Restore any offloaded file: `git checkout c84682089f25ce6381a93765da13bb0c55dea557 -- <path>` (history is unchanged), or extract the archive.

Files referenced by code, scripts, CI workflows, Xcode/SPM/build manifests or agent instructions,
team docs (`ai-team`), license/provenance files, top-level guides and every path that exists in the
upstream project are kept in place.

New evidence and logs: write them to `/mnt/development/projects/agent-evidence/notebook-hebrew/<task>/` or to the
untracked `.reports/` folder of your worktree, and reference them from Asana by path and SHA256.
`.gitignore` and `.github/workflows/evidence-hygiene-guard.yml` (on both `pull_request` and `push`) enforce this.

See [`CODE_ATLAS.md`](CODE_ATLAS.md) and `.github/code-atlas/current/` for the live repository catalog.
