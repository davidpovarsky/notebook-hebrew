# Mandatory global focused-element guard: source-only candidate

## Decision

Do not substitute NSWorkspace or the app-local focused element alone for the global keyboard-owner requirement. Apple documents nonactivating panels that can receive keyboard input without activating their owner. That possibility matters even when a foreign panel is geometrically disjoint.

This candidate changes only exact_keyboard_owner() in the preserved 8f8c helper. It directly reads AXFocusedUIElement from the existing SystemWide AX object, requires its owning PID to equal the exact QA app PID, rejects secure role/subrole without reading values, and requires CFEqual with the independently read own-app focused element. The original AXFrontmost requirement remains. The original observer's NSWorkspace check remains additional evidence, never a fallback.

## Predicate and fail-closed behavior

The old sequence read SystemWide.AXFocusedApplication, checked its PID, then read that application's focused element. The candidate instead obtains the globally focused element directly and derives its owner with AXUIElementGetPid. The additional app-local equality check refuses focus disagreement or a transition during qualification. A foreign nonactivating panel is refused by global owner PID even if the QA app remains nominally active.

Apple's SystemWide API discussion supports obtaining the focused object independently of the active application. This justifies the alternative source predicate; it does not establish that this query works on the affected host. The direct global-element query may also return -25204. Any error, unsupported attribute, nil, foreign owner, secure role/subrole or mismatch still stops before input. There is no exception handler that converts a failed global query into permission to proceed.

The two original invocation points remain: initial qualification and immediate recheck after durable intent. No process, event loop, retry, activation, timeout or resource allowance is added. Like the original sequence, these observations are not an atomic guarantee against an unrelated focus change after the last check.

## Mouse, modal and secure protections

The existing SystemWide AXUIElementCopyElementAtPosition call remains exact. Apple's documentation describes topmost-window z-order hit testing across apps. All-layer geometry, exact hit PID and target ancestry, secure-role/subrole checks, source-defined own focused window/confirmation sheet and actual button identity remain unchanged. Nothing acts on or exempts the foreign authentication window. This packet does not claim that window caused the earlier AX error.

## Evidence and implementation boundaries

UI-INPUT.global-focused-element.diff is the complete change; SOURCE-PROOF.json carries exact before/after hashes, removed/replacement blocks and a byte inverse. An AST comparison with only this function body replaced by Pass proves no other executable syntax changed. Only syntax was parsed; the helper was not executed.

The original helper is unchanged at:
/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/s07-outbound-claim-recovery02-geometry-preparation/UI-INPUT.py

SHA256: 8f8c6bb762981b5c391efe5fb00c94e68ae3870c7d3a4a89a34279466b69616b.

The original failed phase and complete physical/locked receipts remain authoritative. This is not a new execution-ready namespace: the original wrapper, observer, runner and UI-PLAN retain their original hashes and are not rewritten. A future phase requires its own reviewed binding and root admission. Current protected state/claim remain unchanged.

## Primary documentation

The exact URLs, successful official documentation JSON response hashes and paraphrased findings are in PRIMARY-SOURCES.json. No third-party explanation is used to establish the predicate. Runtime acceptance and global-query availability remain NOT_RUN.
