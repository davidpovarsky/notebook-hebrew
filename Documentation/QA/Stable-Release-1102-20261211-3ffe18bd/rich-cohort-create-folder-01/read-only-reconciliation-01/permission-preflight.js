// Read-only permission query inside the same /usr/bin/osascript executable.
// No Application object, Apple-event dispatch, launch, activation, or TCC mutation.
function run(argv) {
    var out = {
        schema: "NotebookNotesPermissionPreflight.v1",
        outcome: "BLOCKED_UNKNOWN", permissionGrantedAtCheck: false,
        rawOSStatus: null, nativePermissionCallAttempts: 0, permissionCheckReturned: false, notesEventsSent: 0,
        notesWrites: 0, askUserIfNeeded: false,
        targetBundleID: "com.apple.Notes", eventClassHex: "0x2a2a2a2a",
        eventIDHex: "0x2a2a2a2a", before: null, after: null,
        caller: null, nonce: null, error: null
    };
    try {
        if (argv.length !== 2 || !/^[0-9a-f]{32}$/.test(argv[0]) ||
                !/^[1-9][0-9]*$/.test(argv[1])) throw Error("Invalid caller binding");
        out.nonce = argv[0];
        ObjC.import("Foundation");
        ObjC.import("AppKit");
        ObjC.import("CoreServices");
        ObjC.import("unistd");
        out.caller = {pid: Number($.getpid()), ppid: Number($.getppid()),
                      uid: Number($.getuid()), euid: Number($.geteuid()),
                      pgid: Number($.getpgrp()), executable: "/usr/bin/osascript"};
        if (out.caller.uid !== 501 || out.caller.euid !== 501 ||
                out.caller.ppid !== Number(argv[1])) throw Error("Caller identity changed");
        function currentTarget() {
            var matches = $.NSRunningApplication.runningApplicationsWithBundleIdentifier("com.apple.Notes");
            var count = Number(matches.count);
            if (count !== 1) return {count: count, instance: null};
            var app = matches.objectAtIndex(0);
            var launched = app.launchDate;
            if (app.isTerminated || launched.isNil()) throw Error("Target not stable");
            var value = {pid: Number(app.processIdentifier),
                         bundleID: ObjC.unwrap(app.bundleIdentifier),
                         launchEpochSeconds: Number(launched.timeIntervalSince1970)};
            if (value.bundleID !== "com.apple.Notes" || value.pid <= 0 ||
                    Math.floor(value.pid) !== value.pid ||
                    !isFinite(value.launchEpochSeconds) || value.launchEpochSeconds <= 0)
                throw Error("Invalid target identity");
            return {count: count, instance: value};
        }
        out.before = currentTarget();
        if (out.before.count === 0) {
            out.outcome = "BLOCKED_TARGET_NOT_RUNNING";
            return JSON.stringify(out);
        }
        if (out.before.count !== 1) {
            out.outcome = "BLOCKED_AMBIGUOUS_TARGET";
            return JSON.stringify(out);
        }
        var descriptor = $.NSAppleEventDescriptor.descriptorWithProcessIdentifier(out.before.instance.pid);
        if (descriptor.isNil()) throw Error("Missing target descriptor");
        var address = descriptor.aeDesc;
        if (address === undefined || address === null) throw Error("Unavailable descriptor pointer");
        // The public ABI is OSStatus(pointer, AEEventClass, AEEventID, Boolean).
        // No AEDesc allocation, memory-layout guess, or pointer dereference.
        ObjC.bindFunction("AEDeterminePermissionToAutomateTarget",
            ["int", ["pointer", "unsigned int", "unsigned int", "bool"]]);
        out.nativePermissionCallAttempts = 1;
        var status = $.AEDeterminePermissionToAutomateTarget(address, 0x2a2a2a2a, 0x2a2a2a2a, false);
        out.permissionCheckReturned = true;
        if (typeof status !== "number" || !isFinite(status) || Math.floor(status) !== status)
            throw Error("Unclassified native return");
        out.rawOSStatus = status;
        out.after = currentTarget();
        if (JSON.stringify(out.before) !== JSON.stringify(out.after)) {
            out.outcome = "BLOCKED_TARGET_CHANGED";
        } else if (status === 0) {
            out.outcome = "PERMITTED_AT_CHECK";
            out.permissionGrantedAtCheck = true;
        } else if (status === -1743) {
            out.outcome = "BLOCKED_DENIED";
        } else if (status === -1744) {
            out.outcome = "BLOCKED_WOULD_PROMPT";
        } else {
            out.outcome = "BLOCKED_UNCLASSIFIED_STATUS";
        }
        // descriptor remains strongly referenced until after the native call and target recheck.
        if (descriptor.isNil()) throw Error("Descriptor lifetime check failed");
    } catch (error) {
        out.outcome = "BLOCKED_UNKNOWN";
        out.permissionGrantedAtCheck = false;
        out.error = String(error).slice(0,2000);
    }
    return JSON.stringify(out);
}
