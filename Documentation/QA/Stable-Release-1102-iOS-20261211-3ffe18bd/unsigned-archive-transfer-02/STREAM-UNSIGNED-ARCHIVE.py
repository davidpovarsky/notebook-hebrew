#!/usr/bin/env python3
"""Original bounded two-SSH relay with explicit unsigned-Archive receiver binding."""
import ast,datetime,hashlib,json,os,pathlib,select,shlex,shutil,signal,subprocess,sys,time
here=pathlib.Path(__file__).resolve().parent
plan_path=here/'STREAM-PLAN.json'
ad_path=pathlib.Path(sys.argv[1]);evidence=pathlib.Path(sys.argv[2])
plan=json.loads(plan_path.read_bytes());ad=json.loads(ad_path.read_bytes())
def sha(p):
    h=hashlib.sha256()
    with pathlib.Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
assert ad['rootGranted'] is True and sha(plan_path)==ad['planSHA256']
assert sha(__file__)==ad['controllerSHA256']
assert ad['totalSeconds']==180 and ad['workSeconds']==150
assert ad['ownNewDiskBytes']==ad['receiverBudgetBytes']==plan['receiverBudgetBytes']==268435456 and ad['ownRAMBytes']==268435456
assert ad['osDiskBytes']>=4294967296 and ad['osRAMBytes']>=2147483648
assert ad['peerDiskBytes']>=0 and ad['peerRAMBytes']>=0 and ad['peerGCPBudgetBytes']>=0
assert ad['currentDualHostPeerJoinConfirmed'] is True and ad['noUnreconciledPacketWriter'] is True
now=datetime.datetime.now(datetime.timezone.utc)
assert datetime.datetime.fromisoformat(ad['issuedAtUTC'])<=now<=datetime.datetime.fromisoformat(ad['startByUTC'])
start=time.monotonic();whole_end=min(start+180,start+(datetime.datetime.fromisoformat(ad['latestWholeStopUTC'])-now).total_seconds())
work_end=min(start+150,whole_end-30)
assert work_end>start
assert not evidence.exists() and not evidence.is_symlink()
assert shutil.disk_usage(evidence.parent).free>=98*1024**2+ad['peerGCPBudgetBytes']
for file,key in [('RECEIVER-INIT.py','receiverInitSHA256'),('RECEIVER-VERIFY.py','receiverVerifySHA256'),('PACKET-STREAM-ENDPOINT.py','endpointSHA256')]:
    assert sha(here/file)==plan[key]
packet_result=pathlib.Path(plan['packetResultGCPPath'])
assert sha(packet_result)==plan['packetResultSHA256']
pr=json.loads(packet_result.read_bytes())
assert pr['outcome']=='PASS' and pr['packetSHA256']==plan['packetSHA256'] and pr['packetBytes']==plan['packetBytes']
assert pr['allUnsignedArchiveBytesSymlinksModesExact'] and pr['sourceInventoryBeforeAfterExact']
assert plan['owner']=='/root/apple_notes_sync' and plan['sourceSHA']=='57f8ff693807700e6dc9f177a845c5f1ebc38a91'
B=plan['receiverBindings'];assert isinstance(B,dict) and all(v is not None for v in B.values())
assert B['packetBytes']==plan['packetBytes'] and B['packetSHA256']==plan['packetSHA256']
assert B['sourceSHA']==plan['sourceSHA'] and B['archiveSourcePath']==pr['archivePath']
for key in ('tarMemberCount','archiveMemberCount','archiveEntryCount','archiveRootMode','projectedMac1ReceivingNewBytes'):
    assert B[key]==pr[key]
for name,key in [('ARCHIVE-RESULT.json','archiveResultSHA256'),('ARCHIVE-PHYSICAL-CLOSURE.json','archiveFullSHA256'),('ARCHIVE-FILES.json','archiveFilesSHA256'),('ACTUAL-FIVE-PRODUCTS.json','productReceiptSHA256')]:
    assert B['proofHashes'][name]==pr[key]
assert pr['sourcePacketBudgetBytes']==134217728 and 0<pr['packetBytes']<=134217728
assert B['receiverBudgetBytes']==pr['receiverBudgetBytes']==ad['receiverBudgetBytes']
assert pr['projectedMac1ReceivingNewBytes']<=ad['receiverBudgetBytes']
assert sha(plan['packetFullGCPPath'])==plan['packetFullSHA256']
pf=json.loads(pathlib.Path(plan['packetFullGCPPath']).read_bytes())
assert pf['outcome']=='FULL_PACKAGING_PHYSICAL_RETURN' and pf['resultSHA256']==plan['packetResultSHA256']
evidence.mkdir()
def save(n,d):
    raw=(json.dumps(d,indent=2)+'\n').encode()
    with (evidence/n).open('xb') as f:f.write(raw)
    return hashlib.sha256(raw).hexdigest()
