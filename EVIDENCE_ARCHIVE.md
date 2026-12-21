# Evidence archive

This repository holds product code, tests and real documentation only.
Agent evidence, validation captures, QA run outputs and logs are stored outside the code repository.

| | |
|---|---|
| Enforcement date | 2026-12-21 |
| Branch | `sqc/notebook-release-reconcile-059263eb` |
| Parent commit | `f51d3d5d3440a0247923bda237e44ef140a1ded7` |
| Files offloaded | 679 (19,449,088 bytes) |
| Server archive | `/mnt/development/projects/agent-evidence/repo-offload-20261221/notebook-hebrew/sqc__notebook-release-reconcile-059263eb/evidence.tar.zst` |
| Archive SHA256 | `4e37a94a8514aabb6a8b4ee876c29bf0d0d544b24f1230c7eec65fd1e950cf92` |
| Manifest | `/mnt/development/projects/agent-evidence/repo-offload-20261221/notebook-hebrew/sqc__notebook-release-reconcile-059263eb/MANIFEST.tsv` |

Restore any offloaded file: `git checkout f51d3d5d3440a0247923bda237e44ef140a1ded7 -- <path>` (history is unchanged), or extract the archive.

Files referenced by code, scripts, CI workflows, Xcode/SPM/build manifests or agent instructions,
team docs (`ai-team`), license/provenance files, top-level guides and every path that exists in the
upstream project are kept in place.

New evidence and logs: write them to `/mnt/development/projects/agent-evidence/notebook-hebrew/<task>/` or to the
untracked `.reports/` folder of your worktree, and reference them from Asana by path and SHA256.
`.gitignore` and `.github/workflows/evidence-hygiene-guard.yml` (on both `pull_request` and `push`) enforce this.

See [`CODE_ATLAS.md`](CODE_ATLAS.md) and `.github/code-atlas/current/` for the live repository catalog.
