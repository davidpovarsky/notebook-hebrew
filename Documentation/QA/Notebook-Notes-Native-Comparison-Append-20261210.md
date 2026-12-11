# Native Notes comparison30 and one Append67 — 10 December 2026

## Actual outcome

The separately authorized Append67 workflow passed one real native run at **21:17:33–21:17:34 UTC**. It appended the exact synthetic marker once to the existing note p67. Both the workflow's fresh second Find and an independent native Notes lookup returned one note with CREATE 1 and APPEND 1. No new note was created in this phase.

This follows the [v4 one-Create/guard-refusal record](Notebook-Notes-Native-V4-Run-20261210.md). V4 remains **FAILED_PRE_APPEND_READBACK_GUARD**; it was not retried or relabelled. A separate read-only comparison established a QA input-projection difference before the new Append-only artifact was prepared.

| Phase | Actual result | Scope of acceptance |
| --- | --- | --- |
| V4 | One Create; stopped before Append | Narrow native plain-text creation only |
| Comparison30 | One read-only run; whole-Note Markdown empty, Body-projected Markdown contains CREATE once | Observed native representation difference |
| Append67 | One Append; graph and independent fresh lookup both CREATE1/APPEND1 | Narrow native plain-text append to the exact existing note |
| Notebook import, ACK and replay | No call from these workflows | Remain open |
| Rich creation, PDF insertion and physical-device sync | Not established by these results | Remain open |

Shipping172/Resume4, NotesSyncKit, old S07 state, original application defaults and every earlier failed artifact remain unchanged.

## Comparison30: exact native representation

Source `d743fdc37cc685dd1cef11812d94fbd936d62044`; signed artifact commit `fd5995e50c8d07be0bce7431c174a5fa0f4564d5`. Signed SHA-256 `f080ef0228c2a3639067ec1506b215b6814d15ebbebfca7776692b2f5163a9c4`.

Native name `Notebook QA edd324e7 marker comparison v2`, UUID `B60CC534-C1B1-471F-A113-C8514009F4B8`, 30 actions. The editor displayed full-title Contains, count1, exact title and exact Probe folder before any body access. The two conversion paths visibly consumed Repeat Item and its Content property respectively. The original shipping Body aggrandizement appears as **Content** in the native UI.

One run, `job_14bf738195d9`, exited 0 in 1.237 seconds at 20:47 UTC. [Raw result](Evidence/Notes-Native-Comparison-Append-20261210/comparison/RUN-RESULT.json), SHA-256 `bc8c59931c4ed70591fea9e7882a8134eb4db338da3c4639c930a29c8307f5e0`.

The actual 1,496-byte [returned output](Evidence/Notes-Native-Comparison-Append-20261210/comparison/CLI-OUTPUT-RETAINED.txt), SHA-256 `ccb324229c4bbc2431e8b645babf54ac4ac3c1801a3b44af0a7cc63e7d573ea6`, established:

- Whole-Note Markdown: empty; CREATE and APPEND Match counts 0/0.
- Body-projected Markdown: exact CREATE marker plus one LF, 69 bytes, SHA-256 `eaa5d083ecfaf68c470c8d53a2c3e8007db2d23670cbd2ec3e6e8bc9b32e802e`; counts 1/0.
- No escaping, trimming or reconstructed representation was substituted.

Production172 already uses that original Body projection. This result supports a QA-specific input difference and does not justify a production conversion change. It inspected a later, freshly found p67 entity; it does not prove the precise timing or immediate Create-result object behavior in the earlier V4 run.

Independent closure at 20:49:19/20 found the controller and CLI absent twice, no desktop BackgroundShortcutRunner, and p67 unchanged. [Closure](Evidence/Notes-Native-Comparison-Append-20261210/comparison/PHYSICAL-CLOSURE.json), SHA-256 `53a15d237073102f6f38ae334254bbd44da1630b460d3feef9a0ab9399a243e5`.

### Body bytes and transport newline

The original 19:37 AppleScript stdout capture is 122 bytes, SHA-256 `0c83456dc86a5d3155d22a96fa67f73738f43e8e19509061e6ad64aad7c24515`. A JSON-decoded native body read is 121 bytes, SHA-256 `b19f9214c6085a199ca98bc766f1a20608fd5ece30d68ed820147225e6d99f80`. The former equals the latter plus exactly one osascript output LF.

Both original representations remain byte-identical. This is a transport reconciliation, not a Notes mutation or normalization. [Reconciliation](Evidence/Notes-Native-Comparison-Append-20261210/comparison/BODY-TRANSPORT-RECONCILIATION.json), SHA-256 `f351f25c353bcc0f358280b3b031e6b37b99cf55ea04883438f3345035366520`.

## Append67: one write, independently qualified

Source `4f156cc3014b79d9134198ef09f1d10727cd166f`; artifact/docs `acb8447875e697d7b0073a30ca088943d5612f92`.

| Identity | Exact value |
| --- | --- |
| Native name | Notebook QA edd324e7 append existing v1 |
| Native UUID | 35D5855D-8600-41D5-9D70-26479909FDC8 |
| Action count |67 |
| Signed bytes/SHA-256 |28,353 / c16d24ec1ee29b14e708da60813883f0749bd0849500d5a91308f77b71dd688c |
| Unsigned SHA-256 |29b7adfabe6a41c6761f04834b17c67b5d849bc593a977832cc1be69309b5f1c |
| Compiler | Approved174bddee87313445c3ce16e2e27af696bbe118f5 |
| Actual native job | job_64723b5fd62a |

