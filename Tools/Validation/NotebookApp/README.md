# Original Notebook app build

This controller invokes the existing original SDK preparation and the original Notebook.xcodeproj / Notebook scheme. It builds Debug for the iOS Simulator using stable Xcode27 on the existing disposable runner route. It is separate from the signing and TestFlight workflow.

Before compilation, the original full20 SDK installer/check and original Unified Documents preparation must succeed. Explicit alternate dependency roots are refused in this whole-app lane. The original application20 lock is retained as the minimum exact revision set; any additional dependency pins produced by original resolution are recorded, and the complete resolved set is fixed for the build.

Every command has a finite timeout and its own process group. Command results, logs, two group-return observations, the before/after source inventory, resolved dependencies, build result bundle, executable identity and original app archive are retained. A nonzero command, timeout, surviving child group, changed original pin or source change prevents acceptance.

Source review, Python/YAML parsing and two focused controller regressions passed. The real process-group regression confirmed that a child is terminated after its parent exits on SIGINT; the injected preparation failure confirmed that the final source snapshot and original error are retained. These checks do not exercise Apple compilation. No full-app build, UI test, device test, signing or release has been run by adding this lane. Dispatch it on the dedicated validation branch only after the original current SDK producer and catalog are qualified and the application SDK lock is explicitly updated to that source. The source SHA is always the actual immutable checked-out Actions commit.

This lane uses the existing public xcode-27 route and adds no paid runner or external service. PRO-02 continues to own the coordinated release route.
