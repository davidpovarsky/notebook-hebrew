import XCTest

/// The conflict question on a real iPad screen: another process changes the note while you type.
final class ConflictScreenTests: XCTestCase {
    private var app: XCUIApplication!
    private var library: URL!
    private var note: URL { library.appendingPathComponent("Test.md") }
    private let base = "First line of the note\n\nLast line\n"

    /// The blinking caret keeps XCTest waiting a minute before every step, so the change from outside would never meet the typing.
    private static let dontWaitForIdle: Void = {
        guard let process: AnyClass = NSClassFromString("XCUIApplicationProcess") else { return print("SCREEN no process class") }
        var count: UInt32 = 0
        let methods = class_copyMethodList(process, &count)
        defer { free(methods) }
        for index in 0..<Int(count) {
            guard let method = methods?[index] else { continue }
            let name = NSStringFromSelector(method_getName(method))
            guard name.hasPrefix("waitForQuiescenceIncludingAnimationsIdle:") else { continue }
            let nothing: @convention(block) (AnyObject, Bool, Bool) -> Void = { _, _, _ in }
            method_setImplementation(method, imp_implementationWithBlock(nothing))
            print("SCREEN no wait in \(name)")
        }
    }()

    override func setUpWithError() throws {
        continueAfterFailure = false
        Self.dontWaitForIdle
        XCUIDevice.shared.orientation = .landscapeLeft
        library = FileManager.default.temporaryDirectory.appendingPathComponent("ConflictScreen-\(UUID().uuidString)", isDirectory: true)
        try FileManager.default.createDirectory(at: library, withIntermediateDirectories: true)
        try Data(base.utf8).write(to: note)
    }

    override func tearDown() {
        app?.terminate()
        try? FileManager.default.setAttributes([.posixPermissions: 0o644], ofItemAtPath: note.path)
        try? FileManager.default.removeItem(at: library)
        super.tearDown()
    }

    /// The file changes again while the question is up; then it is answered.
    func testChangedAgainWhileTheQuestionIsUp() throws {
        launch()
        typeWhileTheFileChanges(to: "SECOND VERSION from outside\n\nLast line\n")
        XCTAssertTrue(question.waitForExistence(timeout: 15), app.debugDescription)
        shot("1 question")
        write("THIRD VERSION from outside\n\nLast line\n")
        pause(4)
        shot("2 changed again under the question")
        XCTAssertTrue(question.exists, "no question after the second change")
        question.buttons["Keep Both"].tap()
        pause(2)
        shot("3 after the first Keep Both")
        print("SCREEN after first answer: question on screen \(question.exists)")
        answerWhateverIsLeft()
        finish(expecting: ["SECOND VERSION from outside", "THIRD VERSION from outside", "TYPED"])
    }

    /// The file changes right as the question is answered, three times over: a new question has to come up each time.
    func testChangedAsKeepBothIsPressed() throws { try changedAsAnswered("Keep Both") }
    func testChangedAsKeepThisIsPressed() throws { try changedAsAnswered("Keep This Version") }
    func testChangedAsUseOtherIsPressed() throws { try changedAsAnswered("Use the Other Version") }

    private func changedAsAnswered(_ answer: String) throws {
        launch()
        typeWhileTheFileChanges(to: "SECOND VERSION from outside\n\nLast line\n")
        XCTAssertTrue(question.waitForExistence(timeout: 15), app.debugDescription)
        shot("1 question")
        var words = ["TYPED", "SECOND VERSION from outside"]
        var number = 2, asked = 0
        // The app can notice the change before the tap: then the answer was about the newest version already, nothing is
        // left to ask, and the round doesn't count.
        while asked < 3, number < 9 {
            number += 1
            // Not announced to the app, so that only the check inside the answer's own write can see it.
            try Data("VERSION \(number) from outside\n\nLast line\n".utf8).write(to: note)
            words.append("VERSION \(number) from outside")
            question.buttons[answer].tap()
            // The answered version is in a copy: what is up after that is the next question, however fast it came.
            let answered = words[words.count - 2]
            let deadline = Date(timeIntervalSinceNow: 20)
            while !isInACopy(answered), Date() < deadline { pause(0.2) }
            XCTAssertTrue(isInACopy(answered), "\(answered) is in no copy")
            pause(2)
            let came = question.waitForExistence(timeout: 15)
            shot("\(number) after the answer")
            print("SCREEN \(answer): question \(number) came \(came)")
            if came { asked += 1; continue }
            let shown = app.textViews["Note"].firstMatch.value as? String ?? "", file = try String(contentsOf: note, encoding: .utf8)
            print("SCREEN no question \(number): on screen \(shown.prefix(60)), in the file \(file.prefix(60))")
            listFiles()
            XCTAssertEqual(shown.trimmingCharacters(in: .newlines), file.trimmingCharacters(in: .newlines), "version \(number) didn't ask")
            // On to the next round with a question like the first one.
            let next = "BETWEEN \(number) from outside"
            typeWhileTheFileChanges(to: next + "\n\nLast line\n")
            words.append(next)
            XCTAssertTrue(question.exists, "no question to go on with")
        }
        XCTAssertEqual(asked, 3, "the change was noticed before the tap too often")
        question.buttons[answer].tap()
        pause(6)
        XCTAssertFalse(question.exists, "asked once more than needed")
        // Given up on purpose: the note's history has it, not a file of its own.
        if answer == "Keep This Version" { words.removeLast() }
        finish(expecting: words)
    }