The independent source review checked actual compiled dictionaries, not another test rerun. There is exactly one Append, no Create or Notebook call, one Find before the write and a separate fresh Find after the first loop ends. The already native-authored Append carrier is preserved; its target is the ActionOutput of Get Variable(Repeat Item), the sole qualified Note.

The native editor independently displayed:

1. Full exact unique title Contains, count1, then exact title and exact folder.
2. Make Markdown from Content, exact observed CREATE-plus-LF guard, CREATE1 and APPEND0 checks.
3. Get Repeat Item followed by Append of the complete APPEND_ONCE literal to that Variable output.
4. A fresh second Find, count1/title/folder checks before Content, then CREATE1/APPEND1 and labelled readback.

The exact 69-byte expected comparison comes from the source-bound native comparison output. The editor showed the complete literal and final blank line; no native pasted-byte export was claimed for that field. All guards subsequently passed during the actual run.

![Qualified native Append and fresh second Find](Evidence/Notes-Native-Comparison-Append-20261210/append/NATIVE-GATE-013.png)

[Native gate](Evidence/Notes-Native-Comparison-Append-20261210/append/NATIVE-GATE.json), SHA-256 `8274281b883443615738e5dd805c67ca719e90a3dabedfe5cd0eb25238298182`.

## Exact preflight and resulting note

Shared native-ID prefix: `x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/`.

- Folder: `ICFolder/p42`, exact name `Notebook Synthetic Probe edd324e7-2d29-453a-8f02-740d0aff92e7`.
- Note: `ICNote/p67`, title `NBQ edd324e7 04 Outbound text`.
- Preflight: the whole exact folder contained only p67; raw body 121 bytes/`b19f9214...`; CREATE1/APPEND0.
- The prior ZIP55 attempt was physically closed before this dispatch.

The [one-dispatch journal](Evidence/Notes-Native-Comparison-Append-20261210/append/ONE-APPEND-RUN-INTENT.json) was created with exclusive creation and fsync before launching the exact native UUID. It allows no retry, Create, Notebook call or ledger access.

The run exited 0 in 1.125 seconds, with no timeout or observer error. All three samples recorded pressure 1; maximum own CLI RSS 10,192 KiB. [Actual result](Evidence/Notes-Native-Comparison-Append-20261210/append/RUN-RESULT.json), SHA-256 `4d4f148ed0ea6b7c96d6f4f94b21e2d3cb936cb436e7a8e11f647d0c39d95f3e`.

The returned 280 bytes were immediately copied to a separate regular evidence file and hash-checked against the original. SHA-256 `a968a3e030429504c65203d9a382038ae3864eaade56b38477a576c99906c490`. [Actual output](Evidence/Notes-Native-Comparison-Append-20261210/append/CLI-OUTPUT-RETAINED.txt).

An independent Notes API call then resolved the exact folder and note again before reading the body. It confirmed one note, original p67/title, CREATE1 and APPEND1. [Independent readback](Evidence/Notes-Native-Comparison-Append-20261210/append/POST-RUN-p67-READBACK.json), SHA-256 `b114b9dbe62b1fbee74359573db221b4553154c953dfc510bb26e17b75ba4488`.

The [actual post-append HTML](Evidence/Notes-Native-Comparison-Append-20261210/append/POST-RUN-p67-RAW-BODY.html) is 200 bytes, SHA-256 `865e2943dbcaeb10a57825a1cbe9f0a5a74369ee2f48d2b521ba34b6d240abf3`. No further write was used to obtain or repair the result.

Physical checks at 21:18:17/18 found both controller and CLI absent twice and no desktop BackgroundShortcutRunner. A new direct read returned the same 200 bytes and1/1 counts; original and retained outputs were both present then. [Closure](Evidence/Notes-Native-Comparison-Append-20261210/append/PHYSICAL-CLOSURE.json), SHA-256 `a66bcdc56dfb938726f24ac683a95dd004df63a706ab555ce4d70ccb336c587b`.

## Observation limitations preserved

Original Sentinel Aqua context, existing AX trust and public exact-PID CoreGraphics window metadata qualified screenshot targets without a permission change. Broad System Events reads had previously timed out. Initial Append editor scrolling affected the Actions sidebar or was ineffective. A public target-stack read located an existing loginwindow-owned overlay; its fresh public title was **Force Quit Applications**, not a lock/authentication requirement. It remained untouched. Subsequent scrolling used a visible owned workflow point outside its bounds. All failed/repeated captures remain in the full evidence mirror.

The earlier checkpoint picker screenshot establishes **12 visible rows only**. No complete menu enumeration or scroll-extent proof exists. Current source and actual delivered app metadata contain 14 cases. The corrected [routing record](Notebook-Notes-Native-Routing-20261210.md) does not infer global missing cases or actual dispatch from the copied-action representation.

## Preservation

Comparison/access/picker transfer08 preserved 51 files / 3,528,177 bytes, receipt SHA-256 `e17f894a14f9798433fdf4e5ea60328b0da691076a77ab874413d8de41e0588d`. ZIP55/Append67 transfer09 preserved 91 files / 7,047,191 bytes, receipt SHA-256 `973d09f79300968a2fa92bf95cda5627835d6c2d3da1dd823ba1aff71a0f4d93`. Byte hashes and modes were independently verified, source metadata retained and Mac sources left unchanged.

Full closed mirrors are under `/mnt/development/projects/evidence/notebook-rich-tables-d2f85ca0/synthetic-notes-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/`. This record does not claim a new encrypted remote archive upload, current-app import/ACK/replay, arbitrary editing of existing Notes, rich outbound support or complete sync acceptance.
