#if os(iOS) && NOTEBOOK_MANAGED_EXPERIMENT
import Foundation
import NotebookKit
import PinkhaEngineHost
import SwiftUI

@MainActor
struct NotebookManagedAssetSurface: View {
    let owner: PinkhaEmbeddedManagedWorkspace
    let snapshot: ManagedNotebookDocumentClient.Snapshot
    @State private var canAttach = false

    var body: some View {
        if owner.isCurrent, owner.scope.accountID == snapshot.scope.accountID,
           owner.scope.spaceID == snapshot.scope.spaceID, owner.scope.generation == snapshot.scope.generation,
           owner.scope.engineStartedAt == snapshot.scope.engineStartedAt {
            ManagedNotebookAssetPicker(objectID: snapshot.objectID, nativeVersion: snapshot.nativeVersion, canAttach: canAttach,
                list: { id, cursor in
                    let page = try await owner.listManagedAssets(objectID: id, after: cursor)
                    return .init(assets: page.assets.map(Self.reference), nextCursor: page.nextCursor)
                }, attach: { upload in
                    let asset = try await owner.attachManagedAsset(objectID: upload.objectID,
                        ifVersion: upload.ifVersion, mutationID: upload.mutationID, fileURL: upload.fileURL,
                        name: upload.name, mime: upload.mime, consent: upload.consent)
                    return Self.reference(asset)
                }, read: { reference in
                    let asset = try PinkhaEmbeddedManagedWorkspace.Asset(fileID: reference.fileID, objectID: reference.objectID,
                        name: reference.name, mime: reference.mime, size: reference.size, sha256: reference.sha256)
                    return try await owner.readManagedAsset(asset)
                })
                .task {
                    canAttach = (try? await owner.hasCurrentWriteAccess()) == true && owner.isCurrent && !Task.isCancelled
                }
        }
    }

    nonisolated static func reference(_ asset: PinkhaEmbeddedManagedWorkspace.Asset) -> ManagedNotebookAssetReference {
        .init(fileID: asset.fileID, objectID: asset.objectID, name: asset.name,
              mime: asset.mime, size: asset.size, sha256: asset.sha256)
    }
}
#endif
