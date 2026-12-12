on run argv
    set modeName to item 1 of argv
    set wantedAccountID to item 2 of argv
    set wantedFolderName to item 3 of argv
    set wantedFolderID to item 4 of argv
    if modeName is "create-note" then
        set htmlPath to item 6 of argv
        set htmlText to read (POSIX file htmlPath) as «class utf8»
    else if modeName is "create-note-inline" then
        -- Only the manifest's three asset-note heading labels; no binary regeneration.
        set htmlText to item 6 of argv
    end if
    with timeout of 25 seconds
        tell application "Notes"
            if wantedAccountID is "" then
                set targetAccount to default account
            else
                set targetAccount to account id wantedAccountID
            end if
            set actualAccountID to id of targetAccount
            if modeName is "create-folder" or modeName is "inspect-folder" then
                set matches to every folder of targetAccount whose name is wantedFolderName
                if modeName is "inspect-folder" then
                    if (count of matches) is 0 then return "NOT_FOUND" & tab & actualAccountID & tab & "0"
                    if (count of matches) is not 1 then error "Synthetic folder is ambiguous" number 1701
                    set targetFolder to item 1 of matches
                else
                    if (count of matches) is not 0 then error "Synthetic folder already exists; inspect without recreating" number 1702
                    set targetFolder to make new folder at targetAccount with properties {name:wantedFolderName}
                end if
                if name of targetFolder is not wantedFolderName then error "Folder identity readback mismatch" number 1703
                return (id of targetFolder) & tab & actualAccountID & tab & ((count of notes of targetFolder) as text)
            end if
            set targetFolder to folder id wantedFolderID of targetAccount
            if name of targetFolder is not wantedFolderName then error "Folder scope mismatch" number 1704
            if shared of targetFolder then error "Synthetic folder unexpectedly shared" number 1705
            set wantedTitle to item 5 of argv
            if modeName is "create-note" or modeName is "create-note-inline" then
                if (count of (every note of targetFolder whose name is wantedTitle)) is not 0 then error "Synthetic title already exists; do not duplicate" number 1706
                set targetNote to make new note at targetFolder with properties {name:wantedTitle, body:htmlText}
            else
                set wantedNoteID to item 6 of argv
                set targetNote to note id wantedNoteID of targetFolder
            end if
            if (name of targetNote) is not wantedTitle then error "Note title readback mismatch" number 1707
            set nativeNoteID to id of targetNote
            set scopedMatches to every note of targetFolder whose name is wantedTitle
            if (count of scopedMatches) is not 1 then error "Note folder membership ambiguous" number 1708
            set scopedNote to item 1 of scopedMatches
            if (id of scopedNote) is not nativeNoteID then error "Note folder identity mismatch" number 1708
            set targetNote to scopedNote
            if (password protected of targetNote) or (shared of targetNote) then error "Synthetic note unexpectedly protected/shared" number 1709
            if modeName is "body" then return body of targetNote
            if modeName is "plaintext" then return plaintext of targetNote
            if modeName is "attach" then
                if (count of attachments of targetNote) is not 0 then error "Attachment exists; inspect without adding" number 1710
                set sourcePath to item 7 of argv
                set attachmentObject to make new attachment at targetNote with data (POSIX file sourcePath)
                return (id of attachmentObject) & tab & (name of attachmentObject)
            end if
            if modeName is "inspect-attachments" or modeName is "attach-sequential" then
                set priorObjects to every attachment of targetNote
                set priorIDs to {}
                set inventoryText to nativeNoteID & tab & wantedTitle & tab & ((count of priorObjects) as text)
                repeat with priorObject in priorObjects
                    set priorID to id of priorObject
                    if priorID is in priorIDs then error "Duplicate native attachment ID; inspect without writing" number 1711
                    set end of priorIDs to priorID
                    set inventoryText to inventoryText & linefeed & priorID & tab & (name of priorObject)
                end repeat
                if modeName is "inspect-attachments" then return inventoryText
                set sourcePath to item 7 of argv
                set expectedCount to (item 8 of argv) as integer
                if expectedCount < 0 or expectedCount > 23 then error "Attachment step out of scope" number 1712
                if (count of argv) is not (8 + expectedCount) then error "Expected ID argument count mismatch" number 1713
                if (count of priorIDs) is not expectedCount then error "Attachment count changed; inspect without adding" number 1714
                set expectedIDs to {}
                repeat with attachmentIndex from 1 to expectedCount
                    set expectedID to item (8 + attachmentIndex) of argv
                    if expectedID is in expectedIDs then error "Duplicate expected attachment ID" number 1715
                    if expectedID is not in priorIDs then error "Prior native attachment identity changed" number 1716
                    set end of expectedIDs to expectedID
                end repeat
                -- Same original native write, exactly once after the complete precondition.
                set attachmentObject to make new attachment at targetNote with data (POSIX file sourcePath)
                set newAttachmentID to id of attachmentObject
                if newAttachmentID is in priorIDs then error "New attachment reused an existing ID; do not retry" number 1717
                set postObjects to every attachment of targetNote
                if (count of postObjects) is not (expectedCount + 1) then error "Post-write attachment count mismatch; do not retry" number 1718
                set postIDs to {}
                repeat with postObject in postObjects
                    set postID to id of postObject
                    if postID is in postIDs then error "Duplicate post-write ID; do not retry" number 1719
                    set end of postIDs to postID
                end repeat
                if newAttachmentID is not in postIDs then error "New attachment missing after write; do not retry" number 1720
                repeat with oldID in priorIDs
                    if (contents of oldID) is not in postIDs then error "Prior attachment disappeared; do not retry" number 1721
                end repeat
                return newAttachmentID & tab & (name of attachmentObject) & tab & ((count of postIDs) as text)
            end if
            if modeName is "save-attachment" then
                set wantedAttachmentID to item 7 of argv
                set outputPath to item 8 of argv
                set attachmentObject to attachment id wantedAttachmentID of targetNote
                save attachmentObject in (POSIX file outputPath)
                return (id of attachmentObject) & tab & (name of attachmentObject)
            end if
            return (id of targetNote) & tab & (name of targetNote) & tab & ((count of attachments of targetNote) as text)
        end tell
    end timeout
end run
