import os, pathlib, json, plistlib, subprocess, hashlib, datetime, time, signal, stat, re, resource
ROOT=pathlib.Path('/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03')
SRC=pathlib.Path('/Users/m1/caches/managed/derived/1c27976098a9f84a2c9d9f4a/Build/Products/Debug/Notebook.app')
OUT=ROOT/'mac-qa-team-signature-01'
APP=OUT/'Notebook.app'
BUNDLE='com.davidpovarsky.NotebookHebrew.QA.d2f85ca0'
TEAM='NA6HPWARQ2'
SOURCE='57f8ff693807700e6dc9f177a845c5f1ebc38a91'
KEYCHAIN='/Users/m1/Library/Keychains/apple-signing.keychain-db'
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()
def inventory(root):
    return {str(p.relative_to(root)):({'link':os.readlink(p)} if p.is_symlink() else {'sha256':sha(p),'bytes':p.stat().st_size,'mode':stat.S_IMODE(p.stat().st_mode)}) for p in root.rglob('*') if p.is_symlink() or p.is_file()}
def call(args, limit=30):
    p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    processes.append({'pid':p.pid,'pgid':p.pid,'tool':pathlib.Path(args[0]).name})
    try: stdout,stderr=p.communicate(timeout=limit)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid,signal.SIGTERM)
        try: stdout,stderr=p.communicate(timeout=4)
        except subprocess.TimeoutExpired: os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate(timeout=4)
        raise RuntimeError(pathlib.Path(args[0]).name+' exceeded its own bound')
    if p.returncode: raise RuntimeError(pathlib.Path(args[0]).name+' exit '+str(p.returncode)+': '+stderr[-1000:])
    return stdout,stderr
def entitlements(p):
    a,b=call(['/usr/bin/codesign','--display','--entitlements','-','--xml',str(p)])
    return plistlib.loads(a.encode()) if a.strip() else {}