    /// Trial only: how often no question comes, over many rounds.
    func testStress() throws { try stress(coordinated: false) }
    func testStressCoordinated() throws { try stress(coordinated: true) }

    /// The runner starts coordination on the accepted button receipt, even if tap() hasn't returned.
    func testStressAnswered() throws {
        continueAfterFailure = true
        let choices = [("Keep Both", "keepBoth"), ("Keep This Version", "keepThis"), ("Use the Other Version", "takeOther")]
        var callbacks = [0, 0, 0], came = 0, absent = 0, pending = 0, unknown = 0
        defer {
            for i in choices.indices {
                print("SCREEN ANSWERED \(choices[i].0) callbacks \(callbacks[i])")
                XCTAssertGreaterThanOrEqual(callbacks[i], 20, choices[i].0)
            }
            print("SCREEN ANSWERED came \(came) no conflict pending \(absent) pending, no alert \(pending) unknown \(unknown)")
            XCTAssertEqual(callbacks.reduce(0, +), 100)
            XCTAssertEqual(came, 100)
        }
        launch(answered: true)
        let folder = library.lastPathComponent
        print("SCREEN answered run \(folder)")
        typeWhileTheFileChanges(to: "SECOND VERSION from outside\n\nLast line\n")
        guard question.waitForExistence(timeout: 15) else { return XCTFail("No initial question") }
        let trace = try FileHandle(forReadingFrom: URL(fileURLWithPath: "/tmp/stage5-question-trace.txt"))
        defer { try? trace.close() }
        for number in 3..<103 {
            let index = number % choices.count
            let (title, answer) = choices[index]
            let version = "VERSION \(number) from outside\n\nLast line\n"
            let offset = try trace.seekToEnd()
            let handled = " handled \(folder) \(answer) rev="
            // Arm the file event before tapping. Read only this attempt, including any callback during tap().
            let ready = DispatchSemaphore(value: 0), written = DispatchSemaphore(value: 0)
            let source = DispatchSource.makeFileSystemObjectSource(fileDescriptor: trace.fileDescriptor, eventMask: .write,
                                                                   queue: DispatchQueue(label: "ConflictScreenTests.answer"))
            source.setRegistrationHandler { ready.signal() }
            source.setEventHandler { [self] in
                guard !source.isCancelled else { return }
                do {
                    try trace.seek(toOffset: offset)
                    let lines = String(decoding: try trace.readToEnd() ?? Data(), as: UTF8.self)
                    guard lines.contains(handled) else { return }
                    source.cancel()
                    let start = Date().timeIntervalSince1970
                    let times = try coordinatedWrite(version)
                    print("SCREEN answered VERSION \(number) \(answer) start=\(start) writeStart=\(times.0) written=\(times.1)")
                } catch {
                    source.cancel()
                    XCTFail("Answer writer failed \(error)")
                }
                written.signal()
            }
            source.activate()
            guard ready.wait(timeout: .now() + 5) == .success else {
                source.cancel()
                return XCTFail("Could not arm the answer writer")
            }
            let tap = Date().timeIntervalSince1970
            // On a loaded Mac the simulator can lose a tap: the question stays up and the app hears of no button. Tap again
            // then, and say so. A press the app did hear of is never repeated.
            func heard() throws -> Bool {
                try trace.seek(toOffset: offset)
                return String(decoding: try trace.readToEnd() ?? Data(), as: UTF8.self).contains(" button \(answer) ")
            }
            var isWritten = false, taps = 0
            while !isWritten, taps < 4, taps == 0 || (try !heard() && question.exists) {
                if taps > 0 { print("SCREEN answered VERSION \(number) \(answer) TAP LOST \(taps)") }
                taps += 1
                question.buttons[title].tap()
                let end = Date(timeIntervalSinceNow: 6)
                while !isWritten, Date() < end { isWritten = written.wait(timeout: .now()) == .success; if !isWritten { pause(0.05) } }
            }
            print("SCREEN answered VERSION \(number) \(answer) tapStart=\(tap) tapReturned=\(Date().timeIntervalSince1970)")
            let end = Date(timeIntervalSinceNow: 20)
            while !isWritten, Date() < end { isWritten = written.wait(timeout: .now()) == .success; if !isWritten { pause(0.05) } }
            guard isWritten else {
                source.cancel()
                return XCTFail("No handled callback or write for \(title) at \(number)")
            }

            // A stale button can enter resolveConflict but fail its guard. Require the same document throughout.
            func segment() throws -> String {
                try trace.seek(toOffset: offset)
                return String(decoding: try trace.readToEnd() ?? Data(), as: UTF8.self)
            }
            let lines = try segment().split(separator: "\n")
            guard let receipt = lines.firstIndex(where: { $0.contains(handled) }),
                  let doc = lines[receipt].split(separator: " ").dropFirst(2).first,
                  let button = lines[..<receipt].firstIndex(where: { $0.contains("doc \(doc) button \(answer) ") && $0.contains("sameNote=true") }),
                  lines[button..<receipt].contains(where: { $0.contains("doc \(doc) resolve \(answer) ") }),
                  lines[receipt...].contains(where: { $0.contains("doc \(doc) accommodatePresentedItemDeletion") }),
                  !lines.contains(where: { $0.contains("answered gate timeout \(folder)") })
            else { return XCTFail("Missing button → resolve → handled → replacement for \(title) at \(number)") }
            callbacks[index] += 1
            // Only probe after a request for N. Its publication can precede dismissal of the old alert.
            let requested = "doc \(doc) request [\(version.utf8.count)B VERSION \(number) from outside]"
            let deadline = Date(timeIntervalSinceNow: 14)
            while try !segment().contains(requested), Date() < deadline { pause(0.05) }
            let visible = try segment().contains(requested) && question.waitForExistence(timeout: max(0, deadline.timeIntervalSinceNow))
            XCTAssertEqual(try String(contentsOf: note, encoding: .utf8), version)
            if visible { came += 1; continue }
            let sampled = Date().timeIntervalSince1970
            let state = pendingConflict(in: try segment(), at: sampled)
            switch state {
            case true?: pending += 1
            case false?: absent += 1
            case nil: unknown += 1
            }
            print("SCREEN answered MISSING \(number) \(title) sampled=\(sampled) pending=\(String(describing: state))")
            shot("answered missing \(number)")
            typeWhileTheFileChanges(to: "BETWEEN \(number) from outside\n\nLast line\n")
            guard question.exists else { return XCTFail("Could not resume after \(number)") }
        }
    }

