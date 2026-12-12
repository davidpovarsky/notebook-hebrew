# Notebook displayed-conversation lifetime intake

Status: **source candidate; seven new native cases NOT_RUN**. The existing
staged consumer24 vector, its natural 23-pin lock and original A2UI receipt are
unchanged. This intake does not change a product SDK pin or activate a factory.

## Inputs and ownership

- Notebook base: 5c9ef1b1ec572cd53ea239c7183e68776d74ca7a.
- Isolated branch: fix/notebook-hanlin-lifetime-intake-20261212-5d1c1ec6.
- Original producer composition: 19cda64d0af61271c1feea76de2bcfae132edbd1.
- Required producer successor: 64eb4b41c3b5053e41da5d40246324d592e084d4,
  with the reviewed optional validateFinalWriteAuthority API, defaulting to the
  original strict source validator. Lifetime source SHA-256:
  27acd50788d9c8e75f770ebe5f3b27643a1a3f1d67a0bdefbd6e274db2b2d798.
  This producer's new native cases have not been run.
- Original Kit: fc4b0aca347e6ad9f9172231b3f06d0fba184fea.
  TorahInspectorAICapability.swift SHA-256:
  21c26c035b2c9fc10c95a6251f2b375f31c0ec4e10bb6790f5034d57f09754ff.

Only the Notebook renderer adapter, explicit existing-product dependencies of
its test target, seven new test methods and these documents change. Original
Kit/native binding, Torah/bridge files, old tests, current24 fixtures, app graph,
resolved locks and source authority stay byte-identical.

## Actual factory integration needed

The existing public factory has this signature:

    @MainActor (NotebookHanlinSourceScope) async throws -> NotebookHanlinInstallation

The canonical owner must supply its existing Application context, original
record, actual execution-scene identity and scoped host-services factory. It
creates the producer lifetime under those original authorities and returns:

    NotebookHanlinInstallation(
        lifetime: suppliedOriginalLifetime,
        validateOriginalScope: existingServicesScopeValidator,
        revokeOriginalScope: existingServicesScopeRevoker,
        drainOriginalScope: existingServicesScopeCheckedDrain
    )

The names above identify required supplied values; they are not a new provider
API or a production default. No current Notebook caller installs such a
factory. The existing makeAI projection therefore continues to return nil
until the canonical owner really installs one.

The producer active validateSource callback must check the full captured
Notebook binding and Kit context as well as its original service authority.
Its optional final-write callback must instead check the original, still-valid
canonical account/record/native-writer authority for the captured writes. The
producer retains its original record identity, mutation scope and CAS barriers.
Neither context retirement nor this adapter grants a new write permission.
The supplied service revoker closes new operation admission synchronously.
Its normal-close policy must preserve only the actual authority for captured
writes through the lifetime drain, then join/release its service scope.
A genuine account or native-authority revocation must still reject the final
write. No current production supplier has established this composition.

## Lifecycle covered by this source

The renderer passes the same lifetime to the original HanlinConversationView.
A weak identity claim fence prevents duplicate wrappers from adopting it before
the real ChatView binds. The fence contains no runtime, session or data store.

The child surface has no terminal onDisappear callback. Terminal Kit retirement
and actual host/source replacement synchronously close the same displayed
owner and supplied host-services scope. The already-cached join awaits both
original barriers even when one fails. Late factory results are claimed only
once and retired through their same producer owner before successors proceed.

The Kit's own AISurface currently retires on its onDisappear. Its lifetime first
sets active=false, clears the source predicate, then invokes onContextRetired.
The consumer tests intentionally isolate the child cover from that separate
Kit policy. They cannot be cited as whole-Kit fullscreen or two-scene acceptance.

## New original-host tests

All seven methods are in NotebookHanlinDisplayedLifetimeTests.swift. They
require @testable AI_Hanlin in the original Application host, its sole registered
context and an actual configured host-services factory. Missing context/services
is a test failure. The fixture creates and deletes only owned test rows in that
original context, uses an actual foreground UIWindowScene and Notebook
Workspace/NoteDocument/native binding, and keeps the original source file
unchanged. It does not start a model turn or execute a tool.

| Test | Contract |
| --- | --- |
| One supplied lifetime / two installations | A second wrapper cannot revoke or adopt the already-claimed original handle before mount. |
| Real conversation child cover | The real original ChatView mounts once, survives a temporary native full-screen cover, then retires only at the explicit Kit callback. |
| Factory replacement | Replacement remains unavailable until the same displayed owner and service drain actually finish. |
| Terminal failure / task / services | Original retained task cancellation is not completion; all joins finish, the original error persists, and a reentrant retire does not start a second drain. |
| Late factory completion | A candidate returned after source retirement is drained without mounting; preparation never self-awaits. |
| Native binding retirement | Neither the lifetime nor installation admits the invalidated native source. |
| Same-ID row replacement | A different original row cannot replace the lifetime's captured canonical object merely by reusing its UUID. |

The deliberately injected original-owner retirement error checks consumer
propagation and all-barrier joining. It does not claim a real persistence-fault
acceptance; the producer's separate original-store tests cover that contract.

## Existing acceptance routes, kept distinct

The recovered source-only pointer ledger is:

    /mnt/development/projects/evidence/notebook-editor-uikit-reload-5d1c1ec6/original-torah-native-route-pointers-01/POINTERS.json

SHA-256: 682eea4c413a0430f7aa4e773f606337795f3cbfd29c19bee327139fd78f4ece.

- Session15: immutable Notebook eaed71c20cece34c7a85f2ee760a755a4a4390b6,
  Documentation/Validation/Torah-Session15-20261211/raw/native-session15-01/run_session15_v2.py,
  SHA a288d1d0ec58719c300ce918ef663cc50208da0781230a3da04c71a2bb36436c.
  Original macOS SwiftPM build/list/test route in NotebookTorahIntegration;
  exact filter NotebookTorahSessionTests. Historical actual acceptance:
  RESULT23ed98ca / FULLaebdbcae, 15 pass / 0 fail / 0 skip at source0e9.
- Workspace11: original run_workspace11.py SHA174fe3e1a33a55dc0d9e11e3f8591eff5a86e7ffdadd03e2d525841595502466,
  actual RESULT714e033d / FULL734a7a7c, 11 pass / 0 fail / 0 skip.
- Workspace14: original run_workspace14.py SHAcc0d31a462584e8a0ac7fcea931aa4ae482ec923b7820423408eb67f10ed3059,
  actual RESULTec09d316 / FULL4bf9b380 at b0f404cc318483f82bdd37d5e1dde0b2c30464f8,
  14 pass / 0 fail / 0 skip. It includes the original11; counts are not additive.

The Workspace project is
Packages/NotebookTorahIntegration/NativeTests/iOS/NotebookTorahNativeHost.xcodeproj,
scheme NotebookTorahNativeHost, target NotebookTorahNativeTests, class
NotebookWorkspaceTorahOwnershipTests. Its original PBX SHAe41038f6 is unchanged
from0e9 to b0f and declares only NotebookKit, NotebookTorahIntegration and
TorahInspectorCore.

Those original regressions can be rebound to a genuinely affected source after
their exact dependency/host qualification, without inventing a new runner.
They do not compile AI_Hanlin or accept this new renderer. The seven consumer
cases require the original full Application native-host route, current producer
source/native acceptance, actual host-services composition, fresh compile/list
and exact native reconciliation. No run is claimed by this document.
