# Managed local draft recovery — isolated follow-on

## Status and source boundary

This checkpoint follows frozen managed-workspace source
2e518b92663379d654b4ff7e0511dfa6d99fddb2, tree
cc6f2eaddf0f2eb369ce2443b4ddd976d0ddf54b. Its local parent
6b02476f1fdf70d73608d12e8f5427e70e6178db has that identical tree.
Work is isolated on experiment/managed-draft-recovery-20261201; the frozen
workspace branch and normal release source are unchanged.

The source implements local recovery of user input. Native compilation,
the 13 workspace scenarios, these six durability scenarios and mounted-app
acceptance are pending at source handoff. The original workspace probe is
byte-identical; the sole Apple owner will run its 13 cases and the new six
against this same final follow-on pin once. The unchanged paragraph client,
controller and editor reuse their accepted 13-case/SwiftUI evidence from
3bfa7482adc7ca0c5ee4ead2aaca72254bf08dc2.

This is not an authoritative document store, credential owner, automatic write
queue, background sync engine, whole-document mirror or promise of offline
conflict merging. Native document reads/writes, leases, creation identities and
the metadata-only creation journal remain with the existing Pinkha owner.
Only synthetic content is admitted by the experiment's existing user flow.

## Existing primitives and storage decision

Notebook's generic FileOperations.replace does not provide authenticated scope
or OS-protected local-input storage. The private NotesSyncDurableFile in
Packages/NotesSyncKit/Sources/NotesSyncKit/NotesSyncStorage.swift supplies
atomic-write/file/directory sync behavior but is a synchronization-ledger
implementation, not a public protected draft owner.

At Pinkha facade source bff971074bc8fed119d44dfe15d2c1098fdf2108,
AnyNativeLibraryRecovery is explicitly memory-only.
AnyProtectedCreationJournal persists mutation identity/fingerprint/status,
not title or paragraph text. The private protected-file helper in
AnyNativeAttachmentIntentStore supplies the established caller-input policy:
owned private directories, descriptor-relative no-follow access, exclusive
locking, protected files, backup exclusion and synced publication. The new
ManagedNotebookDraftStore applies that policy to its own local-input child,
without copying journal authority or inserting content into the native journal.

The root uses the unchanged
PinkhaEmbeddedAnyLaunchConfiguration.current().dataDirectory and
credentialService. Only the NotebookLocalDraftsV1 child belongs to this
store. It does not write a native account directory, configuration, wallet or
Keychain record. The native owner's current config/paths.go account listing
requires a child containing its own wallet.key; this dedicated child does
not meet that condition.

The scope includes the exact launch namespace, account ID and Space ID. The
namespace incorporates the existing canonical runtime directory and credential
service name, then is hashed. File names are SHA-256 of canonical scope JSON;
neither credentials nor endpoints are stored. Text remains local plaintext
protected by the operating system, not separately encrypted by this code.

## Durable record and publication

Each record contains format version, exact scope, monotonic revision and one
recovery value or a tombstone. The value can contain an unresolved paragraph
(object/block IDs, previous version, title, exact entered text and possible
submission flag) and a creation intent (same UUID, title, first paragraph and
submission uncertainty). It contains no whole native snapshot or token.

The actor grants one claim per scope. Every save/clear is fenced by that
claim's UUID and revision. A newer admitted revision supersedes older requests
even when its I/O fails. A retired claim cannot write. A clear is a durable
revisioned tombstone; it does not unlink a record or cancel a native mutation.

The child is owned/private (0700); files are regular, owned, single-link and
0600. File/directory operations use descriptor-relative no-follow checks and
inode/name validation. An exclusive process lock prevents a second store
writer. On iOS, files use Complete Until First User Authentication protection;
backup exclusion is set and verified on new and existing paths. The simulator
exception covers only unavailable file-protection attributes, never backup
exclusion. Physical locked-device behavior still needs its own acceptance.

Publication writes a bounded private staging file, synchronizes it, verifies
the expected previous bytes, atomically renames, synchronizes the directory
and file, and verifies final identity/content. Only that completed sequence
returns success. The writer records its exact last attempted publication
separately from durable success. If rename succeeds and later sync fails,
a subsequent save can recognize only those exact owned bytes and publish a
newer revision. Unknown external bytes are refused. Observing bytes is never
a durability receipt.

Limits are 2 MiB per record, 16 MiB total, 128 scope records and 32 retained
orphan staging files. Entered paragraph/body text is bounded at 256 KiB and
title text at 64 KiB for local recovery, allowing invalid-for-native input to
remain recoverable. Native creation still enforces 512-byte titles and
64-KiB paragraphs; display titles remain bounded separately. There is no
silent truncation, automatic eviction or removal of unknown files. Quota,
protection, corruption and sync failures retain local text and require review
or a successful later local save.

## Authentication and lifecycle integration

A mount validates its legitimate owner before loading and again afterward.
Only a still-current same-account/Space owner can receive recovery. An
activation barrier installs the selected recovery before observation begins;
a revoked loading mount cannot clear an existing record with an empty
controller. Same-process cached recovery explicitly distinguishes no cache
from an intentional nil tombstone, preventing a failed clear from resurrecting
older disk content on a later mount.