assert os.getuid()==501 and os.uname().nodename=='b9c3396a-d75c-4700-870e-9cb7387c97ae'
identity=os.environ.get('APPLE_CODESIGN_SHA1','')
assert re.fullmatch('[0-9a-fA-F]{40}',identity),'Existing identity variable not available'
processes=[]
df,_=call(['/bin/df','-k','/System/Volumes/Data'],5);free=int(df.splitlines()[-1].split()[3])*1024
pressure=int(call(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],5)[0])
mem=call(['/usr/bin/memory_pressure','-Q'],5)[0];pct=int(re.search(r'(\d+)%',mem).group(1))
assert free>=8*1024**3+192*1024**2 and pressure<4 and pct>=28,(free,pressure,pct)
assert SRC.is_dir() and not APP.exists() and not (OUT/'RESULT.json').exists()
info=plistlib.loads((SRC/'Contents/Info.plist').read_bytes())
assert info['CFBundleIdentifier']==BUNDLE and str(info['CFBundleVersion'])=='2026121102'
valid,_=call(['/usr/bin/security','find-identity','-v','-p','codesigning',KEYCHAIN])
assert identity.lower() in valid.lower() and TEAM in valid and 'Apple Distribution' in valid
call(['/usr/bin/codesign','--verify','--deep','--strict','--verbose=2',str(SRC)])
before=inventory(SRC)
OUT.mkdir(exist_ok=True)
record={'schema':1,'startedAt':now(),'controllerPID':os.getpid(),'sourceSHA':SOURCE,'sourceApp':str(SRC),'outputApp':str(APP),'bundleIdentifier':BUNDLE,'version':'1.5.2/2026121102','expectedTeamIdentifier':TEAM,'signingIdentityKind':'existing authorized Apple Distribution','keychainChanged':False,'profilesChanged':False,'productOrSDKSourceChanged':False,'appLaunched':False,'admission':{'freeBytes':free,'pressure':pressure,'freeMemoryPercent':pct,'newDiskForecast':201326592,'rssForecast':268435456},'sourceInventoryBefore':before,'commands':[]}
(OUT/'START.json').write_text(json.dumps(record,indent=2)+'\n')
started=time.monotonic()
try:
    call(['/usr/bin/ditto','--rsrc','--extattr','--acl',str(SRC),str(APP)],40)
    assert inventory(APP)==before,'Copy differs before isolated changes'
    original_info=dict(info)
    info['CFBundleDisplayName']='Notebook Sync QA d2f85ca0'
    info['CFBundleName']='Notebook Sync QA d2f85ca0'
    ip=APP/'Contents/Info.plist';fmt=plistlib.FMT_BINARY if ip.read_bytes().startswith(b'bplist') else plistlib.FMT_XML
    ip.write_bytes(plistlib.dumps(info,fmt=fmt,sort_keys=False))
    changed_names=['Contents/Info.plist']
    for p in (APP/'Contents/Resources').rglob('InfoPlist.strings'):
        text,_=call(['/usr/bin/plutil','-convert','json','-o','-',str(p)])
        loc=json.loads(text);changed=False
        for k in ('CFBundleDisplayName','CFBundleName'):
            if k in loc:loc[k]='Notebook Sync QA d2f85ca0';changed=True
        if changed:
            p.write_bytes(plistlib.dumps(loc,fmt=plistlib.FMT_BINARY,sort_keys=False));changed_names.append(str(p.relative_to(APP)))
    frameworks=sorted(APP.rglob('*.framework'),key=lambda p:len(p.parts),reverse=True)
    dylibs=sorted((p for p in APP.rglob('*.dylib') if not p.is_symlink()),key=lambda p:len(p.parts),reverse=True)
    extensions=sorted((APP/'Contents/PlugIns').glob('*.appex'))
    assert len(extensions)==4
    bundles=frameworks+extensions+[APP]
    original_ents={str(p.relative_to(APP)):entitlements(p) for p in bundles}
    metadata={n:v for n,v in before.items() if 'appintents' in n.lower()}
    assert metadata,'No original App Intents metadata found'
    for target in dylibs+frameworks+extensions+[APP]:
        assert time.monotonic()-started<180,'Total signing deadline'
        argv=['/usr/bin/codesign','--force','--sign',identity,'--keychain',KEYCHAIN,'--timestamp=none','--preserve-metadata=identifier,entitlements,flags,runtime',str(target)]
        a,b=call(argv,35)
        record['commands'].append({'target':str(target.relative_to(APP)),'returncode':0,'stderr':b[-1500:]})
    identities=[]
    for p in bundles:
        call(['/usr/bin/codesign','--verify','--deep','--strict','--verbose=2',str(p)])
        assert entitlements(p)==original_ents[str(p.relative_to(APP))],'Entitlements changed'
        a,b=call(['/usr/bin/codesign','--display','--verbose=4',str(p)])
        text=a+b;assert 'TeamIdentifier='+TEAM in text and 'Signature=adhoc' not in text
        identities.append({'path':str(p.relative_to(APP)),'team':TEAM,'strictVerification':True})
    after=inventory(APP)
    assert {n:after[n] for n in metadata}==metadata,'App Intents metadata changed'
    assert inventory(SRC)==before,'Original source app changed'
    final_info=plistlib.loads(ip.read_bytes())
    assert {k:v for k,v in final_info.items() if k not in ('CFBundleName','CFBundleDisplayName')}=={k:v for k,v in original_info.items() if k not in ('CFBundleName','CFBundleDisplayName')}
    changed=[n for n in sorted(set(before)|set(after)) if before.get(n)!=after.get(n)]
    record.update({'status':'PASS','identityChecks':identities,'entitlementsUnchanged':True,'appIntentsMetadataUnchanged':True,'sourceAppUnchanged':True,'displayName':final_info['CFBundleDisplayName'],'changedResourceNames':changed_names,'changedPaths':changed,'outputInventory':after,'scope':'Local QA signature/binding experiment only; no runtime, release, App Group or profile acceptance'})
except BaseException as e:
    record.update({'status':'FAILED','error':type(e).__name__+': '+str(e)})
    raise
finally:
    record.update({'endedAt':now(),'elapsedSeconds':round(time.monotonic()-started,3),'processes':processes,'selfPeakRSSBytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
    out=OUT/'RESULT.json';out.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({'path':str(out),'sha256':sha(out),'status':record.get('status'),'outputApp':str(APP),'appLaunched':False,'elapsedSeconds':record['elapsedSeconds']}),flush=True)
