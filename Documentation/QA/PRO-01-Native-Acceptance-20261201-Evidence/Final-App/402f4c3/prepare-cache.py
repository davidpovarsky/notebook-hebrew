import pathlib,json,subprocess,hashlib,datetime,os,shutil
root=pathlib.Path('/Users/m1/builds/notebook-pro01-native-718d21f-20261201')
revision=root/'revisions/402f4c3';source=root/'source'
sha='402f4c3fc5c2e48c2e639e91b720e4159edae7e4'
r={'owner':'PRO-01-native-acceptance','sourceSHA':sha,'startedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'buildDispatched':False}
assert json.loads((root/'CURRENT_SOURCE.json').read_text())['sourceSHA']==sha
manifest=json.loads((revision/'source-manifest.json').read_text())
for item in manifest:
 p=source/item['path'];assert p.is_file() and not p.is_symlink() and hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'],item['path']
r['trackedFilesVerified']=len(manifest);r['sourceZeroMismatches']=True
q=subprocess.run(['/Users/m1/.local/bin/mac-storage','plan','--workspace',str(source),'--project','Notebook','--profile','ios-simulator-release-candidate'],capture_output=True,text=True,timeout=35)
assert q.returncode==0,q.stderr
plan=json.loads(q.stdout);assert plan['job_key']=='bb927e43bab4515a7281b904',plan
(revision/'storage-plan.json').write_text(json.dumps(plan,indent=2)+'\n');r['storagePlan']=plan
pin='927141c25475f99a0f2a5e1b4e2318005bc99fa1';tree='11ac0a44aa7e7313c8d73576b5f99a586348aa78';url='https://github.com/davidpovarsky/iTorahShortcutsKit';name='iTorahShortcutsKit-d645172c'
lock=json.loads((source/'Notebook.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved').read_text())
matching=[p for p in lock['pins'] if p.get('location','').removesuffix('.git')==url]
assert len(matching)==1 and matching[0]['state']['revision']==pin,matching
r['originalPrivatePin']=pin;r['originalPrivateTree']=tree;r['privateRepositoryURL']=url
def verify(p):
 q=subprocess.run(['git','-C',str(p),'rev-parse',pin+'^{commit}',pin+'^{tree}'],capture_output=True,text=True,timeout=10)
 assert q.returncode==0 and q.stdout.split()==[pin,tree],(str(p),q.returncode,q.stdout,q.stderr)
 return {'pin':pin,'tree':tree,'verified':True}
candidates=[pathlib.Path('/Users/m1/caches/managed/packages/c094000f3a0a78d0086ffb8c/repositories')/name,pathlib.Path('/Users/m1/Library/Caches/org.swift.swiftpm/repositories')/name,pathlib.Path(plan['sources'])/'repositories'/name]
chosen=None
r['existingCandidates']=[]
for p in candidates:
 if p.exists():
  try:
   result=verify(p);r['existingCandidates'].append({'path':str(p),**result});chosen=p;break
  except AssertionError as e:r['existingCandidates'].append({'path':str(p),'error':str(e)})
assert chosen is not None,'No verified original local iTorah repository; do not network-clone private dependency'
r['verifiedCopySource']=str(chosen);r['ownedDestinations']=[]
for p in [pathlib.Path(plan['packages'])/'repositories'/name,pathlib.Path(plan['sources'])/'repositories'/name]:
 created=False
 if not p.exists():
  p.parent.mkdir(parents=True,exist_ok=True)
  q=subprocess.run(['git','clone','--mirror','--no-hardlinks',str(chosen),str(p)],capture_output=True,text=True,timeout=30)
  assert q.returncode==0,q.stderr
  q=subprocess.run(['git','-C',str(p),'remote','set-url','origin',url],capture_output=True,text=True,timeout=10)
  assert q.returncode==0,q.stderr
  created=True
 result=verify(p);r['ownedDestinations'].append({'path':str(p),'createdIndependentMirror':created,**result})
r['networkClonePerformed']=False;r['finishedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat();r['diskFreeBytes']=shutil.disk_usage('/System/Volumes/Data').free
(revision/'dependency-cache-preseed.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r))