SwiftUI observes the exact-byte-equatable recovery snapshot. One main-actor
worker coalesces local changes and serializes file operations. Completion of
an earlier save cannot clear pending/error state for newer text. A storage
error remains visible until durable confirmation of the latest revision.
Retry performs local file I/O only. Text remains visible/selectable. A sudden
kill before the latest local durability confirmation can still lose those
not-yet-confirmed keystrokes; the saved status applies only to the confirmed
revision, not every pending input event.

A paragraph recovered after restart requires a fresh live read and an explicit
restore choice before Save. The retained base is not silently reused as
current native authority. An unsent creation restores the same UUID and asks
for server-readable-storage consent again.

Before native creation may be invoked, the local worker durably prepares the
same input as potentially submitted. A process crash in the gap between that
preparation and dispatch must restore reconciliation-only uncertainty: missing
metadata or a nil reconciliation result is not proof of non-dispatch. The
controller separately marks actual invocation immediately before its native
create closure, with no intervening suspension. A controlled cancellation or
revocation before invocation can capture/flush the proven unsent state under
the same UUID; it remains editable and requires renewed consent. There is no
implicit retry or replacement creation ID.

The admitted paragraph PATCH is likewise preceded by local durability of its
exact draft. The unchanged client retains its before/after lease checks, CAS
and verified readback. Failure to save local recovery prevents forwarding the
PATCH and preserves the draft; it does not weaken native checks.

Ordinary Close/Change Space first resolves the user's local-draft choice and
then freezes editing while flushing. Failure blocks normal navigation.
Forced owner revocation/presenter removal captures input synchronously,
invalidates and hides old-account content immediately, then drains only local
file I/O. Native operations are still drained by the parent owner. No consumer
drain waits for a native call or for itself. A later same-scope attach joins
retired local workers before claiming the record again.

## Focused acceptance packet

Run only by the sole Apple owner from the exact committed source, using a new
absolute evidence directory:

~~~bash
bash Experiments/ManagedWorkspace/validate-draft-recovery.sh \
  <full-final-source-sha> <new-absolute-evidence-directory>
~~~

The script compiles/runs the unchanged 13 workspace cases and the new six
durability scenarios at the same source pin, then performs an Apple SwiftUI
typecheck of the actual workspace view and Theme source. Core/probe builds use
Swift language mode 6; UI typechecking matches NotebookKit's declared mode 5,
with the exact macOS 27 deployment target. A small generated
Bundle.module type stand-in replaces only SwiftPM's generated resource
accessor; it does not test resource lookup or mounted runtime integration.
The old 13 paragraph component scenarios are not rerun. If a concrete failure
requires a fix, reuse unaffected results and rerun only the failed/affected
gate under the owner's control.

| New scenario | Concrete acceptance |
|---|---|
| Abrupt exit and unsent reopen | A child process durably saves and exits without cleanup; the next process reads exact Unicode input and UUID. Current native read/review and fresh creation consent are required; zero native writes. |
| Prepared crash and controlled abort/revoke | The real preparation worker flushes a creation before abrupt exit; restoration stays reconcile-only on nil/absent metadata. Separate controlled validation refusal invokes abort. Revocation while local preparation is gated makes zero native writes and preserves the editable same-ID unsent state after the final local drain. |
| Revision, claim and completion races | Newer tombstones reject old saves; retired claims are refused; an older worker completion cannot report a newer pending clear saved. |
| Scope isolation | Another launch namespace, account or Space cannot recover local content; a mismatched recovery value cannot enter the consumer. |
| Failed publication and quota | Real filesystem publication reaches rename, then the DEBUG-only seam throws before directory sync. Newer edited text can subsequently flush; the earlier error stays visible until confirmation. Quota refusal retains exact visible input and later bounded input can recover. |
| Protected paths and exclusive ownership | A second writer, symlink, hardlink, permissive file mode or missing backup exclusion is refused without modifying retained/linked bytes. |

The DEBUG seam injects a failure only; it does not bypass file ownership,
protection, path, locking or sync checks. The probe uses real Darwin filesystem
operations and synthetic temporary directories. macOS results do not prove
iPad lock-state protection or OS kill timing. All test output, toolchain,
source pin and log hashes must be retained by the native owner. At source
handoff, these are requested gates, not PASS claims.

## Remaining product gates

Actual combined-runtime app compilation and reachable iOS create/list/edit
execution remain separate from these focused checks. The facade still matches
the byte-identical bff97107 public API, now included in the native owner's
frozen product source 65fef49371785922c4e17ebe47095823307b4631; the opt-in
profile remains verified-unified-managed-v1, one combined Lib. Qualified
binary and mounted-app evidence belong to that owner.

After native compilation, use synthetic accounts to test force termination
and reauthentication, local save failure followed by retry, explicit discard,
account/Space switching, and physical iPad locked/background protection.
Inspect unknown/uncertain creations without replacing or discarding their
native journal entries. Local success does not establish native success.

This increment does not close the broader P1 gaps: automatic offline mutation
queue/merge, wholly lost native creation identity, common document UUID
mapping, managed identity/recovery UX, richer blocks/attachments, macOS owner
composition, migration or two-app product acceptance. No production merge,
release version change, Shortcut change, signing or TestFlight is included.

## Localization

Eleven new Hebrew/English keys are canonical in
Tools/Localization/managed-draft-recovery-he.json. A temporary generator
output was checked before copying only the 14 changed catalogs; every prior
catalog line and the other 12 generated outputs remained identical.
Tools/Localization/generate.py --check verified 5,953 keys and matching
format arguments on Google. This is source/generator evidence only.
