# Notes for Claude

[CONTRIBUTING.md](CONTRIBUTING.md) applies to you as to everyone. This file adds one duty that is easy to forget.

## Keep the repository in step with the app

The README, the changelog, the pictures and the repository's page on GitHub describe the app to people who have never
run it. When a change alters what the app does or how it looks, update them on the same branch as the change, without
being asked. Before calling such a change done, go through this list and do what applies:

- **CHANGELOG.md:** a line under `[Unreleased]` (Added, Changed or Fixed) for everything a user would notice, written
  for users and in the style of the entries already there.
- **README.md:** the tour (what a feature looks like and does), "What it does", "How notes are stored", the shortcut
  tables in "Using it", "Not there yet" (take out what now exists), the requirements and setup steps, and "For
  contributors" when folders or tools change. Plain and specific, no hype.
- **Pictures:** when a change shows in a picture the README has (the note, typing, objects, blocks, maths, search,
  Quick Look), run `Tools/readme-images.sh`. It builds the app, runs it in the background on the sample notes and lays
  out every picture and `Design/social-preview.png`; it needs Screen Recording permission for the terminal and an
  awake screen. If it can't run, say so; don't commit old pictures as if they were new.
  - Look at every image before committing it.
  - A headline feature may deserve its own picture: add a scene to `Tools/readme-images.sh` and
    `Tools/readme-images/build.py`, and a section with a light and a dark `<picture>` to the README, like the others.
- **Sample notes** (`Files/DemoLibrary.swift`): the pictures are taken on them, so a new feature needs something there
  to show it with.
- **The repository on GitHub:** when the app's scope changes (a platform, a headline feature), update the description
  and topics with `gh repo edit lukaskaibel/notebook --description "…" --add-topic …` and say that you did. When
  `Design/social-preview.png` changed, tell the user to upload it under Settings › General › Social preview; GitHub
  has no API for it.
- **Releases:** the version in `Config/Shared.xcconfig`, the version badge in the README and the changelog heading
  change together, and the release gets a `v` tag.

In the pull request, say which of these you updated and which you left alone on purpose.

## Planning

Notebook is planned in the GitHub project [Notebook](https://github.com/users/lukaskaibel/projects/4); its README
explains the board. In short:

- **Milestones are versions** (1.2.0, 1.3.0, …), about a week apart. A milestone's due date is the day it should be in
  the App Store, and its description says what it brings, for people who read it on GitHub.
- **Epics** are issues labelled `epic`, one or two per version for its theme, with sub-issues as their steps. The
  sub-issues carry the milestones; the roadmap draws the epic across them.
- **Status** runs Inbox → Backlog → Todo → In Progress → In Review → Done. Issues in a version are Todo or later;
  Backlog has no milestone.
- **Priority:** Urgent (drop everything, such as data loss in a released version), High (the version waits for it),
  Medium (planned), Low (moves to the next version if there's no time).
- **Labels:** one of `bug`, `enhancement`, `documentation` or `release`, plus `mac` or `ios` when it concerns one
  platform only, and `editor`, `accessibility` or `tests` where they fit.

Work you find but don't do becomes an issue there, with labels and a priority: Inbox, or Backlog when it's clearly
wanted, or straight into a version when it belongs there. Link pull requests to their issue (`Closes #12`) and set an
issue to Done when its pull request is merged. When a version ships, close its milestone with what shipped and the tag
in its description, move what's left to the next version, rename the board view (named after the version being built)
and point its filter at the next one, and add a version a week after the last.

## Keep the original design

Before adding or changing anything on screen, read [`Documentation/Original-Design-Catalog.md`](Documentation/Original-Design-Catalog.md):
the original's components, type, colours, metrics and screens, with where each is in its source. Use the original's
component. Make one only where it has none, and say in a comment which were considered and why. What the fork adds comes
after the original's own entries. Go through the catalogue's checklist (section 11) before calling the change done.

<!-- itorah-hygiene-and-catalog-policy-20261221 -->
## Repository Cleanliness, Order & Cataloging Rules (Mandatory)

1. **Product Code, Tests & Real Docs Only (`EVIDENCE_ARCHIVE.md`):**
   - Never commit agent evidence, validation captures, QA run outputs, screenshots/videos, or logs into this repository (`evidence/`, `Evidence/`, `Verification/`, `artifacts/`, `reports/`, `docs/**/validation/`, `Documentation/Validation/`, `Documentation/QA/`, `*.log`, `*.stdout`, `*.stderr`, `*.ips`, `*.xcresult/` outside `Tests/`/`Fixtures/`/`testdata/`).
   - Store all evidence outside Git under `/mnt/development/projects/agent-evidence/notebook-hebrew/<task>/` or untracked `.reports/`, and cite exact path + `SHA-256` in Asana.
2. **Branch & Structural Order:**
   - Always branch from an up-to-date, cleaned branch that already contains `EVIDENCE_ARCHIVE.md`, `CODE_ATLAS.md`, and `.github/workflows/evidence-hygiene-guard.yml`. Never branch from stale pre-cleanup commits.
   - Never commit duplicate root files (`* (2).*` such as `CLAUDE (2).md`), stray root logs/archives, or new top-level case-sensitivity collisions (`Docs/` vs `docs/`, `Scripts/` vs `scripts/`, `Tools/` vs `tools/`).
   - Keep local worktrees minimal and clean up temporary worktrees after pushing.
3. **Code Cataloging (`CODE_ATLAS.md` & `.github/code-atlas/current/`):**
   - Consult [`CODE_ATLAS.md`](CODE_ATLAS.md) and the live branch catalog ([`MODULES.md`](.github/code-atlas/current/MODULES.md) · [`TREE.txt`](.github/code-atlas/current/TREE.txt) · [`paths.tsv`](.github/code-atlas/current/paths.tsv) · [`symbols.tsv`](.github/code-atlas/current/symbols.tsv)) BEFORE broad searches or structural edits to respect module ownership and Upstream/Downstream boundaries.
   - Refresh the catalog when adding major modules, targets, or long-lived branches (`/mnt/development/tooling/bin/enforce_repo_hygiene_atlas.py`).
4. **Automated Enforcement:**
   - `.gitignore` and [`.github/workflows/evidence-hygiene-guard.yml`](.github/workflows/evidence-hygiene-guard.yml) (running on both `pull_request` and `push`) enforce these rules. Never delete, weaken, or bypass them.
<!-- /itorah-hygiene-and-catalog-policy-20261221 -->
