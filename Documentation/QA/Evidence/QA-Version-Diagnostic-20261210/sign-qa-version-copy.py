import os, pathlib, json, plistlib, subprocess, hashlib, datetime, time, signal, stat, re, resource
ROOT=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0')
SRC=ROOT/'mac-qa-artifact-from-mac2-01/verified/Notebook.app'
OUT=ROOT/'qa-team-signature-02'
APP=OUT/'Notebook.app'
BUNDLE='com.davidpovarsky.NotebookHebrew.QA.d2f85ca0'
TEAM='NA6HPWARQ2'
SOURCE='f0b1de974750e5430bdfc747a3568e60aaba4f57'
OLD_BUILD='2026120702'
NEW_BUILD='2026121001'
MARKETING_VERSION='1.5.2'
VERSION_PATHS=['Contents/Info.plist', 'Contents/PlugIns/NotebookQuickLook.appex/Contents/Info.plist', 'Contents/PlugIns/NotebookShare.appex/Contents/Info.plist', 'Contents/PlugIns/NotebookThumbnail.appex/Contents/Info.plist', 'Contents/PlugIns/NotebookWidgets.appex/Contents/Info.plist']
EXPECTED_SOURCE_INFO_SHA256={'Contents/Info.plist': 'a4ad75820d87e95d46fc72386bbd3c9f38cc057f2ae819d4bca7b34bc7e61a7b', 'Contents/PlugIns/NotebookQuickLook.appex/Contents/Info.plist': 'd6c7fe8ce7dff2578cffe9716e24608defbb0cdfbcabc76233d382d51e5dd0d5', 'Contents/PlugIns/NotebookShare.appex/Contents/Info.plist': '7261676da79386b4767e4221e05a8885a7c5816f647b313fdf7c6a11e9acff8a', 'Contents/PlugIns/NotebookThumbnail.appex/Contents/Info.plist': '33ea19094c98a92d2cdda376d148c3fb24ff55a80e881a86962753bffd7fabdd', 'Contents/PlugIns/NotebookWidgets.appex/Contents/Info.plist': 'ee9f813aa1e9ca9583c329003a80e5df08b13925539e2cd7c498968346e37569'}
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
assert os.getuid()==501 and os.uname().nodename=='109bcd84-6a7a-475f-9c53-0cf427912d04'
identity=os.environ.get('APPLE_CODESIGN_SHA1','')
assert re.fullmatch('[0-9a-fA-F]{40}',identity),'Existing identity variable not available'
processes=[]
df,_=call(['/bin/df','-k','/System/Volumes/Data'],5);free=int(df.splitlines()[-1].split()[3])*1024
pressure=int(call(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],5)[0])
mem=call(['/usr/bin/memory_pressure','-Q'],5)[0];pct=int(re.search(r'(\d+)%',mem).group(1))
assert free>=8*1024**3+192*1024**2 and pressure<4 and pct>=28,(free,pressure,pct)
assert SRC.is_dir() and not APP.exists() and not (OUT/'RESULT.json').exists()
info=plistlib.loads((SRC/'Contents/Info.plist').read_bytes())
assert info['CFBundleIdentifier']==BUNDLE and str(info['CFBundleVersion'])==OLD_BUILD
assert str(info['CFBundleShortVersionString'])==MARKETING_VERSION
assert all(sha(SRC/rel)==expected for rel,expected in EXPECTED_SOURCE_INFO_SHA256.items()),'Original bundle metadata differs from verified f0 artifact'
valid,_=call(['/usr/bin/security','find-identity','-v','-p','codesigning',KEYCHAIN])
assert identity.lower() in valid.lower() and TEAM in valid and 'Apple Distribution' in valid
call(['/usr/bin/codesign','--verify','--deep','--strict','--verbose=2',str(SRC)])
before=inventory(SRC)
previous_app=ROOT/'qa-team-signature-01/Notebook.app'
assert previous_app.is_dir(),'Preserved signed copy01 is unavailable'
previous_inventory=inventory(previous_app)
OUT.mkdir(exist_ok=True)
record={'schema':1,'startedAt':now(),'controllerPID':os.getpid(),'sourceSHA':SOURCE,'sourceApp':str(SRC),'outputApp':str(APP),'bundleIdentifier':BUNDLE,'version':MARKETING_VERSION+'/'+NEW_BUILD,'sourceVersion':MARKETING_VERSION+'/'+OLD_BUILD,'diagnosticState':'QA version-selection hypothesis only','expectedTeamIdentifier':TEAM,'signingIdentityKind':'existing authorized Apple Distribution','keychainChanged':False,'profilesChanged':False,'productOrSDKSourceChanged':False,'appLaunched':False,'admission':{'freeBytes':free,'pressure':pressure,'freeMemoryPercent':pct,'newDiskForecast':201326592,'rssForecast':268435456},'sourceInventoryBefore':before,'commands':[]}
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
    # Version-only diagnostic delta in the copied main app and its four copied extensions.
    actual_version_paths=['Contents/Info.plist']+sorted(str((p/'Contents/Info.plist').relative_to(APP)) for p in (APP/'Contents/PlugIns').glob('*.appex'))
    assert sorted(actual_version_paths)==sorted(VERSION_PATHS),'Unexpected app extension set'
    version_changes=[]
    for rel in VERSION_PATHS:
        target=APP/rel
        source_info=plistlib.loads((SRC/rel).read_bytes())
        target_info=plistlib.loads(target.read_bytes())
        assert str(source_info['CFBundleVersion'])==OLD_BUILD
        assert str(target_info['CFBundleVersion'])==OLD_BUILD
        assert str(source_info['CFBundleShortVersionString'])==str(target_info['CFBundleShortVersionString'])==MARKETING_VERSION
        original_target=dict(target_info)
        target_info['CFBundleVersion']=NEW_BUILD
        fmt=plistlib.FMT_BINARY if target.read_bytes().startswith(b'bplist') else plistlib.FMT_XML
        target.write_bytes(plistlib.dumps(target_info,fmt=fmt,sort_keys=False))
        reread=plistlib.loads(target.read_bytes())
        assert reread['CFBundleVersion']==NEW_BUILD
        assert {k:v for k,v in reread.items() if k!='CFBundleVersion'}=={k:v for k,v in original_target.items() if k!='CFBundleVersion'}
        version_changes.append({'path':rel,'oldBuild':str(source_info['CFBundleVersion']),'newBuild':str(reread['CFBundleVersion']),'marketingVersion':str(reread['CFBundleShortVersionString']),'otherKeysUnchangedByVersionStep':True,'sourceInfoSHA256':sha(SRC/rel),'derivedInfoSHA256':sha(target)})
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
    assert inventory(previous_app)==previous_inventory,'Preserved signed copy01 changed'
    final_info=plistlib.loads(ip.read_bytes())
    assert {k:v for k,v in final_info.items() if k not in ('CFBundleName','CFBundleDisplayName','CFBundleVersion')}=={k:v for k,v in original_info.items() if k not in ('CFBundleName','CFBundleDisplayName','CFBundleVersion')}
    for entry in version_changes:
        final=plistlib.loads((APP/entry['path']).read_bytes())
        assert str(final['CFBundleVersion'])==NEW_BUILD and str(final['CFBundleShortVersionString'])==MARKETING_VERSION
        assert sha(APP/entry['path'])==entry['derivedInfoSHA256'],'Bundle metadata changed during signing'
    changed=[n for n in sorted(set(before)|set(after)) if before.get(n)!=after.get(n)]
    record.update({'status':'PASS','identityChecks':identities,'entitlementsUnchanged':True,'appIntentsMetadataUnchanged':True,'sourceAppUnchanged':True,'displayName':final_info['CFBundleDisplayName'],'versionChanges':version_changes,'versionChangedPaths':VERSION_PATHS,'marketingVersionsUnchanged':True,'oldAndOriginalCopiesPreserved':True,'previousSignedCopyPath':str(previous_app),'previousSignedCopyInventorySHA256':hashlib.sha256(json.dumps(previous_inventory,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'changedResourceNames':changed_names,'changedPaths':changed,'outputInventory':after,'scope':'Local QA build-version selection diagnostic only; no runtime, release, App Group or profile acceptance'})
except BaseException as e:
    record.update({'status':'FAILED','error':type(e).__name__+': '+str(e)})
    raise
finally:
    record.update({'endedAt':now(),'elapsedSeconds':round(time.monotonic()-started,3),'processes':processes,'selfPeakRSSBytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
    out=OUT/'RESULT.json';out.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({'path':str(out),'sha256':sha(out),'status':record.get('status'),'outputApp':str(APP),'appLaunched':False,'elapsedSeconds':record['elapsedSeconds']}),flush=True)
