/// Only the containing app installs a listener. No user content or identifier crosses this boundary.
@MainActor
public enum NotebookOperation {
    public enum Kind: Sendable { case load, save, capture, share, widget, appleImport, sync }
    public enum Result: Sendable { case success, failure, cancelled }
    public typealias Completion = @MainActor @Sendable (Result) -> Void
    public static var begin: (@MainActor (Kind) -> Completion?)?

    public static func measure<T: Sendable>(_ kind: Kind, action: @MainActor () async throws -> T) async rethrows -> T {
        let finish = begin?(kind)
        do {
            let value = try await action()
            finish?(.success)
            return value
        } catch {
            finish?(error is CancellationError || Task.isCancelled ? .cancelled : .failure)
            throw error
        }
    }
}
