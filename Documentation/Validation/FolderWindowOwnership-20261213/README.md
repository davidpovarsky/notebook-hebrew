# Folder permission stays in the original editor window

The original FolderAccess presentation helper enumerated all connected scenes and selected the first key-window root on every retry. Workspace already has the actual editor window when requesting access to save attachments or rename a note. Choosing another scene could present that request over a different note, or try a background scene.

This change passes that existing UIWindow through the original permission alert, folder picker and retry alert. Presentation retains the chosen window while it waits for UIKit transitions. A hidden or non-foreground explicit window fails without falling back to a different one. Callers without an explicit origin still use a foreground scene, and the existing delegate ownership, bookmarks, security-scoped access and original dismissal/time limits remain intact. An editor that has left its window cannot initiate a new permission prompt.

Two focused native methods are added to the existing FolderAccessTests source, preserving the two previously accepted delegate tests byte-for-byte. They use real UIWindow instances in the running native host: an explicit non-key origin must receive its own alert, and a hidden origin must fail even when another window is key. These are window-ownership checks, not a physical iPad multi-scene acceptance claim.

Swift6.4.3 frontend parsing for iOS and macOS passed. Parsing does not typecheck UIKit or execute tests. Apple compilation and both new native methods remain NOT_RUN until their exact source is built and exercised through the original native host. The accepted FolderAccess2 result remains bound to its earlier source4f4 and is not relabelled as acceptance of this change.
