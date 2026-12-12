import Foundation
import HanlinPresentationKit
import NotebookInlineMiniApps
import NotebookKit

extension NotebookMiniAppsHost {
    /// Grants web-link dispatch through this app's existing native Workspace.
    /// The original action route still owns the live note/window validator.
    /// A returned null acknowledges dispatch, not browser acceptance or loading.
    public static func webLinkActions(in workspace: Workspace) -> ActionHandlerFactory {
        webLinkActions(dispatch: { [weak workspace] url in
            guard let workspace else { throw NotebookInlineMiniAppError.revoked }
            workspace.editor(workspace.editor, open: .url(url.absoluteString))
        })
    }

    /// The synchronous dispatch port keeps validation next to the original
    /// effect. Tests can observe this boundary without opening another app.
    static func webLinkActions(
        dispatch: @escaping @MainActor (URL) throws -> Void
    ) -> ActionHandlerFactory {
        { validateNative in
            { _, action in
                guard let url = action.richDocumentURL, url.baseURL == nil,
                      let scheme = url.scheme?.lowercased(),
                      scheme == "http" || scheme == "https",
                      let host = url.host, !host.isEmpty else {
                    throw NotebookInlineMiniAppError.actionNotAuthorized
                }
                // Do not await the renderer's pending-input barrier from its
                // own action callback. Its original route handles that frontier.
                try validateNative()
                try dispatch(url)
                return .null
            }
        }
    }
}
