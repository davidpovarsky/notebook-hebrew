// One exact application's public AX tree; no actions, global AX root or requests.
function run(argv) {
  if (argv.length !== 4 || !/^[1-9][0-9]*$/.test(argv[0])) throw Error("Expected PID, bundle, executable, exact synthetic body");
  ObjC.import("AppKit");
  ObjC.import("ApplicationServices");
  ObjC.import("CoreFoundation");
  var pid = Number(argv[0]);
  var app = $.NSRunningApplication.runningApplicationWithProcessIdentifier(pid);
  if (app.isNil() || app.bundleIdentifier.js !== argv[1] || app.executableURL.path.js !== argv[2]) throw Error("Wrong or absent app identity");
  if (!$.AXIsProcessTrusted()) throw Error("AX trust precondition false; no access request");
  var root = $.AXUIElementCreateApplication(pid);
  var errors = [];
  var deadline = Date.now() + 3500;
  function read(element, name) {
    var owner = Ref();
    var ownerRC = $.AXUIElementGetPid(element, owner);
    if (ownerRC !== 0 || Number(owner[0]) !== pid) throw Error("AX element not owned by exact PID");
    var timeoutRC = $.AXUIElementSetMessagingTimeout(element, 0.25);
    if (timeoutRC !== 0) throw Error("Per-object AX timeout could not be bounded");
    var output = Ref();
    var rc = $.AXUIElementCopyAttributeValue(element, $(name), output);
    if (rc !== 0) { errors.push({attribute:name, code:Number(rc)}); return null; }
    return output[0];
  }
  function stringValue(value) {
    if (value === null || $.CFGetTypeID(value) !== $.CFStringGetTypeID()) return null;
    return String(ObjC.unwrap(ObjC.castRefToObject(value)));
  }
  var windows = read(root, "AXWindows");
  if (windows === null || $.CFGetTypeID(windows) !== $.CFArrayGetTypeID()) throw Error("Owned AX windows unavailable");
  var windowCount = Number($.CFArrayGetCount(windows));
  if (windowCount !== 1) throw Error("Expected one unambiguous owned document window, got " + windowCount);
  var queue = [{element:$.CFArrayGetValueAtIndex(windows, 0), depth:0}];
  var visited = 0;
  var texts = [];
  while (queue.length && visited < 128 && Date.now() < deadline) {
    var current = queue.shift();
    visited++;
    var role = stringValue(read(current.element, "AXRole"));
    if (role === "AXTextArea") {
      var body = stringValue(read(current.element, "AXValue"));
      texts.push({role:role, depth:current.depth, body:body,
                  equalsExpected:body !== null && body.replace(/\n+$/, "") === argv[3].replace(/\n+$/, "")});
      if (texts[texts.length - 1].equalsExpected) break;
    }
    if (current.depth < 18) {
      var children = read(current.element, "AXChildren");
      if (children !== null && $.CFGetTypeID(children) === $.CFArrayGetTypeID()) {
        var count = Math.min(Number($.CFArrayGetCount(children)), 128 - visited - queue.length);
        for (var i = 0; i < count; i++) queue.push({element:$.CFArrayGetValueAtIndex(children, i), depth:current.depth + 1});
      }
    }
  }
  return JSON.stringify({exactPID:pid, AXAlreadyTrusted:true, windowCount:windowCount,
    visitedNodes:visited, textAreas:texts, attributeErrors:errors,
    matched:texts.some(function(t){return t.equalsExpected;}),
    traversalBounded:true, truncated:queue.length > 0, actionsPerformed:0});
}
