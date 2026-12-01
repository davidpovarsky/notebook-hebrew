#if canImport(SwiftUI)
import SwiftUI

/// Experimental consumer mounted only by the legitimate runtime owner. The
/// rich preview has no asset authority; existing block text uses the bound
/// client's conditional write and verified reread.
@MainActor
public struct ManagedNotebookDocumentEditor: View {
    @Bindable private var controller: ManagedNotebookDocumentController
    @Environment(\.locale) private var locale
    @State private var previewSyntax: NoteSyntax = .markdown
    @State private var showingReloadChoice = false
    @State private var showingDiscardChoice = false

    public init(controller: ManagedNotebookDocumentController) {
        self.controller = controller
    }

    private var words: ManagedNotebookEditorWords {
        .init(hebrew: ["he", "iw"].contains(locale.language.languageCode?.identifier ?? ""))
    }

    public var body: some View {
        Form {
            Section {
                HStack(alignment: .top) {
                    if controller.isBusy { ProgressView() }
                    Text(verbatim: statusText)
                        .accessibilityIdentifier("managed.document.status")
                }
                if let snapshot = controller.snapshot {
                    Text(verbatim: snapshot.title.isEmpty ? words.untitled : snapshot.title)
                        .font(.headline)
                    if controller.isSessionActive {
                        DisclosureGroup(words.readDocument) {
                            if snapshot.singleParagraphSource != nil {
                                Picker(words.previewFormat, selection: $previewSyntax) {
                                    Text(verbatim: "Markdown").tag(NoteSyntax.markdown)
                                    Text(verbatim: "AsciiDoc").tag(NoteSyntax.asciidoc)
                                }
                                .pickerStyle(.segmented)
                            }
                            ManagedNotebookRichPreview(snapshot: snapshot, syntax: previewSyntax)
                                .id(snapshot.scope.generation)
                                .frame(minHeight: 280, idealHeight: 360, maxHeight: 420)
                                .accessibilityIdentifier("managed.document.preview")
                        }
                        DisclosureGroup(words.documentID) {
                            ManagedNotebookIdentityLabel(controller: controller, snapshot: snapshot,
                                                         unavailable: words.identityUnavailable)
                                .id(snapshot.objectID)
                        }
                        DisclosureGroup(words.readSource) {
                            Text(verbatim: snapshot.markdown)
                                .textSelection(.enabled)
                                .frame(maxWidth: .infinity, alignment: .leading)
                        }
                    }
                }
            }

            if let draft = controller.draft {
                Section(words.localDraft) {
                    if controller.phase == .editing {
                        TextEditor(text: Binding(
                            get: { controller.draft?.text ?? "" },
                            set: { controller.updateDraft($0) }))
                            .font(.body)
                            .frame(minHeight: 160)
                            .accessibilityLabel(words.paragraphText)
                            .accessibilityIdentifier("managed.paragraph.editor")
                    } else {
                        Text(verbatim: draft.text)
                            .textSelection(.enabled)
                            .frame(maxWidth: .infinity, alignment: .leading)
                    }

                    if controller.draftExceedsLimit {
                        Text(words.limitExceeded)
                            .foregroundStyle(.secondary)
                    }

                    if controller.phase == .conflict(.reviewLatest) {
                        Text(words.latestParagraph).font(.headline)
                        Text(verbatim: controller.latestParagraphText ?? "")
                            .textSelection(.enabled)
                            .frame(maxWidth: .infinity, alignment: .leading)
                        Button(words.useDraft) {
                            controller.continueWithRetainedDraft()
                        }
                        .accessibilityIdentifier("managed.draft.review")
                    }

                    if controller.isSessionActive {
                        HStack {
                            Button(words.save) {
                                Task { await controller.save() }
                            }
                            .disabled(!controller.canSave)
                            .accessibilityIdentifier("managed.paragraph.save")
                            Button(words.discard, role: .destructive) {
                                if controller.hasUnsavedDraft {
                                    showingDiscardChoice = true
                                } else {
                                    controller.discardDraft()
                                }
                            }
                            .disabled(controller.isBusy)
                        }
                    }
                }
            } else if controller.snapshot != nil, controller.isSessionActive {
                Section(words.chooseParagraph) {
                    if controller.editableBlocks.isEmpty {
                        Text(words.noEditableParagraph)
                    }
                    ForEach(Array(controller.editableBlocks.enumerated()), id: \.element.id) { index, block in
                        Button {
                            controller.beginEditing(blockID: block.id)
                        } label: {
                            VStack(alignment: .leading, spacing: 4) {
                                Text(words.block(block.textKind, position: index + 1)).font(.headline)
                                Text(verbatim: (block.text?.isEmpty == false ? block.text : nil) ?? words.emptyParagraph)
                                    .lineLimit(2)
                            }
                            .frame(maxWidth: .infinity, alignment: .leading)
                        }
                        .disabled(controller.phase != .ready)
                    }
                }
            }

            Section {
                Button(words.reload) {
                    if controller.draft != nil {
                        showingReloadChoice = true
                    } else {
                        Task { await controller.reload(.discardDraft) }
                    }
                }
                .disabled(!controller.canReload)
                .accessibilityIdentifier("managed.document.reload")
                Text(words.paragraphOnly)
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
        }
        .navigationTitle(words.title)
        .task { await controller.loadInitial() }
        .confirmationDialog(words.reloadQuestion,
                            isPresented: $showingReloadChoice,
                            titleVisibility: .visible) {
            Button(words.reloadKeepingDraft) {
                Task { await controller.reload(.keepDraft) }
            }
            Button(words.reloadDiscardingDraft, role: .destructive) {
                Task { await controller.reload(.discardDraft) }
            }
            Button(words.cancel, role: .cancel) {}
        } message: {
            Text(words.reloadExplanation)
        }
        .confirmationDialog(words.discardQuestion,
                            isPresented: $showingDiscardChoice,
                            titleVisibility: .visible) {
            Button(words.discard, role: .destructive) { controller.discardDraft() }
            Button(words.cancel, role: .cancel) {}
        } message: {
            Text(words.discardExplanation)
        }
    }

    private var statusText: String {
        switch controller.phase {
        case .loading: words.loading
        case .ready: words.ready
        case .editing: words.editing
        case .saving: words.saving
        case .conflict(let reason):
            switch reason {
            case .changedDocument: words.changedDocument
            case .unverifiedWrite: words.unverifiedWrite
            case .reviewLatest: words.reviewLatest
            case .paragraphUnavailable: words.paragraphUnavailable
            }
        case .unavailable(let reason):
            switch reason {
            case .notLoaded: words.notLoaded
            case .sessionInvalidated: words.sessionInvalidated
            case .unsupportedDocument: words.unsupportedDocument
            case .incompleteDocument: words.incompleteDocument
            case .invalidIdentity: words.invalidIdentity
            case .temporarilyUnavailable: words.temporarilyUnavailable
            }
        }
    }
}

private struct ManagedNotebookIdentityLabel: View {
    let controller: ManagedNotebookDocumentController
    let snapshot: ManagedNotebookDocumentClient.Snapshot
    let unavailable: String
    @State private var value: String?

