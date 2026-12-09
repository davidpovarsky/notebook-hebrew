# Optional Nextcloud synchronization

Notebook can keep a local working copy of one Nextcloud folder. Notes and attachments remain ordinary files that the existing workspace opens and edits. This feature is separate from Apple Notes import and does not require the Nextcloud Files provider.

## Connect

1. In Nextcloud, create an existing folder dedicated to the notebook and create an **app password** in **Settings → Security**.
2. Open **Nextcloud** in Notebook settings. Enter the HTTPS server base address, account ID and app password. A server installed below a path is supported, for example `https://cloud.example.com/nextcloud`. Enter the base address, not the full DAV address.
3. Use **Choose server folder** to browse collections, or enter the relative folder path. **Test and save connection** verifies that the folder can be listed before saving the connection.
4. Choose **Synchronize now**. The local folder is added to the existing Notebook workspace. **Synchronize when Notebook opens** also requests synchronization when Notebook enters the foreground, with a minimum 60-second interval between automatic attempts.

During a run, **Pause synchronization** requests cancellation. Notebook keeps the current operation owned until it actually ends; a second run cannot overtake it. Completed file checkpoints remain intact. The paused preference survives reopening and suppresses automatic attempts until **Resume synchronization** is chosen. Cancelling the parent foreground task also cancels its owned work.

No credentials or server are supplied by the application. A live account and an existing accessible folder are required to connect. Credentials are entered on the device, never in source code or tests. The account ID must be the server's actual user ID, which can differ from its display name.

## Behavior

| Situation | Result |
| --- | --- |
| New remote file or folder | Download to the local workspace. |
| New local file or folder | Create remotely without replacing an existing remote file. |
| Only the local file changed | Upload using the last known strong ETag as an `If-Match` precondition. |
| Only the remote file changed | Download conditionally and recheck local contents inside a coordinated write before replacing them. |
| Both sides changed, including an initial name collision | Keep the local original and a sibling recovery copy of the server contents; show the conflict in settings. |
| Choose the local version | Conditionally upload it. Keep the existing server recovery copy. |
| Choose the server version | Save a recovery copy of the local contents before the coordinated replacement. |
| Either side changed after a conflict was displayed | Refuse the stale resolution and request another synchronization/review. |
| A previously synchronized item is missing on either side | Report it; do not delete the remaining version or recreate the missing item. |
| Interrupted run | Retain a checkpoint after every completed item; the next attempt continues from the verified versions. |
| Disconnect or change the selected folder | Retain downloaded notes and attachments on the device. |

Recovery files include `.notebook-nextcloud-conflict-` in their names and stay beside the original note, preserving relative attachment links. They are excluded from automatic uploads. Conflict resolution is explicit; there is no automatic text merge or deletion propagation. Renames consequently appear as a new path and a preserved missing-path record.

Subfolders, empty folders and binary attachments are supported. The integration does not convert arbitrary files into notes: Notebook's existing file-type support determines what can be opened in its editor. `.git`, `.Trash`, `.DS_Store`, AppleDouble files and recovery copies are excluded. A synchronization is limited to 20,000 entries, less than 32 nested components, 4 MiB per directory listing and 64 MiB per file.

Synchronization runs on foreground entry or on the manual command. It is not a continuous background service on iOS, and it does not observe Apple Notes closing. Offline local editing remains available; the next successful synchronization handles the changes.

## Storage and safeguards

- App passwords are held in the device Keychain using a per-connection identifier and `kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly`. User defaults contain only the server, account ID, selected folder and sync preference.
- Local contents are below `Documents/Nextcloud/<connection ID>/<folder name>`. Connection manifests are below `Application Support/Notebook/NextcloudSync`, outside the note folder. The note files remain the content source of truth.
- HTTPS is required. Production sessions use ephemeral storage with no persistent credential store or cookies. Redirects are refused, so authorization is never forwarded to a redirected destination. Standard system certificate validation remains enabled.
- DAV URLs must remain inside the selected collection and origin. Traversal components, encoded separators, control characters, duplicate entries and case aliases are refused. Local symbolic links are refused. Canonical path components account for macOS `/var` and `/private/var` aliases.
- The DAV parser uses only successful `DAV:` property blocks and rejects external-entity declarations and incomplete listings. Remote content is streamed with an enforced size bound, including responses without a trustworthy content length.
- A serial actor owns synchronization. Note reads and writes use `NSFileCoordinator` off the main actor. Writes use atomic replacement and the non-destructive coordination option `[]`, never `.forReplacing`. Existing open documents are saved through `NoteDocument.save(atOrInside:)` before synchronization.
- Uploads use `If-Match` or `If-None-Match: *`, followed by a conditional read to verify the uploaded bytes. Downloads recheck local content after network suspension. Servers without strong ETags cannot safely participate and are refused.

## Integration points

The new sources are discovered automatically by the existing NotebookKit target. Add this destination to the existing settings navigation:

```swift
NavigationLink {
    NextcloudSettingsView(workspace: workspace)
} label: {
    Text("Nextcloud")
}
```

Install one foreground modifier at the workspace root:

```swift
.modifier(NextcloudForegroundSync(workspace: workspace))
```

The modifier waits until the workspace has read its locations, so synchronization cannot race the initial workspace restore. The manager also serializes manual, automatic and conflict-resolution operations. Hebrew additions are provided in `Tools/Localization/nextcloud-he.json`; the integration owner generates the shared localization resources once after all feature branches are combined.

## Verification

The native tests use temporary local files, a controllable in-memory DAV peer, and an injected `URLProtocol` fixture. They exercise incremental round trips, first-import collisions, conflict resolution and recovery, concurrent local/remote edits, interrupted runs, deletion preservation, nested attachments, empty folders, path confinement, HTTPS/ETag validation, DAV parsing and conditional HTTP headers. They never use a real account or write to a user's server.

The native suite passed 19 tests on the authorized Mac, including refusal of an oversized HTTP response. A separate SwiftUI/Keychain compilation passed with explicit workspace/document compile stubs. The integrated application's own compilation remains a separate gate, and a real-account acceptance run requires the owner's Nextcloud configuration. Test receipts and exact revision are recorded by the integration owner; a fixture pass is not a claim of a live Nextcloud server test.

## Protocol references

- [Nextcloud WebDAV basics](https://docs.nextcloud.com/server/stable/developer_manual/client_apis/WebDAV/basic.html)
- [RFC 4918: WebDAV](https://www.rfc-editor.org/rfc/rfc4918)
- [RFC 9110: HTTP conditional requests](https://www.rfc-editor.org/rfc/rfc9110.html#name-conditional-requests)
- [Apple URLSession byte streaming](https://developer.apple.com/documentation/foundation/urlsession/bytes(for:delegate:))
