# Apple Notes simplified setup (2026-12-03)

## User-facing behavior
The main Apple Notes settings screen contains a single enable switch, last recorded update, durable note count, contextual sync controls, shortcut installation/update, and an Advanced page. Advanced holds legacy file import, direction, permission-dependent automation, queued changes with undo, and diagnostics. The native note menu exposes queued copy and (only where the existing engine supports it) append.

## Destination and compatibility
A first-time setup creates an app-owned Documents/Apple Notes directory automatically. If an unrelated directory already exists, a fresh suffix is reserved rather than adopting that directory. The service persists its folder name and existing durable connection identifier. The root is resolved relative to the current sandbox instead of storing an absolute managed path. Missing or symlink-substituted destinations and corrupt saved configuration fail closed. Existing configured bookmarks, identity, files, checkpoint, outbox and import-only choices remain in place; no legacy directory is moved or recreated. Source folder nesting follows the metadata actually supplied by the Notes shortcut. No new access to the Notes database, unsupported outbound operations, automatic deletion or full-body replacement is introduced.

The switch can be turned off only after the durable inbound session is terminal and no uncertain outgoing claim remains. Turning it off does not discard the outbox or saved files; new imports and new outgoing claims are blocked. Direct explicit Shortcuts use on a fresh installation can establish the same managed folder. Notification automation still requires user permission and an installed supported route. Live Activity retains its default-on preference.

## Acceptance
Use isolated synthetic fixtures for fresh, reopened, legacy, collision, missing folder, corrupt configuration, disabled state, active inbound lease and outgoing claim. Run existing checkpoint/cancellation/service regression tests and native UI tests in English/Hebrew. Inspect actual iPad/iPhone layouts and verify the installed Shortcut path separately. Do not mark device or release acceptance as passed on source inspection alone.