    var body: some View {
        Group {
            if let value { Text(verbatim: value).textSelection(.enabled) }
            else { ProgressView() }
        }
        .task(id: snapshot.scope.generation) {
            do { value = try await controller.logicalID(for: snapshot).uuidString.lowercased() }
            catch { if !Task.isCancelled { value = unavailable } }
        }
    }
}

/// Locale follows the host's system-language choice. Layout uses semantic
/// leading alignment; mixed Hebrew/English paragraph text is never reordered.
private struct ManagedNotebookEditorWords {
    let hebrew: Bool
    private func text(_ english: String, _ hebrewText: String) -> String {
        hebrew ? hebrewText : english
    }
    var title: String { text("Managed document", "מסמך מנוהל") }
    var untitled: String { text("Untitled document", "מסמך ללא כותרת") }
    var readDocument: String { text("Read the document", "קריאת המסמך") }
    var documentID: String { text("Shared document ID", "מזהה המסמך המשותף") }
    var identityUnavailable: String { text("Document ID unavailable", "מזהה המסמך אינו זמין") }
    var previewFormat: String { text("Preview format", "פורמט התצוגה המקדימה") }
    var readSource: String { text("Read Markdown source", "קריאת מקור Markdown") }
    var localDraft: String { text("Local draft", "טיוטה מקומית") }
    var paragraphText: String { text("Block text", "טקסט הבלוק") }
    var latestParagraph: String { text("Latest block text", "טקסט הבלוק העדכני") }
    var useDraft: String { text("Use my draft after reviewing", "המשך עם הטיוטה שלי לאחר בדיקה") }
    var save: String { text("Save text", "שמירת הטקסט") }
    var discard: String { text("Discard draft", "מחיקת הטיוטה") }
    var chooseParagraph: String { text("Choose text to edit", "בחירת טקסט לעריכה") }
    var noEditableParagraph: String { text("This document has no supported text blocks to edit.", "אין במסמך בלוקי טקסט שניתן לערוך כאן.") }
    var emptyParagraph: String { text("Empty text", "טקסט ריק") }
    func block(_ kind: ManagedNotebookDocumentClient.TextBlockKind?, position: Int) -> String {
        let name: String
        switch kind {
        case .paragraph: name = text("Paragraph", "פסקה")
        case .heading: name = text("Heading", "כותרת משנה")
        case .quote: name = text("Quote", "ציטוט")
        case .code: name = text("Code", "קוד")
        case .listItem: name = text("List item", "פריט ברשימה")
        case .checklistItem: name = text("Checklist item", "פריט ברשימת משימות")
        case .table: name = text("Table", "טבלה")
        case nil: name = text("Text", "טקסט")
        }
        return "\(name) \(position)"
    }
    var reload: String { text("Read latest content", "טעינת התוכן העדכני") }
    var cancel: String { text("Cancel", "ביטול") }
    var paragraphOnly: String { text("Edit text in existing paragraphs, headings, lists, quotes, code and tables. Structure and other fields stay unchanged. Files and links are not opened in this preview.", "אפשר לערוך טקסט בפסקאות, בכותרות, ברשימות, בציטוטים, בקוד ובטבלאות קיימים. המבנה ושאר השדות אינם משתנים. התצוגה אינה פותחת קבצים או קישורים.") }
    var limitExceeded: String { text("This text exceeds the 64 KiB limit. Your draft is kept; shorten it before saving.", "הטקסט חורג ממגבלת 64 KiB. הטיוטה נשמרת כאן; יש לקצר אותה לפני שמירה.") }
    var reloadQuestion: String { text("What should happen to your draft?", "מה לעשות בטיוטה שלך?") }
    var reloadKeepingDraft: String { text("Read latest and keep my draft", "טעינת התוכן העדכני ושמירת הטיוטה") }
    var reloadDiscardingDraft: String { text("Discard draft and read latest", "מחיקת הטיוטה וטעינת התוכן העדכני") }
    var reloadExplanation: String { text("Reading does not retry a write. A retained draft must be reviewed against the latest content before you can save again.", "טעינה אינה מנסה לבצע כתיבה מחדש. לפני שמירה נוספת יש להשוות את הטיוטה לתוכן העדכני.") }
    var discardQuestion: String { text("Discard this local draft?", "למחוק את הטיוטה המקומית?") }
    var discardExplanation: String { text("This removes only the local draft. It does not undo a write that may already have reached the document.", "פעולה זו מוחקת רק את הטיוטה המקומית. היא אינה מבטלת כתיבה שאולי כבר הגיעה למסמך.") }
    var loading: String { text("Reading the document…", "טוען את המסמך…") }
    var ready: String { text("Document loaded.", "המסמך נטען.") }
    var editing: String { text("Your changes are a local draft until saved.", "השינויים שלך הם טיוטה מקומית עד לשמירה.") }
    var saving: String { text("Saving and verifying the text…", "שומר ומאמת את הטקסט…") }
    var changedDocument: String { text("The document changed. Your draft is kept. Read the latest content before choosing what to save.", "המסמך השתנה. הטיוטה שלך נשמרת כאן. יש לטעון את התוכן העדכני לפני בחירה מה לשמור.") }
    var unverifiedWrite: String { text("The write could not be verified and may already have succeeded. Your draft is kept. Read the latest content; the write will not be retried automatically.", "לא ניתן לאמת את הכתיבה, וייתכן שהיא כבר הצליחה. הטיוטה נשמרת כאן. יש לטעון את התוכן העדכני; לא יבוצע ניסיון כתיבה חוזר אוטומטי.") }
    var reviewLatest: String { text("Latest content loaded. Compare it with your retained draft before continuing.", "התוכן העדכני נטען. יש להשוות אותו לטיוטה שנשמרה לפני שממשיכים.") }
    var paragraphUnavailable: String { text("The selected block is no longer available for text editing. Your draft is kept for review.", "הבלוק שנבחר אינו זמין עוד לעריכת טקסט. הטיוטה נשמרת כאן לבדיקה.") }
    var notLoaded: String { text("The document has not been loaded.", "המסמך עדיין לא נטען.") }
    var sessionInvalidated: String { text("This document session has ended. Editing is disabled; your local draft has been retained.", "החיבור למסמך הסתיים. העריכה מושבתת; הטיוטה המקומית נשמרה כאן.") }
    var unsupportedDocument: String { text("This document is not available for managed editing.", "המסמך אינו זמין לעריכה מנוהלת.") }
    var incompleteDocument: String { text("The complete document could not be verified. Editing is disabled.", "לא ניתן לאמת את המסמך המלא. העריכה מושבתת.") }
    var invalidIdentity: String { text("The document could not be matched to this session.", "לא ניתן לשייך את המסמך לחיבור הנוכחי.") }
    var temporarilyUnavailable: String { text("The document could not be read. Your draft is kept; you can choose to read it again.", "לא ניתן לקרוא את המסמך. הטיוטה נשמרת כאן; אפשר לבחור לטעון שוב.") }
}
#endif
