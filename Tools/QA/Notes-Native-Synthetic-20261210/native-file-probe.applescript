on run argv
    set operationName to item 1 of argv
    set accountID to item 2 of argv
    set folderID to item 3 of argv
    set folderName to item 4 of argv
    set noteID to item 5 of argv
    set noteTitle to item 6 of argv
    set assetPath to item 7 of argv
    if folderName is not "Notebook Synthetic QA edd324e7-2d29-453a-8f02-740d0aff92e7" then error "Unexpected synthetic scope"
    if noteTitle is not "NBQ edd324e7 02 עברית ותמונה" and noteTitle is not "NBQ edd324e7 03 PDF" then error "Unexpected synthetic note"
    with timeout of 25 seconds
        tell application "Notes"
            set targetAccount to account id accountID
            set targetFolder to folder id folderID of targetAccount
            if name of targetFolder is not folderName then error "Folder mismatch"
            set matches to every note of targetFolder whose name is noteTitle
            if (count of matches) is not 1 then error "Note scope ambiguous"
            set targetNote to item 1 of matches
            if id of targetNote is not noteID then error "Note ID mismatch"
            if operationName is "attach-pdf" then
                if noteTitle is not "NBQ edd324e7 03 PDF" then error "PNG write must never be repeated"
                if (count of attachments of targetNote) is not 0 then error "PDF note already has an attachment"
                make new attachment at targetNote with data (POSIX file assetPath as alias)
                return "PDF_ATTACHMENT_COMMAND_COMPLETED"
            end if
            if operationName is not "save-existing" then error "Unknown operation"
            set attachedFiles to get every attachment of targetNote
            if (count of attachedFiles) < 1 or (count of attachedFiles) > 2 then error "Unexpected attachment count"
            set firstAttachment to item 1 of attachedFiles
            if noteTitle is "NBQ edd324e7 03 PDF" then
                set expectedName to "fixture.pdf"
            else
                set expectedName to "fixture.png"
            end if
            if name of firstAttachment is not expectedName then error "Unexpected attachment name"
            save firstAttachment in (POSIX file assetPath)
            return ((count of attachedFiles) as text) & tab & (id of firstAttachment)
        end tell
    end timeout
end run
