import os,sys,json,pathlib,subprocess,hashlib,time,datetime,re,signal,shutil,traceback
root=pathlib.Path('/Users/m1/builds/notebook-pro01-v3-3ebed39c')
src=root/'source'; ev=root/'rich-table-native01'
manifest=json.loads((root/'SOURCE-MANIFEST.json').read_text())
result={'schema':1,'source':manifest['source'],'owner':'agent-84692119a8ba45c7bc5b4f066c54a93d','conversation':'conv-3ebed39c804c4c5e8b9c540ddfb68003','startedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commands':[],'tests':'NOT_RUN','outcome':'RUNNING','groups':[]}
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(): (ev/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
def verify():
    mismatches=[x['path'] for x in manifest['files'] if not (src/x['path']).is_file() or digest(src/x['path'])!=x['sha256']]
    assert not mismatches,mismatches
    assert subprocess.check_output(['/usr/bin/git','-C',str(src),'rev-parse','HEAD'],text=True).strip()==manifest['source']
def capacity():
    vm=subprocess.check_output(['/usr/bin/vm_stat'],text=True)
    page=int(re.search(r'page size of (\d+) bytes',vm).group(1))
    available=sum(int(re.search(r'^'+re.escape(k)+r':\s*(\d+)',vm,re.M).group(1)) for k in ['Pages free','Pages inactive','Pages speculative'])*page
    pressure=int(subprocess.check_output(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],text=True))
    return {'availableRAMBytes':available,'pressure':pressure,'freeBytes':shutil.disk_usage(ev).free,'vmStat':vm}
def members(pgid):
    output=subprocess.check_output(['/bin/ps','-axo','pid=,ppid=,pgid=,command='],text=True)
    return [line for line in output.splitlines() if len(line.split(None,3))==4 and int(line.split(None,3)[2])==pgid]
def run(argv,name,deadline):
    start=time.monotonic(); log=ev/name
    with log.open('w') as out:
        p=subprocess.Popen(argv,cwd=src,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
        result['groups'].append(p.pid); save()
        timedout=False
        try: rc=p.wait(timeout=deadline)
        except subprocess.TimeoutExpired:
            timedout=True; os.killpg(p.pid,signal.SIGTERM)
            try: rc=p.wait(timeout=10)
            except subprocess.TimeoutExpired: os.killpg(p.pid,signal.SIGKILL);rc=p.wait(timeout=5)
    remaining=members(p.pid)
    if remaining:
        os.killpg(p.pid,signal.SIGTERM); time.sleep(1)
    after=members(p.pid)
    if after:
        os.killpg(p.pid,signal.SIGKILL); time.sleep(1)
    closure={'pgid':p.pid,'leaderExit':rc,'remainingBefore':remaining,'remainingAfter':members(p.pid)}
    result['commands'].append({'argv':argv,'returncode':rc,'seconds':round(time.monotonic()-start,3),'timedOut':timedout,'log':name,'sha256':digest(log),'closure':closure})
    save()
    assert not closure['remainingAfter'],closure
    assert not timedout,'deadline exceeded'
    return rc,log.read_text(errors='replace')
try:
    verify()
    manager=subprocess.check_output(['/bin/launchctl','managername'],text=True).strip()
    manageruid=subprocess.check_output(['/bin/launchctl','manageruid'],text=True).strip()
    result['bootstrap']={'manager':manager,'managerUID':manageruid,'uid':os.getuid(),'pid':os.getpid()}
    assert manager=='Aqua' and manageruid=='501' and os.getuid()==501
    result['toolchain']=subprocess.check_output(['/usr/bin/swift','--version'],text=True)
    result['xcode']=subprocess.check_output(['/usr/bin/xcodebuild','-version'],text=True)
    assert result['xcode'].strip()=='Xcode 27.0\nBuild version 27A266a'
    result['capacity']=capacity()
    result['budget']={'workRAMBytes':2147483648,'additionalRAMReserveBytes':1073741824,'forecastNewDiskBytes':4294967296,'retainedDiskReserveBytes':4294967296,'jobs':1,'peakRAMMeasured':False,'hardRSSCapEnforced':False}
    assert result['capacity']['pressure']==1 and result['capacity']['availableRAMBytes']>=3221225472 and result['capacity']['freeBytes']>8589934592,result['capacity']
    (ev/'SOURCE-MANIFEST.json').write_bytes((root/'SOURCE-MANIFEST.json').read_bytes())
    common=['--jobs','1','--package-path',str(src/'Packages/NotebookKit'),'--scratch-path',str(ev/'derived'),'--cache-path',str(ev/'packages'),'--disable-automatic-resolution','--skip-update']
    result['phase']='build';save()
    rc,output=run(['/usr/bin/swift','build',*common,'--build-tests'],'BUILD.log',900)
    assert rc==0,'native build failed'
    pins=json.loads((src/'Packages/NotebookKit/Package.resolved').read_text())['pins']
    dependencies=[]
    for p in sorted((ev/'derived'/'checkouts').iterdir()):
        if p.is_dir():
            revision=subprocess.check_output(['/usr/bin/git','-C',str(p),'rev-parse','HEAD'],text=True).strip()
            status=subprocess.check_output(['/usr/bin/git','-C',str(p),'status','--porcelain'],text=True)
            dependencies.append({'name':p.name,'revision':revision,'status':status})
    result['dependencies']=dependencies
    assert {x['revision'] for x in dependencies}=={x['state']['revision'] for x in pins}
    assert not any(x['status'] for x in dependencies)
    verify()
    expected=['NotebookKitTests.RichTableLayoutTests/'+x for x in ['testImportedAsymmetricPaddingUsesTheMeasuredNativeTextFrame','testVerticalAlignmentKeepsHebrewCaretsAndHitTestingInTheDrawnText','testLargeInsetsCannotShrinkTheTextContainerOutsideItsCell','testVerticalArrowUsesThePaddedTargetCell']]
    result['phase']='discovery';save()
    rc,listed=run(['/usr/bin/swift','test',*common,'list','--skip-build'],'DISCOVERY.log',60)
    assert rc==0,'test discovery failed'
    selected=sorted(set(re.findall(r'^(NotebookKitTests\.RichTableLayoutTests/test[^\s]+)$',listed,re.M)))
    result['expected']=sorted(expected);result['discovered']=selected
    assert selected==sorted(expected),selected
    result['phase']='test';save()
    rc,output=run(['/usr/bin/swift','test',*common,'--skip-build','--filter','NotebookKitTests.RichTableLayoutTests'],'TEST.log',180)
    cases={};started={}
    for cls,name,status in re.findall(r"Test Case '-\[([^\s]+) ([^\]]+)\]' (started|passed|failed|skipped)",output):
        key=cls+'/'+name
        (started if status=='started' else cases).setdefault(key,[]).append(status)
    result['caseResults']=cases;result['startedCases']=started
    result['nativeReturncode']=rc
    result['tests']='PASS' if rc==0 and set(cases)==set(expected) and all(cases.get(x)==['passed'] and started.get(x)==['started'] for x in expected) else 'FAIL'
    assert result['tests']=='PASS','four exact native cases did not pass exactly once'
    verify()
    result['outcome']='PASS';result['phase']='complete'
except BaseException as e:
    result['outcome']='FAIL';result['error']=str(e)
    (ev/'EXCEPTION.txt').write_text(traceback.format_exc())
finally:
    result['finishedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    result['capacityAfter']=capacity()
    result['remainingGroups']={str(g):members(g) for g in result['groups']}
    save()
sys.exit(0 if result['outcome']=='PASS' else 1)
