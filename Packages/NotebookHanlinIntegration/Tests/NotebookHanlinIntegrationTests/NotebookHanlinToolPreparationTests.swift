#if os(iOS) && canImport(AI_Hanlin)
import Foundation
import HanlinPlatformContracts
import HanlinTorahTools
import XCTest
@testable import AI_Hanlin
@testable import NotebookHanlinIntegration

/// Uses the original Application configuration and canonical catalog builder.
/// It creates no context, model container, session, provider, or permission.
/// The full original AI_Hanlin testable target is required; a reduced SDK
/// package build cannot qualify this case.
@MainActor
final class NotebookHanlinToolPreparationTests: XCTestCase {
    func testProductionPolicySelectsOriginalTorahContributorBeforeCatalogFreeze() throws {
        let policy = try NotebookHanlinApplicationPolicy(
            bundleIdentifier: Bundle.main.bundleIdentifier)
        let configuration = try policy.configuration { _, original in
            XCTFail("Preparing catalog metadata must not invoke the host-services factory")
            return original
        }
        XCTAssertEqual(configuration.appIdentifier, policy.appIdentifier)
        XCTAssertEqual(configuration.accountIdentifier, policy.accountIdentifier)
        XCTAssertEqual(configuration.workspaceIdentifier, policy.workspaceIdentifier)
        XCTAssertNotNil(configuration.hostServices)
        let preparation = try XCTUnwrap(configuration.toolPreparation)

        // These are the genuine original native tools, including an unrelated
        // Torah route which this app must not remove or retarget.
        let read = TorahGetSectionTool()
        let search = TorahSearchTextTool()
        let links = TorahGetLinksTool()
        let nativeSources = [source(read), source(search), source(links)]
        let original = try HanlinCanonicalToolAuthority.build(
            nativeSources: nativeSources, mcpTools: [])
        let originalRead = try XCTUnwrap(original.resolution(alias: read.name))
        let originalSearch = try XCTUnwrap(original.resolution(alias: search.name))
        let originalLinks = try XCTUnwrap(original.resolution(alias: links.name))
        let replaced = Set([originalRead.route.logicalToolID, originalSearch.route.logicalToolID])
        XCTAssertEqual(preparation.replacingNativeToolIDs, replaced)

        let declarations = try [HanlinTorahOperation.read, .search, .cite].map {
            try HanlinTorahToolSchema.declaration(for: $0)
        }
        let notes = try NotebookAction.declarations()
        XCTAssertEqual(preparation, try HanlinApplicationToolPreparation(
            declarations: declarations + notes, replacingNativeToolIDs: replaced))
        let selected = try HanlinCanonicalToolAuthority.build(
            nativeSources: nativeSources, mcpTools: [], toolPreparation: preparation)
        for declaration in declarations {
            let route = try XCTUnwrap(selected.resolution(alias: declaration.route.alias))
            XCTAssertEqual(route.route, declaration.route)
            guard case let .declaredContribution(provider, _) = route.backend else {
                XCTFail("Configured Torah tools must retain the original contribution backend")
                return
            }
            XCTAssertEqual(provider, declaration.route.logicalToolID.providerInstanceID)
            XCTAssertEqual(selected.originalInputSchemasByAlias[declaration.route.alias],
                           declaration.originalInputSchemaJSON)
            XCTAssertEqual(declaration.writeGuarantee, .readOnly)
        }
        for note in notes {
            let resolved = try XCTUnwrap(selected.resolution(alias: note.route.alias))
            XCTAssertEqual(resolved.route, note.route)
            XCTAssertEqual(selected.originalInputSchemasByAlias[note.route.alias], note.originalInputSchemaJSON)
        }
        XCTAssertEqual(selected.resolution(alias: links.name)?.route, originalLinks.route)
        XCTAssertEqual(selected.resolution(alias: links.name)?.backend, originalLinks.backend)
        XCTAssertEqual(selected.routingTable.routes.count, original.routingTable.routes.count + 3)
        XCTAssertFalse(selected.routingTable.routes.contains {
            replaced.contains($0.logicalToolID)
        })
        let quote = try HanlinTorahToolSchema.declaration(for: .insertQuote)
        XCTAssertNil(selected.resolution(alias: quote.route.alias),
                     "Metadata wiring cannot supply a native quote writer")

        // Omitting the exact native replacement remains the original collision,
        // not an alias rename or a consumer-side runtime filter.
        let missingReplacement = try HanlinApplicationToolPreparation(declarations: declarations)
        XCTAssertThrowsError(try HanlinCanonicalToolAuthority.build(
            nativeSources: nativeSources, mcpTools: [], toolPreparation: missingReplacement)) { error in
            guard case HanlinCanonicalToolAuthorityError.routeInvariant(_) = error else {
                XCTFail("Expected the original alias collision, received \(error)")
                return
            }
        }
    }

    private func source(_ tool: any NativeTool) -> HanlinCanonicalToolAuthority.NativeSource {
        let schema = tool.openAIToolSchema()
        return .init(entry: tool.catalogEntry, canonicalSchema: schema, modelSchema: schema)
    }
}
#endif