save('ADMISSION.json',ad)
records=[];procs=[];logfiles=[]
def remaining(cap,margin=0):
    n=min(cap,work_end-time.monotonic()-margin)
    if n<=0:raise TimeoutError('No positive original150-second work allowance')
    return n
def ssh(host,code):
    return ['sudo','-n','-u','ubuntu','ssh','-oBatchMode=yes','-oStrictHostKeyChecking=yes','-oConnectTimeout=8',host,'/usr/bin/python3 -c '+shlex.quote(code)]
def timed_remote(code,role):
    deadline=time.time()+remaining(150)
    prefix="import os,sys,time,signal,json\nif os.getpgrp()!=os.getpid():os.setsid()\ndef _expired(*a):raise TimeoutError('Original receiver deadline')\nsignal.signal(signal.SIGALRM,_expired)\nsignal.setitimer(signal.ITIMER_REAL,max(.01,"+repr(deadline)+"-time.time()))\nprint(json.dumps({'phase':'ORIGINAL_RECEIVER_PROCESS','role':"+repr(role)+",'pid':os.getpid(),'pgid':os.getpgrp()}),file=sys.stderr,flush=True)\n"
    return prefix+'AD='+repr(ad)+'\nB='+repr(B)+'\n'+code
def run_meta(code,label,cap):
    limit=remaining(cap)
    p=subprocess.Popen(ssh('scaleway-mac',timed_remote(code,label)),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    procs.append(p);records.append({'label':label,'pid':p.pid,'pgid':p.pid})
    timed_out=False
    try:o,e=p.communicate(timeout=limit)
    except subprocess.TimeoutExpired:
        timed_out=True
        if p.poll() is None:os.killpg(p.pid,signal.SIGTERM)
        try:o,e=p.communicate(timeout=min(3,max(.1,whole_end-time.monotonic())))
        except subprocess.TimeoutExpired:
            if p.poll() is None:os.killpg(p.pid,signal.SIGKILL)
            o,e=p.communicate(timeout=min(3,max(.1,whole_end-time.monotonic())))
    (evidence/(label+'.stdout')).write_text(o);(evidence/(label+'.stderr')).write_text(e)
    if timed_out:raise TimeoutError(label+' exceeded its bounded allowance; reconcile remote state')
    assert p.returncode==0,(label,p.returncode,e[-2000:])
    return json.loads(o)
def endpoint(role):
    p={'role':role,'hostname':plan['sourceHostname'] if role=='send' else plan['targetHostname'],
       'path':plan['sourcePacketPath'] if role=='send' else plan['targetPacketPath'],
       'bytes':plan['packetBytes'],'sha256':plan['packetSHA256'],
       'workDeadlineEpoch':time.time()+remaining(150)}
    code=(here/'PACKET-STREAM-ENDPOINT.py').read_text().replace('P=ROOT_FILL_PARAMS','P='+repr(p))
    assert 'ROOT_FILL_' not in code
    return code
result={'outcome':'FAILED_OR_UNCERTAIN','startedAtUTC':now.isoformat(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'sourceSHA':plan['sourceSHA'],'packetSHA256':plan['packetSHA256'],'packetBytes':plan['packetBytes'],'commands':records,'archiveResidentOnGCP':False,'automaticRetry':False,'appLaunches':0,'physicalClosure':'PENDING_ALL_HOSTS'}
send_count=0;read_count=0
try:
    result['remoteAdmission']=run_meta((here/'RECEIVER-INIT.py').read_text(),'remote-init',20)
    assert remaining(85)>0
    er=(evidence/'receiver.stderr').open('wb');logfiles.append(er)
    recv=subprocess.Popen(ssh('scaleway-mac',endpoint('receive')),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=er,start_new_session=True)
    procs.append(recv);records.append({'label':'binary-receiver','pid':recv.pid,'pgid':recv.pid})
    recv_log=(evidence/'receiver.stdout').open('wb');logfiles.append(recv_log)
    pending=b'';ready=False
    while not ready:
        rd,_,_=select.select([recv.stdout.fileno()],[],[],min(1,remaining(150)))
        if not rd:
            assert recv.poll() is None,'Receiver ended before readiness'
            continue
        b=os.read(recv.stdout.fileno(),65536);assert b
        recv_log.write(b);recv_log.flush();pending+=b;assert len(pending)<=65536
        while b'\n' in pending:
            line,pending=pending.split(b'\n',1)
            msg=json.loads(line)
            if msg.get('phase')=='READY_FOR_EXACT_PACKET':
                assert msg['bytes']==plan['packetBytes'];ready=True
    es=(evidence/'sender.stderr').open('wb');logfiles.append(es)
    src=subprocess.Popen(ssh('scaleway-mac-2',endpoint('send')),stdout=subprocess.PIPE,stderr=es,start_new_session=True)
    procs.append(src);records.append({'label':'binary-source','pid':src.pid,'pgid':src.pid})
    save('ENTRY.json',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'commands':records,'packetBytes':plan['packetBytes'],'wholeDeadlineUTC':ad['latestWholeStopUTC']})
    print(json.dumps({'status':'STREAM_ENTERED','senderSSH':src.pid,'receiverSSH':recv.pid,'controllerPID':os.getpid(),'packetBytes':plan['packetBytes']}),flush=True)
    os.set_blocking(src.stdout.fileno(),False);os.set_blocking(recv.stdin.fileno(),False)
    buf=bytearray();eof=False;wire=hashlib.sha256()
    while not eof or buf:
        remaining(150)
        assert shutil.disk_usage(evidence.parent).free>=96*1024**2+ad['peerGCPBudgetBytes']
        assert (evidence/'sender.stderr').stat().st_size<=131072 and (evidence/'receiver.stderr').stat().st_size<=131072
        reads=[src.stdout.fileno()] if not eof and len(buf)<1048576 else []
        writes=[recv.stdin.fileno()] if buf else []
        rr,ww,_=select.select(reads,writes,[],min(1,remaining(150)))
        if rr:
            b=os.read(src.stdout.fileno(),min(65536,1048576-len(buf)))
            if not b:eof=True
            else:
                read_count+=len(b);assert read_count<=plan['packetBytes']
                buf.extend(b)
        if ww:
            n=os.write(recv.stdin.fileno(),buf);wire.update(buf[:n]);del buf[:n];send_count+=n
        assert recv.poll() is None or recv.returncode==0,'Receiver ended unsuccessfully'
    assert read_count==send_count==plan['packetBytes'] and wire.hexdigest()==plan['packetSHA256']
    recv.stdin.close()
    for p in [src,recv]:
        p.wait(timeout=remaining(150))
        assert p.returncode==0,('Stream endpoint exit',p.pid,p.returncode)
    # Bounded final drain; terminal SSH is not proof that inherited writers closed.
    while True:
        rr,_,_=select.select([recv.stdout.fileno()],[],[],min(1,remaining(150)))
        if not rr:continue
        b=os.read(recv.stdout.fileno(),65536)
        if not b:break
        recv_log.write(b);recv_log.flush()
    recv_log.flush()
    rows=[json.loads(x)for x in (evidence/'receiver.stdout').read_bytes().splitlines() if x.strip()]
    final=[x for x in rows if x.get('phase')=='PACKET_RECEIVED']
    assert len(final)==1 and final[0]['outcome']=='PASS' and final[0]['bytes']==plan['packetBytes'] and final[0]['sha256']==plan['packetSHA256']
    result['verification']=run_meta((here/'RECEIVER-VERIFY.py').read_text(),'remote-verify',85)
    assert result['verification']['status']=='TRANSFER_VERIFIED'
    result.update(outcome='TRANSFER_VERIFIED',readBytes=read_count,sentBytes=send_count,wireSHA256=wire.hexdigest())
except BaseException as exc:
    result.update(error=type(exc).__name__+': '+str(exc),readBytes=read_count,sentBytes=send_count,remoteStateRequiresReconciliation=True)
    for p in procs:
        if p.poll() is not None:continue
        for sig,wait in [(signal.SIGTERM,3),(signal.SIGKILL,3)]:
            if p.poll() is not None:break
            try:os.killpg(p.pid,sig)
            except ProcessLookupError:pass
            try:p.wait(timeout=min(wait,max(.1,whole_end-time.monotonic())))
            except subprocess.TimeoutExpired:pass
finally:
    for f in logfiles:f.close()
    result.update(endedAtUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsedSeconds=time.monotonic()-start,localExitCodes=[{'pid':p.pid,'exit':p.poll()}for p in procs],freeGCPBytes=shutil.disk_usage(evidence.parent).free)
    rh=save('RESULT.json',result)
    print(json.dumps({'outcome':result['outcome'],'resultPath':str(evidence/'RESULT.json'),'resultSHA256':rh,'sentBytes':send_count,'allHostPhysicalRequired':True}),flush=True)
sys.exit(0 if result['outcome']=='TRANSFER_VERIFIED' else 1)
