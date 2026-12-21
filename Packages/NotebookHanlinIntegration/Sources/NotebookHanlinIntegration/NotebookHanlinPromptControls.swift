#if canImport(AI_Hanlin)
import AI_Hanlin
import Foundation
import NotebookKit
import SwiftUI
import TorahInspectorCore
import TorahInspectorUI

enum NotebookHanlinPromptAction: CaseIterable, Hashable {
    case ask, explain, summarize, translate

    var accessibilityComponent: String {
        switch self {
        case .ask: "ask"
        case .explain: "explain"
        case .summarize: "summarize"
        case .translate: "translate"
        }
    }

    var title: String {
        switch self {
        case .ask: String(localized: "Ask about text", bundle: .module)
        case .explain: String(localized: "Explain", bundle: .module)
        case .summarize: String(localized: "Summarize", bundle: .module)
        case .translate: String(localized: "Translate", bundle: .module)
        }
    }

    var instruction: String {
        switch self {
        case .ask: String(localized: "I would like to ask about this text:", bundle: .module)
        case .explain: String(localized: "Explain this text:", bundle: .module)
        case .summarize: String(localized: "Summarize this text:", bundle: .module)
        case .translate: String(localized: "Translate this text:", bundle: .module)
        }
    }
}

enum NotebookHanlinPromptSource {
    case noteSelection, passage

    var accessibilityComponent: String {
        switch self {
        case .noteSelection: "note-selection"
        case .passage: "passage"
        }
    }
}

/// Created only by an explicit menu action. An Inspector activation, focus
/// change, foreground event, or remount never creates or replays this intention.
struct NotebookHanlinPromptIntent {
    let id = UUID()
    let action: NotebookHanlinPromptAction
    let source: NotebookHanlinPromptSource

    @MainActor
    func prompt(for scope: NotebookHanlinSourceScope) async throws -> String {
        try Task.checkCancellation()
        try scope.validate()
        let text: String
        let label: String
        switch source {
        case .noteSelection:
            // This is the captured native selection, not the Inspector's verse.
            text = scope.binding.selection.selectedText
            label = String(localized: "Selected note text", bundle: .module)
        case .passage:
            let focus = scope.inspector.focus
            if let loadedText = focus.text {
                text = loadedText
            } else {
                // The original selection overload retains edition/generation
                // provenance and the repository's original network policy.
                let document = try await scope.inspector.repository.document(for: focus.selection)
                try Task.checkCancellation()
                try scope.validate()
                guard document.providerID == focus.selection.providerID else {
                    throw NotebookHanlinPromptFailure.unavailable
                }
                switch focus.selection.scope {
                case .section:
                    text = document.segments.map(\.text).joined(separator: "\n")
                case .segment:
                    let reference = focus.selection.preferredSegmentRef ?? focus.selection.canonicalRef
                    let matches = document.segments.filter { $0.canonicalRef == reference }
                    guard matches.count == 1, let segment = matches.first else {
                        throw NotebookHanlinPromptFailure.unavailable
                    }
                    text = segment.text
                }
            }
            let reference = Locale.current.language.languageCode?.identifier == "he"
                ? focus.hebrewDisplayRef ?? focus.displayRef : focus.displayRef
            label = String(localized: "Source", bundle: .module) + ": " + reference
        }
        try Task.checkCancellation()
        try scope.validate()
        guard !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            throw NotebookHanlinPromptFailure.emptyText
        }
        // Refuse an oversized selection rather than silently changing its text.
        guard text.utf8.count <= 32_768 else { throw NotebookHanlinPromptFailure.tooLong }
        return action.instruction + "\n\n" + label + "\n\n" + text
    }
}

enum NotebookHanlinPromptFailure: Error {
    case emptyText, tooLong, existingDraft, unavailable

    var message: String {
        switch self {
        case .emptyText:
            String(localized: "Select some text or open a passage first.", bundle: .module)
        case .tooLong:
            String(localized: "Choose a shorter selection or passage.", bundle: .module)
        case .existingDraft:
            String(localized: "Your message already contains text. Send or clear it before adding a selection.", bundle: .module)
        case .unavailable:
            String(localized: "The text could not be added. Check the conversation and source, then try again.", bundle: .module)
        }
    }
}

/// A compact native action menu beside the original full conversation. The
/// supplied callback fills its original empty Composer; it never sends a turn.
@MainActor
struct NotebookHanlinPromptControls: View {
    let hasNoteSelection: Bool
    let isPreparing: Bool
    let canUse: Bool
    let failure: NotebookHanlinPromptFailure?
    let use: (NotebookHanlinPromptIntent) -> Void
    let dismissFailure: () -> Void

    var body: some View {
        HStack {
            Menu {
                if hasNoteSelection {
                    Section(String(localized: "Selected note text", bundle: .module)) {
                        actions(for: .noteSelection)
                    }
                }
                Section(String(localized: "Passage", bundle: .module)) {
                    actions(for: .passage)
                }
            } label: {
                Label(String(localized: "Use text", bundle: .module), systemImage: "text.quote")
            }
            .buttonStyle(.borderless)
            .accessibilityIdentifier("notebook.hanlin.prompt.menu")
            .disabled(isPreparing || !canUse)
            if isPreparing { ProgressView().controlSize(.small) }
            Spacer(minLength: 0)
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 6)
        .alert(String(localized: "Couldn't add text", bundle: .module),
               isPresented: Binding(get: { failure != nil },
                                    set: { if !$0 { dismissFailure() } })) {
            Button(String(localized: "OK", bundle: .module), role: .cancel, action: dismissFailure)
        } message: {
            Text(failure?.message ?? "")
        }
    }

    @ViewBuilder
    private func actions(for source: NotebookHanlinPromptSource) -> some View {
        ForEach(NotebookHanlinPromptAction.allCases, id: \.self) { action in
            Button(action.title) { use(.init(action: action, source: source)) }
                .accessibilityIdentifier("notebook.hanlin.prompt." + source.accessibilityComponent
                    + "." + action.accessibilityComponent)
        }
    }
}
#endif
