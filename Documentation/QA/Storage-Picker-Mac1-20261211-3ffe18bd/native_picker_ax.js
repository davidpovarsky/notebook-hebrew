// New QA-only public AX selectors. Existing trust is required; never requested.
// All reads/actions stay inside the exact owned Notebook process.
function run(argv) {
  if (argv.length !== 2) throw Error("Expected immutable scope JSON and one mode");
  var c = JSON.parse(argv[0]), mode = argv[1];
  if (!Number.isInteger(c.pid) || c.pid <= 0) throw Error("Invalid PID");
  ObjC.import("AppKit"); ObjC.import("ApplicationServices"); ObjC.import("CoreFoundation");
  var deadline = Date.now() + 3500, visited = 0;
  function identity() {
    var a = $.NSRunningApplication.runningApplicationWithProcessIdentifier(c.pid);
    var f = $.NSWorkspace.sharedWorkspace.frontmostApplication;
    if (a.isNil() || a.bundleIdentifier.js !== c.bundle || a.executableURL.path.js !== c.executable)
      throw Error("Wrong application identity");
    if (f.isNil() || Number(f.processIdentifier) !== c.pid) throw Error("Owned app is not frontmost");
  }
  identity();
  if (!$.AXIsProcessTrusted()) throw Error("Existing AX trust required; no prompt");
  var root = $.AXUIElementCreateApplication(c.pid), performed = [], cache = {};
  function read(e, name) {
    if (Date.now() >= deadline) throw Error("Bounded AX observation expired");
    var key=String(Number($.CFHash(e)))+":"+name, hits=cache[key] || [];
    for (var h=0; h<hits.length; h++) if ($.CFEqual(hits[h].e,e)) return hits[h].value;
    var p = Ref();
    if ($.AXUIElementGetPid(e, p) !== 0 || Number(p[0]) !== c.pid) throw Error("Foreign AX element");
    if ($.AXUIElementSetMessagingTimeout(e, 0.10) !== 0) throw Error("AX timeout unavailable");
    var out = Ref(), rc = $.AXUIElementCopyAttributeValue(e, $(name), out);
    var value=rc === 0 ? out[0] : null;
    hits.push({e:e,value:value}); cache[key]=hits;
    return value;
  }
  function scalar(v) {
    if (v === null) return null;
    var t = $.CFGetTypeID(v);
    if (t === $.CFStringGetTypeID() || t === $.CFNumberGetTypeID() || t === $.CFBooleanGetTypeID())
      return ObjC.unwrap(ObjC.castRefToObject(v));
    return null;
  }
  function array(v) {
    if (v === null || $.CFGetTypeID(v) !== $.CFArrayGetTypeID()) return [];
    var a = [], n = Number($.CFArrayGetCount(v));
    if (n > 512) throw Error("AX collection exceeds scope bound");
    for (var i = 0; i < n; i++) a.push($.CFArrayGetValueAtIndex(v, i));
    return a;
  }
  function attr(e, name) { return scalar(read(e, name)); }
  function nodes(e, max) {
    var q = [{e:e, depth:0}], out = [];
    while (q.length) {
      if (out.length >= max || ++visited > 1200) throw Error("AX traversal exceeds scope bound");
      var x = q.shift(); out.push(x.e);
      if (x.depth < 15) array(read(x.e, "AXChildren")).forEach(function(y) {q.push({e:y,depth:x.depth+1});});
    }
    return out;
  }
  function press(e, label) {
    identity();
    if (attr(e, "AXEnabled") === false) throw Error("Disabled native control");
    var actions = Ref();
    if ($.AXUIElementCopyActionNames(e, actions) !== 0) throw Error("Native actions unavailable");
    var names = array(actions[0]).map(scalar);
    if (names.indexOf("AXPress") < 0) throw Error("No native AXPress action");
    var rc = $.AXUIElementPerformAction(e, $("AXPress"));
    if (rc !== 0) throw Error("Native press failed: " + rc);
    performed.push(label);
    cache={}; // Each actual native mutation invalidates this call's read snapshot.
  }
  function unique(a, message) {if (a.length !== 1) throw Error(message + ": " + a.length); return a[0];}
  function windows() {return array(read(root, "AXWindows"));}
  function menu(name) {
    var bar = read(root, "AXMenuBar");
    if (bar === null) throw Error("Native menu bar unavailable");
    var item = unique(array(read(bar, "AXChildren")).filter(function(e) {return attr(e,"AXTitle") === name;}), "Native menu missing/ambiguous");
    press(item, "menu:" + name);
    return nodes(item, 120).filter(function(e) {return attr(e,"AXRole") === "AXMenuItem";});
  }
  function panel() {
    var w = unique(windows().filter(function(e) {return attr(e,"AXTitle") === "Open";}), "Original Open panel missing/ambiguous");
    var all = nodes(w, 360);
    function button(name) {return unique(all.filter(function(e) {return attr(e,"AXRole") === "AXButton" && attr(e,"AXTitle") === name;}), "Native panel button missing/ambiguous");}
    return {w:w, all:all, open:button("Open"), cancel:button("Cancel")};
  }
  function strings(all) {
    var out = [];
    all.forEach(function(e) { ["AXTitle","AXValue","AXDescription","AXFilename","AXURL"].forEach(function(k) {
      var v = attr(e,k); if (typeof v === "string") out.push(v);
    }); });
    return out;
  }
  function expectedNames(all) {
    var values = strings(all);
    return c.names.filter(function(n) {return values.some(function(v) {return v === n || v === c.selectionPath + "/" + n || v === "file://" + c.selectionPath + "/" + n;});});
  }
  function location(p) {
    var values = strings(p.all), base = c.selectionPath.split("/").pop();
    var exact = values.some(function(v) {return v === c.selectionPath || v === "file://" + c.selectionPath || v === base;});
    if (!exact || expectedNames(p.all).length !== c.names.length) throw Error("Fresh synthetic folder not qualified in native panel");
    return {nativeFolderLabelQualified:true, expectedNamesVisible:c.names};
  }
  function selection(p) {
    location(p);
    var lists = p.all.filter(function(e) {return ["AXOutline","AXList","AXTable","AXBrowser"].indexOf(attr(e,"AXRole")) >= 0;});
    var candidates = [];
    lists.forEach(function(e) {var a = nodes(e,180); if (expectedNames(a).length === c.names.length) candidates.push({e:e,all:a});});
    candidates.sort(function(a,b) {return a.all.length-b.all.length;});
    if (!candidates.length) throw Error("Native file list not qualified");
    var chosen = candidates[0], selected = array(read(chosen.e,"AXSelectedRows")).concat(array(read(chosen.e,"AXSelectedChildren")));
    if (!selected.length) selected = chosen.all.filter(function(e) {return ["AXRow","AXCell"].indexOf(attr(e,"AXRole")) >= 0 && attr(e,"AXSelected") === true;});
    var names = [];
    selected.forEach(function(e) {
      var found = expectedNames(nodes(e,40));
      if (found.length !== 1) throw Error("Unqualified native selected item");
      if (names.indexOf(found[0]) < 0) names.push(found[0]);
    });
    if (names.sort().join("\n") !== c.names.slice().sort().join("\n")) throw Error("Native selection is not exact expected set");
    return {nativeSelectedNames:names, expectedCount:c.names.length};
  }
  var result = {mode:mode, exactPID:c.pid, existingTrust:true, nativeActions:performed};
  if (mode === "open-menu") {
    var item = unique(menu("File").filter(function(e) {return String(attr(e,"AXMenuItemCmdChar")).toLowerCase() === "o" && attr(e,"AXMenuItemCmdModifiers") === 0;}), "Native Command-O item missing/ambiguous");
    press(item,"File:Open");
  } else if (mode === "panel") {
    panel(); result.originalOpenPanelQualified = true;
  } else if (mode === "path-field" || mode === "focused-path") {
    panel(); var focus = read(root,"AXFocusedUIElement");
    if (focus === null || ["AXTextField","AXComboBox"].indexOf(attr(focus,"AXRole")) < 0)
      throw Error("Native path field is not focused");
    var parent=focus, inSheet=false;
    for (var d=0; d<12 && parent !== null; d++) {
      if (attr(parent,"AXRole") === "AXSheet") {inSheet=true; break;}
      parent=read(parent,"AXParent");
    }
    if (!inSheet) throw Error("Focused path field is not in the owned Go-to-Folder sheet");
    if (mode === "focused-path" && attr(focus,"AXValue") !== c.selectionPath)
      throw Error("Native path field does not equal owned folder");
    result.ownedPathFieldQualified = true;
    result.exactPathValueQualified = mode === "focused-path";
  } else if (mode === "location") {
    result.location = location(panel());
  } else if (mode === "selected") {
    result.selection = selection(panel());
  } else if (mode === "open-selected") {
    var p = panel(); result.selection = selection(p); press(p.open,"Open exact synthetic selection");
  } else if (mode === "cancel") {
    var p = panel(); press(p.cancel,"Cancel original Open panel");
  } else if (mode === "select-document") {
    var item = unique(menu("Window").filter(function(e) {return attr(e,"AXTitle") === c.documentTitle;}), "Native document menu item missing/ambiguous");
    press(item,"Window:" + c.documentTitle);
  } else if (mode === "document") {
    var w = unique(windows().filter(function(e) {return attr(e,"AXTitle") === c.documentTitle;}), "Native document window missing/ambiguous");
    var url = attr(w,"AXDocument");
    if (typeof url !== "string" || decodeURIComponent(url).replace(/^file:\/\//,"") !== c.documentPath) throw Error("Native document URL does not match synthetic file");
    var values = nodes(w,160).filter(function(e) {return attr(e,"AXRole") === "AXTextArea";}).map(function(e) {return attr(e,"AXValue");});
    var exact = values.filter(function(v) {return typeof v === "string" && v.replace(/\n+$/,"") === c.expectedBody.replace(/\n+$/,"");});
    if (exact.length !== 1) throw Error("Native document body not qualified");
    result.documentPath=c.documentPath; result.body=exact[0]; result.exactBodyIgnoringTerminalLF=true;
  } else if (mode === "inventory") {
    result.windows=windows().map(function(e) {
      var title=attr(e,"AXTitle"), url=attr(e,"AXDocument");
      if (typeof url === "string" && url.length && decodeURIComponent(url).indexOf("file://"+c.selectionPath+"/") !== 0 && decodeURIComponent(url).indexOf("file://"+c.libraryPath+"/") !== 0)
        throw Error("Owned app restored a document outside fresh scope");
      var permitted=c.names.map(function(n){return n.replace(/\.[^.]+$/,"");}).concat(["Notebook","Notebook Hebrew","Untitled"]);
      return {title:permitted.indexOf(title)>=0?title:"<unqualified title>",document:url,role:attr(e,"AXRole"),subrole:attr(e,"AXSubrole")};
    });
  } else throw Error("Unsupported QA mode");
  result.visitedNodes=visited; result.bounded=true;
  return JSON.stringify(result);
}
