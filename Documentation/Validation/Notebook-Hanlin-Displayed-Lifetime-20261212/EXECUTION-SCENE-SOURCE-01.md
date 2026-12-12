# Notebook displayed execution scene

Status: source candidate; no Swift compiler or native test execution is claimed.

This change fills the scene input used by the original canonical installation supplier. The existing Notebook workspace-root composition now retains one UUID for each mounted window and supplies that same value to both the Notebook renderer and the original public Hanlin modifier, `View.hanlinAIExecutionScene(_:)`. The value identifies a real displayed scene; it does not grant a principal, conversation, tool, service, or write permission.

The installation factory receives `NotebookHanlinSourceScope.executionSceneID`. It must use this value when constructing the original `HanlinConversationLifetime`. The existing source validator still checks the captured native edit binding and Kit context. It also rejects a retired renderer generation or a replaced displayed scene, including while a factory is suspended. The validator must be retained and called at the original supplier's actual admission boundaries; a post-await check cannot undo an effect already performed by a supplier.

Preparation retires and joins predecessors only within the same original execution scene, including actual sticky failures from earlier failed preparation. Opening another window does not revoke it or wait on unrelated work. Factory/account replacement and whole-host retirement still close and join all scenes and retain every original error.

A missing scene leaves the original conversation unavailable without invoking a factory. A returned lifetime for another scene is refused and its owned retirement barriers are joined. An already mounted or still preparing context cannot be adopted by a different scene. Ordinary child-view disappearance does not retire the owner; Kit's terminal callback and the existing source/factory lifecycle remain responsible for terminal retirement.

The app uses the existing `NotebookHanlinWorkspace.workspaceExtension` callsite. Other legitimate embedding roots can use `notebookHanlinExecutionScene(_:)` with their own real, retained window identity. They must not use a selection UUID, Inspector UUID, note URL, or conversation ID as a substitute.

## Source and validation

The original SDK API was read at Hanlin `64eb4b41c3b5053e41da5d40246324d592e084d4`, file `AI_HLY/Downstream/ChatCore/HanlinAIReceivingWindowRoot.swift`, SHA-256 `0fea8dffebffd8b16b92bb440c9a7effe2f6259da6efd594212a4382f6a6c65e`. The existing original ConversationView forwards that environment scene to its own ChatView, whose lifetime binding requires exact scene equality.

All seven prior consumer test method bodies are byte-identical. Their original real-window fixture now supplies the declared scene through the actual modifier. Eight added cases cover:

- Missing scene becoming available, with the exact identity delivered to the supplier and original mounted owner.
- A supplied lifetime for a different scene, with original cleanup and no mount.
- Scene replacement after the original owner mounts.
- Scene replacement while the original supplier is suspended, observing actual source-validator refusal before releasing its completion.
- Two actual windows retaining independent original conversation owners through the same renderer.
- A second window preparing while another window's original retirement remains blocked.
- An unrelated failed preparation leaving another window usable, while global retirement still reports the actual retained error.
- Replacement in the same actual window waiting for that scene's exact original retirement before admitting its successor.

All fifteen cases require the original Application host, registered context and configured genuine host-services factory. They are NOT_RUN. The original Session15 and Workspace11/14 hosts do not compile AI_Hanlin and do not accept this cohort. The prior syntax-only parser receipt does not cover this successor.

## Canonical supplier remains separate

H's existing COMPOSITION03 is Git blob `135022cdc7194d401acba5e57b26fe8a1011730f` in `davidpovarsky/hanlin-ai` (10,772 bytes; SHA-256 `fd72fdc6e83715b855ddfa02061231d3f5f815f19690c617b2a76dcd26247b2d`). It identifies existing public SDK constructors; it does not deliver or authorize a guessed account/container/record policy.

The actual owner must still supply the original Configuration/modelContainer, real account/workspace/storage/credentials, canonical record selection or issuance, and original service admission/revocation/drain callbacks. Configuration.hostServices must be supplied at actual canonical context construction. The original prepareRun issues the actual HanlinHostSession after record/container/namespace admission; the pre-mount Notebook factory must not await that future callback or fabricate a session. Delegated child conversation IDs remain distinct from the parent while preserving their original parent namespace, object reference and displayed scene.

No canonical factory is activated by this change. No shared-history UUID, SQLite, immutable namespace, writer cutover, current24 staged source, native binding, package pin, external bridge or native acceptance claim is changed.