    private func stress(coordinated: Bool) throws {
        continueAfterFailure = true
        launch()
        print("SCREEN run \(library.lastPathComponent) coordinated=\(coordinated)")
        typeWhileTheFileChanges(to: "SECOND VERSION from outside\n\nLast line\n")
        XCTAssertTrue(question.waitForExistence(timeout: 15))
        var came = 0, missing = 0, equal = 0, changedAgain = 0
        var absent = 0, pending = 0, unknown = 0, missingAbsent = 0, missingPending = 0
        for number in 3..<103 {
            let answer = ["Keep Both", "Keep This Version", "Use the Other Version"][number % 3]
            let version = "VERSION \(number) from outside\n\nLast line\n"
            let start = Date().timeIntervalSince1970
            let times: (Double, Double)
            if coordinated {
                times = try coordinatedWrite(version)
            } else {
                try Data(version.utf8).write(to: note)
                times = (start, Date().timeIntervalSince1970)
            }
            let tap = Date().timeIntervalSince1970
            question.buttons[answer].tap()
            print("SCREEN clock VERSION \(number) coordinated=\(coordinated) start=\(start) writeStart=\(times.0) written=\(times.1) tapStart=\(tap) tapReturned=\(Date().timeIntervalSince1970)")
            pause(1.5)
            if question.waitForExistence(timeout: 12) { came += 1; continue }
            let sampled = Date().timeIntervalSince1970
            let trace = (try? String(contentsOfFile: "/tmp/stage5-question-trace.txt", encoding: .utf8)) ?? ""
            let state = pendingConflict(in: trace, at: sampled)
            let shown = (app.textViews["Note"].firstMatch.value as? String ?? "").trimmingCharacters(in: .newlines)
            let raw = try String(contentsOf: note, encoding: .utf8)
            let file = raw.trimmingCharacters(in: .newlines)
            if raw != version { changedAgain += 1 }
            switch state {
            case true?:
                pending += 1
                if shown != file { missingPending += 1 }
            case false?:
                absent += 1
                if shown != file { missingAbsent += 1 }
            case nil: unknown += 1
            }
            if shown == file { equal += 1 } else { missing += 1; shot("missing \(number)") }
            print("SCREEN stress \(number) \(answer): no question, \(shown == file ? "equal" : "MISSING"), sampled=\(sampled) pending=\(String(describing: state)) fileStillN=\(raw == version) shown \(shown.prefix(30)), file \(file.prefix(30))")
            for line in trace.split(separator: "\n").suffix(14) { print("SCREEN trace \(line)") }
            typeWhileTheFileChanges(to: "BETWEEN \(number) from outside\n\nLast line\n")
            guard question.exists else { print("SCREEN stress stopped at \(number)"); break }
        }
        print("SCREEN STRESS coordinated=\(coordinated) came \(came) missing \(missing) equal \(equal) no conflict pending \(absent) pending, no alert \(pending) unknown \(unknown) file no longer N \(changedAgain)")
        print("SCREEN MISSING no conflict pending \(missingAbsent) pending, no alert \(missingPending) unknown \(missing - missingAbsent - missingPending)")
        XCTAssertEqual(came + equal + missing, 100)
        XCTAssertEqual(unknown, 0, "Document trace unavailable")
        XCTAssertEqual(missing, 0)
        XCTAssertEqual(pending, 0, "Conflict pending without an alert")
    }

