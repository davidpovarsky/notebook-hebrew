# PDF attachment opening — source correction and proposed attempt02

**Source preparation only. No file stage, native admission, launch, UI input or PDF action has occurred for02.** Attempt01 remains intact in commit045256e33ebeac46a277dc2df949f6a6357a9819.

## Concrete failure being corrected

Attempt01's first general owned-window scan called strict pdf_subrole on every node and raised AXError-25200. The failed node's path/role was not recorded, so this packet does not identify that node or claim PDF support is missing. No targeted query or input completed; the app closed normally and FULL7b18/locked99e6 prove preservation.

The same optional Subrole assertion also appeared on ROOT and every ancestor in pdf_owned_node, plus returned links and their ancestry in pdf_inspect. A scan-only correction would leave those sites capable of repeating the same failure. That initial, never-staged source proposal is preserved as a forward diff/proof in superseded-scan-only.

The retained8014333c NativeAX class has no optional-attribute method. Its copy/text methods assert on errors; the original observer's txt/boolean wrappers are its optional-read convention. The new shared helper retains structured advertisement/query errors instead of silently converting them to a value.

## Exact correction

One role-aware pdf_subrole helper now records the attribute-name query result, whether Subrole is advertised, whether its value was queried, its raw AXError, its observed value if valid, and the basis for allowing content. It queries the optional value only when advertised. Messaging-timeout and protocol limits remain finite; deadline errors are not converted into successful metadata.

An explicit set of non-text roles covers the retained window/container/row/control types plus the prospective public AXLink role. Their exact Role remains mandatory; absent or failed optional Subrole is recorded and never manufactured into a nonsecure subrole. If a secure subrole is actually returned, the node is rejected even if its Role is otherwise in that set.

Generic AXTextField/AXTextArea nodes with unproved subrole security and unknown roles omit value, document and descendant content. An explicit secure role or subrole always blocks. The generic scan does not read selected-text or attributed content.

### Sole preauthorized Note exception

The historical f643 observation records the Note textarea's subrole as null without retaining the underlying API status. This is not evidence of a nonsecure subrole.

Only the already-authorized Note at path[0,0,0,0,2,0,0], current QA PID, exact AXWindow, root title “NBQ edd324e7 03 PDF”, role AXTextArea and description Note may proceed to the original transient AXValue comparison against the freshly hash-verified1343-byte fixture. No unknown text value is logged on mismatch. An observed secure role/subrole blocks before this comparison.

This exception authorizes that exact fixture comparison; it does not turn UNKNOWN metadata into nonsecure proof. Link/parameterized queries proceed only after the equality succeeds. The same identity and equality are recomputed during action-time reinspection. A link ancestry chain may terminate at this exact previously matched Note only by CFEqual; no arbitrary text ancestor or link object receives this exception.

| Call site | Required behavior |
|---|---|
| General scan | Record optional status. Unknown text/roles omit content and descendants. |
| pdf_owned_node | Keep exact child path and PID checks. Record the role/status trail. Only the final exact preauthorized Note can defer to the required fixture comparison, and only when explicitly requested by the PDF path. |
| pdf_inspect Note | Prove current exact Note identity, then perform the unchanged nonlogged fixture equality before querying links. |
| Returned link | Require current own PID and admissible role/security classification; no Note exception. Existing enabled/AXPress/URL/window/bounds/range checks remain. |
| Link ancestors | Every node remains own-PID bound. Optional non-text Subrole errors are metadata; the terminal Note must be CFEqual to the exact already-matched fixture node. Explicit secure metadata always blocks. |
| UI-INPUT | Retains the original permitted actions and one-intent/no-retry rules. It adds the fresh owned-path trail to the receipt and enables the exact-Note comparison path only for openPDFLink. |

The 677-byte PDF hash/path, note text bytes, role/PID/title/description, source path, AXWindow identity, URL, ancestry, visible label bounds, advertised AXPress, enabled state, all-layer obstruction, current frontmost/focused window, fresh metadata equality and exclusive fsynced action intents remain required. There is no synthetic AXPress, direct file-open API, global input, permission change or new product code.

## Reviewable files and verification

| File | SHA256 |
|---|---|
| RUNNER.py | 2571065f795dd18c757dff4ff67373b4816d329c588f48cafa0032161a00416f |
| OBSERVE-OWN-UI.py | 9bffb4649fd994b93a95a24013a7daeeedbba4d3ebdd34289ffb499f8e3276c4 |
| UI-INPUT.py | d3c4ca4af5d5593c0807eb43a7b8c20fe215f698931676b1ac358884dd51ca14 |
| UI-CALL.py | e5a84ce93c40028c25605dafffa49daf67c29af9e5f43591bcc6db18568ea775 |
| UI-PLAN.json | 100593a660a95cbc01ec9bb4840fe2cc099564c2ad67f70db1bb77638d09da0b |
| OPTIONAL-SUBROLE-AND-BINDING.diff | 30d425b61e2d35508c4da36456833f14ffd0b8c25f061d11900945f60cf4612a |
| SOURCE-PROOF.json | 94c5dc313b116314d9b81ca3eec9c6239c48cc4ba7d37215c56e5377597c59d7 |

The five execution files total66,412bytes. All five byte inverses restore the original397c source exactly. Nine lower-level identity/geometry/file/typed-query functions are byte-exact. The changed scan, role helper, owned-path and inspect call sites are explicit in the diff; this is not represented as a binding-only change. Twenty protected/resource/identity plan fields are unchanged. Static syntax parsing and byte inverses completed; no Mac test or execution was performed.

## Next single phase, subject to fresh root grant

Namespace qa-managed-notes-pdf-open-1102-02 binds the actual failure/FULL/locked receipts from01 and retains state1e092, session2f26, claim268CA/DC2C, BOTH/autoFalse/batch1, all eight managed files and the97-byte private note.

The original five-file stage remains at most120s, .25GiB RAM/32MiB NEW. After genuine stage FULL and a separate fresh native admission, the original one-launch phase remains300s whole,270s active plus30s normal close,1GiB RAM/128MiB NEW,16inputs/24observations/48calls,8s local AX budget. The signed1102 app/source57 bytes are unchanged. OS4GiB disk/2.5GiB RAM, ordinary peers and all actual concurrent scopes must freshly fit.

This packet neither reserves GUI capacity nor permits another attempt under01's consumed grant. A missing or nonzero action result freezes further input. Even a zero AX result does not prove PDF opening; actual visible PDF rendering and exact document binding remain separate acceptance requirements.

## Primary API references and evidence limits

- [Apple AXUIElementCopyAttributeNames](https://developer.apple.com/documentation/applicationservices/1459475-axuielementcopyattributenames): enumerates the object's supported attributes.
- [Apple accessibility attributes](https://developer.apple.com/documentation/applicationservices/carbon_accessibility/attributes): Role identifies the object type and is required.
- [Apple accessibility subroles](https://developer.apple.com/documentation/applicationservices/carbon_accessibility/subroles): Subrole refines a Role; secure text fields are specifically identified.
- [Apple AXUIElementPerformAction](https://developer.apple.com/documentation/applicationservices/1462091-axuielementperformaction): the existing object-scoped action contract remains unchanged.

These contracts support treating optional Subrole as metadata on an already-identified non-text role. They do not establish that a failed or missing text subrole is nonsecure. The sole Note comparison is justified by its existing exact synthetic-fixture authorization and complete current identity checks, not by an absent attribute.
