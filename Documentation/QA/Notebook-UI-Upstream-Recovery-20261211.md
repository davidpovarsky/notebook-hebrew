# Notebook UI and upstream recovery — 11 December 2026

## Recovered source and result

The live upstream source is already included in the last accepted product branch. There is no new upstream main commit to merge at this recovery checkpoint. Historical side branches require individual interpretation: one of them intentionally retains a rejected save implementation.

- Parent conversation: `conv-5d1c1ec613fe40c59493eafc1452cfdb`.
- UI/upstream worker: `agent-b9056924491c4923bd4bce8bb5423d1d`.
- Asana: [1221127777563746](https://app.asana.com/0/1220940805360104/1221127777563746).
- Isolated GCP worktree: `/mnt/development/projects/notebook-ui-recovery-5d1c1ec6`.
- Branch: `fix/notebook-ui-recovery-20261211-5d1c1ec6`.
- Recovered Sidebar evidence base: `7c81f8c1e93c616d0ccfefe66d76d9b4b1809fa1`.
- Live Lukas main and fork upstream-mirror: `705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81`.
- Live product feat/hebrew-localization: `8cd13b0615b518b6c94afe83f7ff478a07c76187`.

GitHub branch and pull-request reads establish these identities. The actual GCP command `git merge-base --is-ancestor 705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81 8cd13b0615b518b6c94afe83f7ff478a07c76187` returned 0. The recovered prior report is [Notebook UI and upstream handoff, 10 December](Notebook-UI-Upstream-20261210.md), including its original acceptance boundaries.

This commit contains the audit and its machine-readable record. The Sidebar native observer is a separate unfinished work item. No product runtime, document save path, dependency pin, upstream branch, final integration branch or release state is changed here.

## Every live upstream branch

The GitHub branches endpoint returned these five branches. Ahead/behind counts are relative to the observed main, and describe commit topology rather than missing product behavior.

| Branch | Full head | Ahead / behind main | Disposition |
| --- | --- | --- | --- |
| main | 705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81 | 0 / 0 | Already present in product and mirror |
| backup/bug-fixes-with-78 | 7a4f721882fc5237ac98514ca01fb727cc7649d3 | 6 / 131 | Preserve as rejected historical save experiment |
| claude/app-store-1-0-blockers-524680 | 800e9b356ab2ce56c5ef81910b66b2a0ef85e5ec | 16 / 127 | Approved implementation merged in #141 |
| claude/quick-look-bookmarks-prototype | 78da515f921673bc23048e56337f7c749171d1b2 | 1 / 48 | Prototype superseded by production #327 |
| claude/widget-and-controls | 3475a6c656a3f0dad284bc1bff3b13d38d436cbc | 2 / 122 | Approved implementation merged in #154 |

Source: [live upstream branches](https://github.com/lukaskaibel/notebook/branches). The exact comparisons, merge bases and heads are retained in [the audit JSON](Notebook-UI-Upstream-Recovery-20261211.json).

### The backup save branch must not be merged

[Upstream PR #139](https://github.com/lukaskaibel/notebook/pull/139) explicitly explains why the background replacement-save change for #78 was removed from the accepted contribution. The review found quit hangs, loss of text in another window, and queued writes recreating a moved or trashed file. The backup branch preserves that rejected implementation. A positive ahead count is therefore not permission to integrate it.

The accepted remainder is `cb2499f66e521a66c07d87d1cdc37ca7148c6ad2`, already present in current product history. It includes the accepted file-attribute, move-sheet, location-menu, writing-bar and test-isolation fixes. The recovery keeps NoteDocument and its approved atomic save behavior intact. The editor owner was notified of this distinction.

### Other historical branches

[PR #141](https://github.com/lukaskaibel/notebook/pull/141) is merged as `2784ddf2618a4ded2ed3cf9ad0cee5405f483181`. The accepted privacy, acknowledgements, sample notes and folder-access work is already in product history.

[PR #154](https://github.com/lukaskaibel/notebook/pull/154) is merged as `ede1a238f543a90849ac74b9b01b5737e9c093eb`. Its widgets, controls and NotebookCapture implementation are already present.

[PR #327](https://github.com/lukaskaibel/notebook/pull/327) is merged as `a591f1c83b8966900c5994f8ea31264a9ac6a26a`. It explicitly builds on the old Quick Look prototype and provides the production QuickLookAccess integration. The prototype does not replace that approved access path. This is a source-integration conclusion, not a new claim that all signed Quick Look end-to-end scenarios passed.

## Current maintainer gates

The task notes and all returned comments were read. The task has no subtasks. Live GitHub issue/PR timelines and matching GitHub notification email were checked; the matching maintainer notifications remain dated 3 December. No new email, issue reply or PR was sent.

| Item | Current recovered state | Next owner/action |
| --- | --- | --- |
| #425 reminder cleanup | OPEN, non-draft, mergeable; no discussion/review entries; head c9d4d4f3c534e844fb8fc74be780e39aeb685042 | Await upstream review; reuse accepted original tests |
| #417 first RTL contribution | Existing ownership request remains without Lukas reply | Wait for agreement before opening a PR |
| #418–420 | Maintainer requires small sequential contributions | Proceed individually after the applicable agreement |
| #421 New Note discovery | Requires original upstream iPhone discovery before proposing metadata changes | PRO-02 Shortcuts lane |
| #170 import progress/cancellation | Shared shape requires prior agreement | Coordinate before contribution |
| #153 | Maintainer backlog | Retain as backlog |
| Full localization and two-way Apple Notes sync | Fork-only by maintainer decision | Preserve in this fork |

Primary sources: [#410 maintainer reply](https://github.com/lukaskaibel/notebook/issues/410#issuecomment-7377287025), [#409 decision](https://github.com/lukaskaibel/notebook/issues/409#issuecomment-7377287483), [#417 existing request](https://github.com/lukaskaibel/notebook/issues/417#issuecomment-7377478426), [#421](https://github.com/lukaskaibel/notebook/issues/421), and [#425](https://github.com/lukaskaibel/notebook/pull/425). The existing [Fork Maintenance contract](../Fork-Maintenance.md) remains the integration boundary.

## Valid evidence retained and current UI limits

PR #425 retains its three consecutive original reminder-case passes on the same iPad simulator, at source `c9d4d4f3c534e844fb8fc74be780e39aeb685042`. Each run passed 1/1 with no failures or skips; the original durations were 420.375, 428.264 and 441.130 seconds. Receipt SHA256: `0d189de045fadfdd9461ba94167e6141dd71a266862c22300e65db52b0a82658`. Those unchanged tests were not rerun by this audit.

The five original menu/preview/drag cases documented in the recovered 10 December report remain a valid baseline at product source `97c77a1405870f3ae97950983a885b95ba262b06`. They were separate accepted runs in dark appearance, not one clean suite. Existing failures remain recorded as failures.

Changes to the editor, Workspace, mounted MiniApps, style rendering and presentation lifecycle prevent automatically promoting that baseline to current integrated-app acceptance. Current Hebrew/English, RTL/LTR, light/dark, typing, gesture, preview, pane and window acceptance must be tied to the integrated app and the actual affected paths. PRO-02 retains final whole-product and release acceptance; PRO-01 supplies scoped component evidence.

The macOS original Sidebar gap is being exercised separately using the retained f0b1de9 app and a verified copy of the synthetic library. Two actual Cmd-K attempts reached the native Hebrew palette, then stopped before typing: first at a System Events name-rebound focused-element reference, then at the unchanged six-second focus observation deadline. Both app and child scopes were physically closed, with all 1,043 original/copied payloads and all 134 app members unchanged. These are actual failed observations, not Sidebar acceptance or an established product cause. Raw evidence remains under `/Users/m1/builds/notebook-sidebar-observer-5d1c1ec6`; the coordinator has the exact terminal handbacks.

## Delivery scope

The upstream synchronization audit is complete for the live heads above. The Asana task stays open because maintainer review/agreements and current product acceptance are outstanding. No old side branch is merged wholesale, no fork feature is removed, no final product merge occurs, and no TestFlight upload is made by this lane.
