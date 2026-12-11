# Original SDK same-document reload retirement

## Problem

An active embedded host previously captured only the session and rich-block reference. Reloading the same document and same bytes in the same original controller could leave the supplied view mounted. A synchronous host activation callback could also reload that document before the old activation was installed.

## Source change

The existing controller emits an additive delegate completion at the final end of its original load operation. Legacy delegates retain a default no-op. The SDK session mirrors that exact controller loadCount as observable state; it does not create a second document version or storage authority. The embedded host captures and checks this native load identity before installation and while mounted. A nested load from the completion callback prevents the outer keepingPlace path from applying an obsolete scroll mapping.

The original NoteDocument atomic save, storage lease, CAS, checkpoint authority and external rendering-drain rules are unchanged. Removing a view does not prove an external renderer has drained.

## Acceptance boundary

The five original AppKit method bodies are unchanged. Five materially new native methods are listed in SOURCE.json, using the existing original NSWindow, hosting view, click fixture, and native controller. They cover same-document reload, callback reload, failed provider load, direct same-byte native load, and reentrant mapping retirement.

Independent source review a0971939 is conditional on original native execution. No new native method has run. Git diff --check passed; this is not native acceptance. Prior accepted editor receipts remain attached to their original source ranges and are not recounted here.
