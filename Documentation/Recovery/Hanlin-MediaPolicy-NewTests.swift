    // Original live media-boundary regression cases. The renderer, interpreter,
    // controller, input ACK and network acquisition paths are the shipping ones.
    @Test(arguments: ["Image", "ImageBlock", "ImageGallery", "ListBlock"])
    func bundledLiveNativeImagesDoNotAcquireUnlistedURLs(_ type: String) async throws {
        let images = try OpenUIPreviewImageServer()
        defer {
            #expect(images.stop())
            #expect(images.failures.isEmpty)
        }
        let liveURL = try images.observe("positive.png"), deniedURL = try images.observe("denied.png")
        try await withHost(NativeOpenUINode(value: imageTree(type, url: liveURL),
            runtime: OpenUIBridgeModel(), configuration: .bundled)) { _ in
            try await eventually { images.count(liveURL) > 0 }
        }
        let baseline = images.connections, recorder = Recorder()
        let configuration = OpenUIRendererConfiguration(bundledPreviewImage: { _ in
            recorder.customMappings += 1
            return Image(systemName: "photo")
        }, mediaPolicy: .bundledOnly)
        #expect(configuration.policy == .live)
        try await withHost(NativeOpenUINode(value: imageTree(type, url: deniedURL),
            runtime: OpenUIBridgeModel(), configuration: configuration)
            .onAppear { recorder.appeared = true }) { _ in
            try await eventually { recorder.appeared }
            try await Task.sleep(for: .milliseconds(300))
            #expect(images.count(deniedURL) == 0 && images.connections == baseline)
            #expect(recorder.customMappings == 0, "A legacy resolver must not gain acquisition authority")
        }
    }

    @MainActor private final class MediaDocumentOutput {
        var document: HanlinRichDocument
        var changes = 0
        var actions = 0
        init(_ document: HanlinRichDocument) { self.document = document }
    }

    @Test(arguments: [false, true])
    func bundledOriginalDocumentAndEditorKeepNativeInputACK(_ useEditor: Bool) async throws {
        let images = try OpenUIPreviewImageServer()
        defer { #expect(images.stop()); #expect(images.failures.isEmpty) }
        let deniedURL = try images.observe("document.png")
        let fence = String(repeating: "\u{60}", count: 3)
        let input = """
        $draft = "Initial"
        root = Input("documentDraft", "Draft", "text", null, $draft)
        """
        let source = fence + "openui-lang renderTarget=swiftui\n" + input + "\n" + fence + "\n\n" +
            fence + "openui-lang renderTarget=swiftui\n" +
            (try galleryProgram([(deniedURL, "Denied automatic media")])) + "\n" + fence
        let document = try OpenUICatalogs.richDocument(appID: "original-media-policy-tests",
            containerID: UUID(), documentID: UUID(), source: source, plainText: "Original input and media")
        let controller = HanlinRichDocumentController(), output = MediaDocumentOutput(document)
        let configuration = OpenUIRendererConfiguration(mediaPolicy: .bundledOnly)
        let perform: @MainActor (PresentationAction) async throws -> PresentationValue = { _ in
            output.actions += 1
            Issue.record("Input commit must not perform a host action")
            return .null
        }
        let content: AnyView
        if useEditor {
            content = AnyView(HanlinRichDocumentEditor(
                document: Binding(get: { output.document }, set: { output.document = $0; output.changes += 1 }),
                controller: controller, configuration: configuration, perform: perform))
        } else {
            content = AnyView(HanlinRichDocumentView(document: document, controller: controller,
                configuration: configuration, onChange: { output.document = $0; output.changes += 1 },
                perform: perform))
        }
        try await withHost(content) { host in
            try await eventually { mediaWebViews(in: host.view).count == 2 && mediaTextField(in: host.view) != nil }
            for web in mediaWebViews(in: host.view) {
                try await waitForGeneration(1, in: web)
                #expect(web.url?.lastPathComponent == "index-bundled-media.html")
            }
            let field = try #require(mediaTextField(in: host.view))
            try #require(field.becomeFirstResponder())
            field.selectAll(nil)
            let text = "Original live input שלום"
            field.setMarkedText(text, selectedRange: NSRange(location: (text as NSString).length, length: 0))
            try #require(field.isFirstResponder && field.markedTextRange != nil && field.text == text)
            try await controller.commitPendingChanges()
            #expect(output.document.snapshot.values["$draft"] == .string(text))
            #expect(!field.isFirstResponder && field.markedTextRange == nil)
            #expect(output.changes > 0 && output.actions == 0 && !controller.hasPendingChanges)
            try await Task.sleep(for: .milliseconds(300))
            #expect(images.count(deniedURL) == 0 && images.connections == 0)
        }
    }

    @Test func bundledReactPageLoadsRealBundledMediaAndRejectsRemoteAndForeignFilesAcrossRefresh() async throws {
        let images = try OpenUIPreviewImageServer()
        defer { #expect(images.stop()); #expect(images.failures.isEmpty) }
        let positiveURL = try images.observe("positive.png")
        try await withHost(NativeOpenUINode(value: imageTree("Image", url: positiveURL),
            runtime: OpenUIBridgeModel(), configuration: .bundled)) { _ in
            try await eventually { images.count(positiveURL) > 0 }
        }
        let baseline = images.connections
        let httpProbe = try images.observe("denied-tls.png")
        var remote = try #require(URLComponents(url: httpProbe, resolvingAgainstBaseURL: false))
        remote.scheme = "https"
        let deniedURL = try #require(remote.url)
        let directory = try #require(OpenUICatalogs.resourceDirectory)
        let bundled = directory.appending(path: "image-placeholder.svg")
        try #require(try Data(contentsOf: bundled).count > 0, "The positive asset must exist in the original shipped bundle")
        let temporary = FileManager.default.temporaryDirectory.appending(path: UUID().uuidString, directoryHint: .isDirectory)
        try FileManager.default.createDirectory(at: temporary, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: temporary) }
        let foreignFile = temporary.appending(path: "foreign.svg")
        try Data("<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"72\" height=\"72\"><rect width=\"72\" height=\"72\" fill=\"red\"/></svg>".utf8).write(to: foreignFile)
        let fixture = try fixture("""
        $photo = "image-placeholder.svg"
        root = ImageGallery([{src: $photo, alt: "Original bundled image"}])
        """, target: .react)
        let recorder = Recorder()
        try await withHost(block(fixture, configuration: .init(mediaPolicy: .bundledOnly), recorder: recorder)) { host in
            let web = try await readyWebView(in: host.view)
            #expect(web.url?.lastPathComponent == "index-bundled-media.html")
            try await eventuallyJavaScript(in: web, """
                const image = document.querySelector('img[src="image-placeholder.svg"]');
                return image && image.complete && image.naturalWidth === 32;
                """)
            _ = try await web.callAsyncJavaScript("""
                window.__mediaViolations = [];
                document.addEventListener('securitypolicyviolation', e => {
                    window.__mediaViolations.push({directive:e.effectiveDirective, uri:e.blockedURI});
                });
                """, arguments: [:], in: nil, contentWorld: .page)
            fixture.state.set(.string(deniedURL.absoluteString), for: "$photo")
            try await eventuallyJavaScript(in: web, """
                return window.__mediaViolations.some(v =>
                    v.directive === 'img-src' && v.uri.startsWith('https://localhost:'));
                """)
            #expect(images.connections == baseline,
                "Even a failed TLS acquisition is forbidden; count actual accepted sockets, not only valid HTTP requests")
            fixture.state.set(.string(foreignFile.absoluteString), for: "$photo")
            try await eventuallyJavaScript(in: web, """
                const image = Array.from(document.images).find(i => i.getAttribute('src') === \(String(reflecting: foreignFile.absoluteString)));
                return image && image.complete && image.naturalWidth === 0;
                """)
            fixture.state.set(.string("image-placeholder.svg"), for: "$photo")
            try await eventuallyJavaScript(in: web, """
                const image = document.querySelector('img[src="image-placeholder.svg"]');
                return image && image.complete && image.naturalWidth === 32;
                """)
            // The original Refresh button must retain the restricted entry point.
            let delegate = try #require(web.navigationDelegate)
            delegate.webViewWebContentProcessDidTerminate?(web)
            try await eventually {
                findGalleryElement(identifier: "hanlin-openui-document-refresh", button: true, in: host.view) != nil
            }
            let refresh = try #require(findGalleryElement(identifier: "hanlin-openui-document-refresh", button: true, in: host.view))
            try #require(refresh.accessibilityActivate())
            try await eventuallyJavaScript(in: web, """
                const image = document.querySelector('img[src="image-placeholder.svg"]');
                return location.pathname.endsWith('/index-bundled-media.html') &&
                    image && image.complete && image.naturalWidth === 32;
                """)
            _ = web.loadFileURL(directory.appending(path: "index.html"), allowingReadAccessTo: directory)
            try await Task.sleep(for: .milliseconds(300))
            #expect(web.url?.lastPathComponent == "index-bundled-media.html",
                "A file navigation may not downgrade the original media policy")
            #expect(images.connections == baseline && recorder.production.isEmpty)
        }
    }

    @Test func bundledNativeImageUsesOnlyExplicitTrustedValue() async throws {
        let trusted = try #require(UIImage(data: galleryPNG(.blue)))
        let key = try #require(URL(string: "asset://trusted"))
        let recorder = Recorder()
        let configuration = OpenUIRendererConfiguration(mediaPolicy: .bundledOnly,
            bundledImages: [key.absoluteString: Image(uiImage: trusted)])
        try await withHost(NativeOpenUINode(value: imageTree("Image", url: key),
            runtime: OpenUIBridgeModel(), configuration: configuration)
            .onAppear { recorder.appeared = true }) { host in
            try await eventually { recorder.appeared }
            let rendered = try #require(findGalleryElement(identifier: "hanlin-editorial-photo", in: host.view))
            #expect(rendered.accessibilityTraits.contains(.image))
        }
        // A URL-shaped key confers no file permission when absent from the exact map.
        let denied = URL(fileURLWithPath: "/private/unlisted-native-image.png")
        try await withHost(NativeOpenUINode(value: imageTree("Image", url: denied),
            runtime: OpenUIBridgeModel(), configuration: configuration)) { host in
            try await Task.sleep(for: .milliseconds(150))
            #expect(findGalleryElement(identifier: "hanlin-editorial-photo", in: host.view) == nil)
        }
    }

    @Test func bundledMediaCannotUseCustomRuntimeAssetsOrNativeMappings() {
        let foreign = OpenUIRendererConfiguration(resourceDirectory: URL(fileURLWithPath: "/tmp/unapproved-openui"),
            mediaPolicy: .bundledOnly)
        #expect(!foreign.supports(.swiftui) && !foreign.supports(.react))
        let custom = OpenUIRendererConfiguration(nativeComponent: { _, _ in AnyView(Text("Unapproved mapping")) },
            mediaPolicy: .bundledOnly)
        #expect(!custom.supports(.swiftui) && !custom.supports(.react))
        let original = OpenUIRendererConfiguration(mediaPolicy: .bundledOnly)
        #expect(original.supports(.swiftui) && original.supports(.react) && original.policy == .live)
    }

    @Test func restrictedMarkdownRetainsOriginalBundledResolversButRemovesRemoteGrants() {
        let requested = ImageConfig(enabled: true,
            allowedImageTypes: [.remote(allowedDomains: []), .assetCatalog, .bundledResource],
            fullscreenViewerEnabled: false)
        #expect(HanlinMarkdownView.permittedImageConfiguration(requested, policy: .inherited) == requested)
        let bounded = HanlinMarkdownView.permittedImageConfiguration(requested, policy: .bundledOnly)
        #expect(bounded.enabled && !bounded.fullscreenViewerEnabled)
        #expect(bounded.allowedImageTypes == [.assetCatalog, .bundledResource])
        #expect(HanlinMarkdownView.permittedImageConfiguration(.disabled, policy: .bundledOnly) == .disabled)
    }

    private func mediaWebViews(in view: UIView) -> [WKWebView] {
        if let web = view as? WKWebView { return [web] }
        return view.subviews.flatMap { mediaWebViews(in: $0) }
    }

    private func mediaTextField(in view: UIView) -> UITextField? {
        if let field = view as? UITextField { return field }
        for child in view.subviews { if let field = mediaTextField(in: child) { return field } }
        return nil
    }
