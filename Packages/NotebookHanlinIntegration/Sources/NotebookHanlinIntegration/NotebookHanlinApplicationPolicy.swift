#if canImport(AI_Hanlin)
import AI_Hanlin
import Foundation

/// Production policy for this app's native, local note library. These names
/// identify the local SDK store; they do not authenticate a shared account or
/// grant Unified Documents, Bridge, CloudKit, or another app's Keychain access.
struct NotebookHanlinApplicationPolicy: Hashable, Sendable {
    let appIdentifier: String
    let accountIdentifier = "local-native-library"
    let workspaceIdentifier = "native-notebook"

    init(bundleIdentifier: String?) throws {
        guard let bundleIdentifier, !bundleIdentifier.isEmpty,
              bundleIdentifier.utf8.count <= 128,
              bundleIdentifier == bundleIdentifier.trimmingCharacters(in: .whitespacesAndNewlines)
        else { throw NotebookHanlinProductionError.missingApplicationIdentity }
        appIdentifier = bundleIdentifier
    }

    func validateCurrentHost(bundleIdentifier: String?) throws {
        guard let bundleIdentifier,
              appIdentifier.utf8.elementsEqual(bundleIdentifier.utf8)
        else { throw NotebookHanlinProductionError.applicationIdentityChanged }
    }

    @MainActor
    func configuration(
        hostServices: @escaping HanlinApplicationHostServicesFactory
    ) throws -> HanlinApplicationConfiguration {
        let preparation = try NotebookHanlinTorahContribution.applicationToolPreparation()
        return .init(appIdentifier: appIdentifier, accountIdentifier: accountIdentifier,
              workspaceIdentifier: workspaceIdentifier, storage: .applicationSupport,
              externalAIRole: .host,
              runtime: .applicationSupport(appIdentifier: appIdentifier),
              hostServices: hostServices, toolPreparation: preparation)
        // The ORIGINAL configuration chooses its app/account/workspace-scoped
        // credentials and one original SwiftData store. No Keychain group,
        // CloudKit container, shared-runtime owner, or second model container.
    }
}

enum NotebookHanlinProductionError: Error, Sendable {
    case missingApplicationIdentity
    case applicationIdentityChanged
    case unavailableSourceIdentity
    case invalidSourceAssociation
    case ambiguousSourceAssociation
    case retiredApplication
}
#endif
