on run argv
    set modeName to item 1 of argv
    set wantedAccountID to item 2 of argv
    set wantedFolderName to item 3 of argv
    set wantedFolderID to item 4 of argv
    if modeName is "create-note" then
        set htmlPath to item 6 of argv
        set htmlText to read (POSIX file htmlPath) as «class utf8»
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
            if modeName is "create-note" then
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
