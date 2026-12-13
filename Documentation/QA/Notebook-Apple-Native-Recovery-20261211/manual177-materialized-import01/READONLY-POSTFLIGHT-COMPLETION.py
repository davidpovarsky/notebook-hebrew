import pathlib,sys,json,hashlib
p=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual177-materialized-01-preparation/MANUAL177-IMPORT.py')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='5f5758d92a44a050feded95abef9df6f72f8efa8c32bdcb225c9db91758cd3a7'
__file__=str(p);sys.argv=[str(p),'copy'];exec(p.read_text().split("try:\n if MODE=='observe':")[0])
MODE='postflight';counter=0;children=[]
assert (E/'COPY-INTENT.json').exists() and (E/'COPY-FAILURE.json').exists() and not (E/'IMPORT-QUALIFIED.json').exists() and left()>15
failed=json.loads((E/'COPY-FAILURE.json').read_text());assert "7617" in failed['message'] and "timeout" in failed['message']
out=call(['/bin/ps','-axo','pid=,ppid=,pgid=,comm='],3)
own=[l for l in out.splitlines() if len(l.split(None,3))==4 and (int(l.split(None,3)[0])==7617 or int(l.split(None,3)[2])==7617)]
save('TIMED-POSTFLIGHT-HELPER-CLOSED.json',{'atUTC':now(),'ownedPIDAndPG':7617,'matchingRows':own,'noSignalsFromThisObservation':True});assert not own
g=json.loads((E/'CURRENT-NATIVE-GRAPH.json').read_text());c=json.loads((E/'CURRENT-GRAPH-COMPARISON.json').read_text())
assert g['actionCount']==177 and len(g['actions'])==177 and c['knownNativeNormalizationEqual'] and c['unclassifiedDifferences']==[] and len(c['all11QADictionariesExact'])==11 and len(c['ordered33FramesExact'])==33
assert c['currentGraphSHA256']==sha(E/'CURRENT-NATIVE-GRAPH.json') and c['expectedUnsignedSHA256']==UNSIGNED
identity=json.loads((E/'NATIVE-IMPORTED-IDENTITY.json').read_text())['nativeShortcut']
before=json.loads((E/'PRE-IMPORT.json').read_text());preserved={}
for name in ['Notebook QA edd324e7 scoped manual v2','Notebook Notes Sync','Notebook Notes Resume','Notebook-QA-edd324e7-recover-session6D04-v5']:
 preserved[name]=native(name)
assert preserved==before['protectedShortcuts']
assert native(NAME)==[identity] and identity==g['nativeShortcut']
session=exact_session();state=cg();assert state['qaAppCount']==0
graph={'path':str(E/'CURRENT-NATIVE-GRAPH.json'),'sha256':sha(E/'CURRENT-NATIVE-GRAPH.json'),'bytes':(E/'CURRENT-NATIVE-GRAPH.json').stat().st_size}
comparison={'path':str(E/'CURRENT-GRAPH-COMPARISON.json'),'sha256':sha(E/'CURRENT-GRAPH-COMPARISON.json'),'bytes':(E/'CURRENT-GRAPH-COMPARISON.json').stat().st_size}
finish('IMPORT-QUALIFIED.json',{'nativeShortcut':identity,'signedSHA256':SIGNED,'unsignedSHA256':UNSIGNED,'graph':graph,'comparison':comparison,'sameSessionBytesUnchanged':session,'protectedOriginalShortcutsUnchanged':True,'current177ActionsQualified':True,'syncInvocation':'NOT_RUN','noAutomaticSuccessor':True,'originalCopyFailurePreserved':True,'completedOnlyReadOnlyPostflight':True,'additionalCopyOrInput':0,'protectedControls':preserved})
