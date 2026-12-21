# Evidence archive

This repository holds product code, tests and real documentation only.
Agent evidence, validation captures, QA run outputs and logs are stored outside the code repository.

| | |
|---|---|
| Enforcement date | 2026-12-21 |
| Branch | `fix/ud-final-notes-original-source-id-20261203` |
| Parent commit | `7162a75e0c8d5783959aac69b7e049fea2c61165` |
| Files offloaded | 214 (11,189,956 bytes) |
| Server archive | `/mnt/development/projects/agent-evidence/repo-offload-20261221/notebook-hebrew/fix__ud-final-notes-original-source-id-20261203/evidence.tar.zst` |
| Archive SHA256 | `db54f29353e2e39f14a2aed63af8c8129060efc25bf9b33522c5e0ff6aaf12c6` |
| Manifest | `/mnt/development/projects/agent-evidence/repo-offload-20261221/notebook-hebrew/fix__ud-final-notes-original-source-id-20261203/MANIFEST.tsv` |

Restore any offloaded file: `git checkout 7162a75e0c8d5783959aac69b7e049fea2c61165 -- <path>` (history is unchanged), or extract the archive.

Files referenced by code, scripts, CI workflows, Xcode/SPM/build manifests or agent instructions,
team docs (`ai-team`), license/provenance files, top-level guides and every path that exists in the
upstream project are kept in place.

New evidence and logs: write them to `/mnt/development/projects/agent-evidence/notebook-hebrew/<task>/` or to the
untracked `.reports/` folder of your worktree, and reference them from Asana by path and SHA256.
`.gitignore` and `.github/workflows/evidence-hygiene-guard.yml` (on both `pull_request` and `push`) enforce this.

See [`CODE_ATLAS.md`](CODE_ATLAS.md) and `.github/code-atlas/current/` for the live repository catalog.
