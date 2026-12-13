# Current original source graph — 2026-12-13

Status: **SOURCE_REVIEWED; RESOLVE/APPLE/NATIVE NOT_RUN**.

The consumer candidate uses anytype-swift
`e16c4ddffa7b6e594e50a2296b36556398c902c3`.
An isolated source root was materialized from existing original Git objects at
`/mnt/development/projects/notebook-anytype-e16-consumer-daniel`.
HEAD is detached at that exact revision; tracked status was clean. The selected
Modules, original ManagedDocuments controls and policy files total 77,773,285
bytes. No producer source was modified. Git objects are read through the
existing `pinkha-shira-v3-49d39a71.git` alternate, so its retained objects must
remain available.

The first shared clone attempt refused an unavailable historical promisor
object with lazy fetching disabled. Its failure was not treated as source
corruption or repaired by editing the producer. A fresh isolated Git index and
object alternate then checked out the required existing e16 objects directly.

## Source joins against recovered b849

| Original file | e16 blob | Review |
|---|---|---|
| PinkhaAnyNative/AnyNativeManagedWorkspace.swift | f32d06d4b552ea26fd342233bd7819818f140172 | Ordinary attach/operation/register/revoke/drain API preserved; selected-writer wrapper absent |
| PinkhaAnyUI/AnyUIPresentationLifetime.swift | 45cc719e6aebc1559620589710fa6acf78f7656c | Exact b849 blob |
| PinkhaAnyUI/AnyNativeLibraryRecovery.swift | 2dc44f49015e653e92030ef200d0a07da7a18486 | Exact b849 blob |
| PinkhaAnyHost/AnyManagedSourceContract.swift | ec14a104d8fb7993c0322d3aad9ba812f021ae87 | Exact b849 blob |
| PinkhaAnyHost/AnyManagedWorkspaceSources.swift | 9f76d50c8c7a8d1b369d2f38033ac8ec4daf1547 | Exact b849 blob |
| UnifiedDocumentsSDK/ManagedDocumentsAdapter.swift | c057a40ec0cfaa1f5ce234b2db80aae5fd580b8e | Text-input checks delegated to original UnifiedTextEditInput |
| UnifiedDocumentsSDK/DocumentContract.swift | c9a85e379df8bf782a3fef61dc83b27c918c61e8 | Editable-block traversal delegated to original UnifiedEditableBlocks |
| UnifiedDocumentsSDK/NativeStructuralAssets.swift | 9ce79a7d66ca54c4056dc4ee773edf0ecf9f8dd5 | Exact b849 blob |

The candidate native workspace does not contain b849's selectedApplication,
selectedWorkspaceOwner or `performSelectedEditorOperation` wrapper. Ordinary
document/source/export operations do not use that wrapper. This source review
does not establish selected structural-writer support or authorize turning on
rich/shared writes; that path needs the actual producer cohort and acceptance.

## Dependency manifests and supported overrides

| Original manifest | e16 blob |
|---|---|
| PinkhaAnyNative/Package.swift | 93665ff9ce27ffac72c6ba83a048368e02db15b0 |
| PinkhaAnyUI/Package.swift | fabc50ea7877e601d0c4f5755c165294768c9152 |
| PinkhaKit/Package.swift | 17e64253dcb65f8f231f565511424edc6c2785ae |
| PinkhaAnyHanlin/Package.swift | 4cc64486c1ff3b9959a278471282dbdfc83db040 |

PinkhaAnyNative, PinkhaAnyUI and PinkhaAnyHanlin support the original absolute
`TORAH_INSPECTOR_KIT_ROOT` override. PinkhaKit instead retains its URL dependency
without that environment override. All four select
`fc4b0aca347e6ad9f9172231b3f06d0fba184fea` by default.
An exact clean fc4 checkout is available at
`/mnt/development/projects/notebook-torah-fc4-consumer-daniel`;
its Package.swift blob is `5ec0de7727f3e99768c8f49d95734c74d90c1571`.
The historical Native96c94-versus-Kitfc4 mismatch is not a current e16 blocker.
Actual resolution must still prove one package identity for path and URL edges.

Native/UI/Hanlin packages require `../../Dependencies/Hanlin`. That physical
root must join the same qualified Hanlin SDK as the Notebook app. The current
Hanlin source candidate is
`621ab8ce82f122063c0c879219cfa1b1d93fd229`, with the original installer and the
20-product union. PinkhaHanlinUI adds PersistenceAdapters, ChatCore, ScriptUI,
AgentActivityCore and AgentActivityUI to Notebook's 15-product app union.
Installation remains a separately evidenced gate; a present source directory
does not establish an installed SDK.

## Native artifact profiles

The original ProtobufMessages manifest selects distinct paths:

| Original PINKHA_ANY_NATIVE_ARTIFACT profile | Original binary path |
|---|---|
| verified-unified-managed-v1 | Dependencies/ManagedMiddleware/Lib.xcframework |
| verified-unified-managed-source-v1 | Dependencies/ManagedSourceMiddleware/Lib.xcframework |
| verified-unified-managed-structural-v1 | Dependencies/ManagedStructuralMiddleware/Lib.xcframework |
| verified-unified-managed-network-v1 | Dependencies/ManagedNetworkMiddleware/Lib.xcframework |
| verified-unified-managed-complete-v1 / complete-rich-v1 | Dependencies/ManagedCompleteMiddleware/Lib.xcframework |

The historical d527/managed artifact cannot be assumed to contain later
source-v1 or complete-rich capabilities. A build must record the actual
qualified profile, binary/source receipt, resources and original hosted
entitlements. This review performs no artifact copying or Apple job.


## Independent original native-host SDK profile

The actual e16 `Tools/Hanlin/application-source.json` already declares the
original `application-v1` profile at Hanlin
`73ff7415a09fa4884ac7dc7447e9a76a6b5c8548`. Its 16 products exactly equal the
union requested by PinkhaAnyNative, PinkhaAnyUI and PinkhaAnyHanlin. It does not
supply current NotebookApp H6 tool preparation or M05bc TextStudio instances.

The unchanged e16 preparation wrapper delegates to its exact original
installer SHA256
`783e10837e4203056b0505104fae75d2debb77fc793ae4a538a419bb6a321076`
and native helper
`3be7bccbde64f269d837713740a4edbca9a2868118755fd78393b51f0a614a66`.
It verifies the committed producer graph, selected products, original API
source, actual native installation and full physical inventory. This profile
is being installed in a separate owned GCP root; prepared controls and the
unchanged contract are under `Verification/SDK73ff/`. A preparation record is
not an install or native PASS.

Direct Mac inspection also confirmed that Lilach's accepted R129 Native52
ran the PinkhaKit component with fc4, without Hanlin/PinkhaAnyNative. Its result
is retained in that exact scope and is not the full native-host closure.
