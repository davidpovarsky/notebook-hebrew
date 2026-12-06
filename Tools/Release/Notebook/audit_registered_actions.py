import pathlib,json,sys,hashlib,plistlib,datetime,subprocess
from release_config import release_context
sha=sys.argv[1];app=pathlib.Path(sys.argv[2]);phase=sys.argv[3]
r, VERSION, BUILD = release_context(sha)
d=r/"validation"/sha[:12]
info=plistlib.loads((app/"Info.plist").read_bytes())
assert info["CFBundleVersion"]==BUILD and info["CFBundleShortVersionString"]==VERSION
assert info["CFBundleIdentifier"]=="com.davidpovarsky.NotebookHebrew"
assert info.get("NSSupportsLiveActivities") is True
m=app/"Metadata.appintents/extract.actionsdata";f=app/"Frameworks/NotebookKit.framework/Metadata.appintents"
assert all((f/n).is_file() for n in ["extract.actionsdata","extract.packagedata","version.json"])
x=json.loads(m.read_text());acts=x["actions"];acts=acts.values() if isinstance(acts,dict) else acts
a=next(a for a in acts if a["identifier"]=="AppleNotesSyncIntent")
assert a["fullyQualifiedTypeName"]=="Notebook.AppleNotesSyncIntent" and a["isDiscoverable"] and not a["openAppWhenRun"]
assert set(p["name"] for p in a["parameters"])=={"action","files","payload"}
assert any(a["actionIdentifier"]=="AppleNotesSyncIntent" for a in x["autoShortcuts"])
assert any(action["identifier"]=="iTorahBridgeIntent" for action in acts), "Original SDK host intent missing"
receiver=next(action for action in acts if action["identifier"]=="AppleNotesNotificationIntent")
assert receiver["fullyQualifiedTypeName"]=="Notebook.AppleNotesNotificationIntent" and receiver["isDiscoverable"] and not receiver["openAppWhenRun"]
assert set(p["name"] for p in receiver["parameters"])=={"request"}

assert any("ResumeNotesSyncIntent" in action["identifier"] for action in acts) or b"ResumeNotesSyncIntent" in (f/"extract.actionsdata").read_bytes(), "Resume intent missing"
phrases=[p["key"] for shortcut in x["autoShortcuts"] for p in shortcut["phraseTemplates"]]
assert all("apple" not in p.casefold() for p in phrases), phrases
for lang in ["en","he"]:
 table=app/(lang+".lproj")/"AppShortcuts.strings"
 if table.exists():
  values=plistlib.loads(subprocess.check_output(["plutil","-convert","xml1","-o","-",str(table)]))
  assert all("apple" not in str(k).casefold() and "apple" not in str(v).casefold() for k,v in values.items()), values
v=json.loads((f/"extract.actionsdata").read_text());acts=v["actions"];acts=acts.values() if isinstance(acts,dict) else acts
assert any(a["identifier"]=="NewNoteIntent" for a in acts)
receipt={"sourceSHA":sha,"phase":phase,"bundle":info["CFBundleIdentifier"],"version":info["CFBundleShortVersionString"],"build":info["CFBundleVersion"],"syncAction":a,"frameworkMetadata":{n:hashlib.sha256((f/n).read_bytes()).hexdigest() for n in ["extract.actionsdata","extract.packagedata","version.json"]},"checkedAt":datetime.datetime.now(datetime.timezone.utc).isoformat()}
(d/(phase+"-registered-actions.json")).write_text(json.dumps(receipt,indent=2)+"\n")
print(json.dumps({"phase":phase,"build":receipt["build"],"syncIntent":a["identifier"],"embeddedFrameworkMetadata":True}))