    // Each launch has a unique library. Ignore other documents and later changes during the timeout inspection.
    private func pendingConflict(in trace: String, at time: Double) -> Bool? {
        let marker = " screen \(library.lastPathComponent) pending="
        for line in trace.split(separator: "\n").reversed() where line.contains(marker) {
            guard let stamp = Double(line.prefix { $0 != " " }), stamp <= time else { continue }
            if line.hasSuffix("pending=1") { return true }
            if line.hasSuffix("pending=0") { return false }
            return nil
        }
        return nil
    }

    /// Another note is opened while the next question is on its way: it isn't asked over that one.
    func testAnotherNoteIsOpenedBeforeTheNextQuestion() throws {
        try Data("Other note\n".utf8).write(to: library.appendingPathComponent("Other.md"))
        launch()
        typeWhileTheFileChanges(to: "SECOND VERSION from outside\n\nLast line\n")
        XCTAssertTrue(question.waitForExistence(timeout: 15), app.debugDescription)
        let other = app.descendants(matching: .any).matching(NSPredicate(format: "label == 'Other'")).firstMatch
        let place = other.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5))
        try Data("THIRD VERSION from outside\n\nLast line\n".utf8).write(to: note)
        question.buttons["Keep Both"].tap()
        place.tap()
        pause(1)
        shot("1 the other note")
        print("SCREEN other note: question \(question.exists), text \(app.textViews["Note"].firstMatch.value ?? "")")
        if question.exists {
            // The question was up before the tap: it is about the first note, and still has to end.
            answerWhateverIsLeft()
        } else {
            pause(5)
            XCTAssertFalse(question.exists, "asked over the other note")
        }
        finish(expecting: ["SECOND VERSION from outside", "THIRD VERSION from outside", "TYPED", "Other note"])
    }

    /// The note can't be written: the question must not come back on its own.
    func testReadOnlyNoteAsksOnce() throws {
        launch()
        typeWhileTheFileChanges(to: "SECOND VERSION from outside\n\nLast line\n")
        XCTAssertTrue(question.waitForExistence(timeout: 15), app.debugDescription)
        try FileManager.default.setAttributes([.posixPermissions: 0o444], ofItemAtPath: note.path)
        shot("1 question, the note is read-only")
        question.buttons["Keep Both"].tap()
        pause(8)
        shot("2 eight seconds after Keep Both")
        XCTAssertFalse(question.exists, "the question came back on its own")
        app.textViews["Note"].firstMatch.typeText(" MORE")
        pause(2)
        shot("3 typed on")
        XCTAssertEqual(try String(contentsOf: note, encoding: .utf8), "SECOND VERSION from outside\n\nLast line\n")
        try FileManager.default.setAttributes([.posixPermissions: 0o644], ofItemAtPath: note.path)
        app.textViews["Note"].firstMatch.typeText(" AGAIN")
        pause(6)
        shot("4 writable again")
        XCTAssertFalse(question.exists, "asked again")
        finish(expecting: ["SECOND VERSION from outside", "TYPED", "MORE", "AGAIN"])
    }

    // MARK: -

    private var question: XCUIElement {
        app.alerts.containing(NSPredicate(format: "label CONTAINS 'was changed somewhere else'")).firstMatch
    }

    private func launch(answered: Bool = false) {
        app = XCUIApplication()
        app.launchArguments = ["-NotebookLibrary", library.path, "-NotebookLibraryName", "Library", "-NotebookTips", "hide",
                               "-AppleLanguages", "(en)", "-AppleLocale", "en_US"]
        if answered { app.launchArguments.append("-NotebookStressAnswered") }
        app.launch()
        let row = app.descendants(matching: .any).matching(NSPredicate(format: "label == 'Test'")).firstMatch
        XCTAssertTrue(row.waitForExistence(timeout: 20), app.debugDescription)
        row.tap()
        let text = app.textViews["Note"].firstMatch
        XCTAssertTrue(text.waitForExistence(timeout: 15), app.debugDescription)
        for _ in 0..<4 {
            text.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).tap()
            pause(1.5)
            if focused { return }
        }
        shot("0 no caret")
        XCTFail("no caret in the note")
    }

    private var focused: Bool { app.textViews.matching(NSPredicate(format: "hasKeyboardFocus == 1")).firstMatch.exists }

    /// Every key puts off the save, so a change halfway through meets words that aren't in the file yet. How long the
    /// first key takes varies, so another moment is tried when the change came before or after the typing.
    private func typeWhileTheFileChanges(to text: String) {
        for (number, delay) in [3.0, 2.0, 4.0, 5.0, 1.5, 3.5].enumerated() {
            app.typeKey(.upArrow, modifierFlags: .command)
            DispatchQueue.global().asyncAfter(deadline: .now() + delay) { self.write(text) }
            app.textViews["Note"].firstMatch.typeText("TYPED " + String(repeating: "words here ", count: 40))
            if question.waitForExistence(timeout: 6) { return print("SCREEN question at attempt \(number + 1)") }
            shot("0 no question, attempt \(number + 1)")
            write(base)
            pause(4)
            if question.exists { return print("SCREEN question after putting the text back") }
        }
    }

    /// As another app does it: coordinated, so the note is told.
    private func write(_ text: String) {
        do { _ = try coordinatedWrite(text) }
        catch { XCTFail("SCREEN write failed \(error)") }
    }

    private func coordinatedWrite(_ text: String) throws -> (Double, Double) {
        var failure: NSError?
        var result: Result<(Double, Double), Error>?
        NSFileCoordinator(filePresenter: nil).coordinate(writingItemAt: note, options: .forReplacing, error: &failure) { url in
            result = Result {
                let start = Date().timeIntervalSince1970
                try Data(text.utf8).write(to: url, options: .atomic)
                return (start, Date().timeIntervalSince1970)
            }
        }
        if let failure { throw failure }
        return try XCTUnwrap(result).get()
    }

    private func answerWhateverIsLeft() {
        for number in 1...4 {
            guard question.waitForExistence(timeout: 4) else { return }
            shot("again \(number)")
            print("SCREEN answered again \(number)")
            question.buttons["Keep Both"].tap()
            pause(2)
        }
        XCTFail("the question never ends")
    }

    private func finish(expecting words: [String]) {
        pause(4)
        shot("end")
        let all = listFiles()
        for word in words { XCTAssertTrue(all.contains(word), "\(word) is in no file") }
    }

    @discardableResult private func listFiles() -> String {
        var all = ""
        for case let url as URL in FileManager.default.enumerator(at: library, includingPropertiesForKeys: nil)! where url.pathExtension == "md" {
            let text = (try? String(contentsOf: url, encoding: .utf8)) ?? "unreadable"
            print("SCREEN FILE \(url.lastPathComponent): \(text.replacingOccurrences(of: "\n", with: "⏎"))")
            all += text + "\u{0}"
        }
        return all
    }

    private func isInACopy(_ words: String) -> Bool {
        let files = (try? FileManager.default.contentsOfDirectory(at: library, includingPropertiesForKeys: nil)) ?? []
        return files.contains { $0.lastPathComponent != note.lastPathComponent && ((try? String(contentsOf: $0, encoding: .utf8)) ?? "").contains(words) }
    }

    private func pause(_ seconds: TimeInterval) { RunLoop.current.run(until: Date(timeIntervalSinceNow: seconds)) }

    private func shot(_ name: String) {
        let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        attachment.name = "\(self.name.components(separatedBy: " ").last?.dropLast() ?? "") - \(name)"
        attachment.lifetime = .keepAlways
        add(attachment)
    }
}
