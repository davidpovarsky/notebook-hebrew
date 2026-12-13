#!/usr/bin/env python3
"""One original QA86 outbox Create/readback/ACK invocation; no automatic retry."""
import datetime
import hashlib
import json
import os
import pathlib
import re
import signal
import socket
import stat
import plistlib
import subprocess
import time
import fcntl
import traceback

BASE = pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
PREP = BASE / 'notes-evidence/qa-s07-outbound-dc2c86-run01'
EVIDENCE = PREP
NAME = 'Notebook-QA-edd324e7-S07-DC2C-outbound-v1'
UUID = '241817C7-606E-405A-A9FE-6C273E9E14FB'
SIGNED_SHA = '28544fd8480b318b0b154de29c58075663fae223f5606e0bac59eeff078d14e6'
SOURCE_SHA = 'a1e24c2c3ad219aedb8a44db76f056b51fb63b4dd63f6c89cdb83f4fa58b33b1'
COMPILER_SOURCE = '174bddee87313445c3ce16e2e27af696bbe118f5'
COMPILER_BINARY = 'a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7'
PHASE = 'qa-s07-outbound-dc2c86-run01'
SECONDS = 60
ENVELOPE_SECONDS = 120
ACTIVE_SECONDS = 80
DISK_CAP = 128 * 1024 * 1024
RSS_CAP = 1024 * 1024 * 1024
OUTPUT_CAP = 512 * 1024
PRE = ['/bin/launchctl', 'asuser', '501', '/usr/bin/sudo', '-n', '-u', 'm1']
SCOPE_JXA = "var app=Application('Notes'); var fid='x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICFolder/p41'; var prefix='x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICNote/'; var wanted={'p43':'NBQ edd324e7 01 English table','p45':'NBQ edd324e7 02 עברית ותמונה','p46':'NBQ edd324e7 03 PDF'}; var f=app.folders.byId(fid); var folderName=f.name(); if(folderName!=='Notebook Synthetic QA edd324e7-2d29-453a-8f02-740d0aff92e7')throw Error('Exact source folder mismatch'); var ids=f.notes.id(); if(ids.length<3||ids.length>4)throw Error('Unexpected source folder count'); var rows=[]; Object.keys(wanted).forEach(function(k){var nid=prefix+k;if(ids.indexOf(nid)<0)throw Error('Known source note absent');var title=f.notes.byId(nid).name();if(title!==wanted[k])throw Error('Source title changed');rows.push({id:nid,title:title});}); var candidates=app.notes.whose({name:{_contains:\"NBQ S07 edd324e7 20261211 copy 01\"}})(); if(candidates.length>20)throw Error('Candidate metadata bound exceeded'); var matches=candidates.map(function(n){return {id:n.id(),title:n.name()};}); JSON.stringify({folderID:fid,folderName:folderName,wholeFolderCount:ids.length,folderNoteIDs:ids,notes:rows,candidatePredicate:{field:'Name',operation:'contains',value:\"NBQ S07 edd324e7 20261211 copy 01\"},candidateCount:matches.length,candidates:matches,bodyReads:0,mutations:0});"
native_deadline = None
envelope_deadline = None


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, value):
    path = EVIDENCE / name
    with path.open('x') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
        handle.flush()
        os.fsync(handle.fileno())
    os.chown(path, 501, 20)
    return {'path': str(path), 'sha256': digest(path)}


def signal_owned_group(pgid, sig):
    try:
        os.killpg(pgid, sig)
        return True
    except ProcessLookupError:
        return False


def call(argv, seconds=3):
    limits = [limit for limit in (native_deadline, envelope_deadline) if limit is not None]
    budget = min([seconds] + [max(0, limit-time.monotonic()-1.25) for limit in limits])
    if budget <= 0:
        return {'pid': None, 'exitCode': None, 'timedOut': False,
                'notLaunched': 'remaining deadline budget', 'stdout': '', 'stderr': ''}
    process = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=budget)
    except subprocess.TimeoutExpired:
        timed_out = True
        signal_owned_group(process.pid, signal.SIGTERM)
        try:
            stdout, stderr = process.communicate(timeout=.5)
        except subprocess.TimeoutExpired:
            signal_owned_group(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate(timeout=.5)
    return {'pid': process.pid, 'exitCode': process.returncode, 'timedOut': timed_out,
            'stdout': stdout, 'stderr': stderr}


class NativeObservationDeadline(Exception):
    pass


def checked(argv, seconds=3):
    result = call(argv, seconds)
    if native_deadline is not None and result.get('notLaunched') == 'remaining deadline budget':
        raise NativeObservationDeadline('No observer subprocess started inside its existing 1.25s closure margin')
    assert result['exitCode'] == 0 and not result['timedOut'], result
    return result['stdout']


def processes():
    text = checked(['/bin/ps', '-axo', 'pid=,ppid=,pgid=,rss=,lstart=,args='])
    rows = []
    for line in text.splitlines():
        fields = line.strip().split(None, 9)
        if len(fields) != 10:
            continue
        rows.append({'pid': int(fields[0]), 'ppid': int(fields[1]),
                     'pgid': int(fields[2]), 'rssKiB': int(fields[3]),
                     'started': ' '.join(fields[4:9]), 'args': fields[9]})
    return rows


def native_run(row):
    return '/usr/bin/shortcuts run ' in row['args'] or 'BackgroundShortcutRunner' in row['args']


def scope():
    return json.loads(checked(PRE + ['/usr/bin/osascript', '-l', 'JavaScript', '-e', SCOPE_JXA], 8))


APP = pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02/restored/Notebook.app')
BID = 'com.davidpovarsky.NotebookHebrew.QA.d2f85ca0'
SCOPE_ID = 'edd324e7-2d29-453a-8f02-740d0aff92e7'
LEDGER = pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync') / SCOPE_ID
MANAGED = pathlib.Path('/Users/m1/Library/Application Support') / BID / 'Imported Notes'
DISCOVERY = BASE / 'notes-evidence/qa-version02-discovery-04'
PRODUCT = 'f0b1de974750e5430bdfc747a3568e60aaba4f57'
PRIOR = BASE / 'notes-evidence/qa-s07-outbound-dc2c86-import01'
ARTIFACT = BASE / 'notes-evidence/qa-s07-outbound-dc2c86-preparation'
PRIVATE = BASE / 'library'
OPERATION_ID = 'DC2C004F-400B-4F56-B00C-E2EE4DB4FCD5'
TITLE = "NBQ S07 edd324e7 20261211 copy 01"
MARKDOWN = "Notebook S07 outgoing copy.\nשלום ממחברת Notebook.\nQA S07 edd324e7 20261211 UI copy 01.\n"
MARKER = '[notebook-sync:' + OPERATION_ID + ']'
SESSION_SHA = '2f26bb91194b217f56b724f1a2e67fd5c9f863fbba8cae133a713605f9988067'
STATE_SHA = 'e9a7b5276efdaa8f57b5c6b3c27df5c74584368b73247ff86634313dd06ef302'

def running():
    code = "ObjC.import('AppKit');var xs=$.NSRunningApplication.runningApplicationsWithBundleIdentifier($("+json.dumps(BID)+"));var a=[];for(var i=0;i<Number(xs.count);i++){var x=xs.objectAtIndex(i);a.push({pid:Number(x.processIdentifier),bundle:ObjC.unwrap(x.bundleIdentifier),path:ObjC.unwrap(x.bundleURL.path)});}JSON.stringify(a);"
    return json.loads(checked(PRE + ['/usr/bin/osascript','-l','JavaScript','-e',code], 4))

def config():
    pref = plistlib.loads(checked(PRE + ['/usr/bin/defaults','export',BID,'-'],4).encode())
    assert type(pref['AppleNotesSync.configuration.v1']) is bytes
    value = json.loads(pref['AppleNotesSync.configuration.v1'])
    assert value['identifier'] == SCOPE_ID and value['automatically'] is False
    assert pref['AppleNotesSync.direction.v2'] == 'both'
    assert type(pref['AppleNotesSync.batchSize.v2']) is int and pref['AppleNotesSync.batchSize.v2'] == 1
    return {'configuration':value,'direction':'both','batchSize':1}

def state_sizes():
    out = {}
    for key,root in [('evidence',EVIDENCE),('ledger',LEDGER),('managed',MANAGED),('private',PRIVATE)]:
        total = 0; count = 0
        if root.exists():
            assert not root.is_symlink()
            for path in root.rglob('*'):
                assert not path.is_symlink(),str(path)
                if path.is_file():
                    try:
                        size = path.stat().st_size
                    except FileNotFoundError:
                        continue  # Product atomic replacement raced this resource-only observation.
                    count += 1; total += size
                    assert count <= 10000 and total <= DISK_CAP,str(root)
        out[key] = {'bytes':total,'files':count,'exists':root.exists()}
    return out

def file_inventory(root):
    assert root.is_dir() and not root.is_symlink() and root.stat().st_uid == 501
    assert all(not p.is_symlink() for p in root.parents)
    rows = []
    for path in sorted(root.rglob('*')):
        assert not path.is_symlink()
        if path.is_file():
            assert path.stat().st_size <= DISK_CAP
            rows.append({'name':str(path.relative_to(root)),'bytes':path.stat().st_size,'sha256':digest(path)})
            assert len(rows) <= 10000
    return rows

def require_sealed_prior_state():
    assert digest(ARTIFACT/'POST-QUEUE-BASELINE.json') == '22b9ec7ac6cc1d078c20f8404b9213636dc0963911dc227d50099a2fa37b00c8'
    baseline = json.loads((ARTIFACT/'POST-QUEUE-BASELINE.json').read_text())['samples'][-1]['value']
    assert digest(PRIOR/'LOCKED-QUEUE-PRESERVATION.json') == 'ccc7df6ecf41ada3bb63a46c6e17b558174d148e472a79f3b00dbfe0dff0c9f6'
    for root in [LEDGER, MANAGED, MANAGED/'Apple Notes', PRIVATE]:
        assert root.is_dir() and not root.is_symlink() and root.stat().st_uid == 501
        assert all(not ancestor.is_symlink() for ancestor in root.parents)
    assert config() == baseline['configuration']
    descriptor = os.open(str(LEDGER/'sync.lock'), os.O_RDONLY | os.O_NOFOLLOW)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        inode = os.fstat(descriptor)
        gate = json.loads((PRIOR/'IMPORT-QUALIFIED.json').read_text())
        assert [inode.st_dev,inode.st_ino] == gate['sameSessionBytesUnchanged']['existingLockDevInode']
        for name in ['session-v2.json','state.json']:
            assert not (LEDGER/name).is_symlink() and (LEDGER/name).stat().st_size <= 65536
        raw = (LEDGER/'session-v2.json').read_bytes()
        state_raw = (LEDGER/'state.json').read_bytes()
        assert hashlib.sha256(raw).hexdigest() == SESSION_SHA
        assert hashlib.sha256(state_raw).hexdigest() == STATE_SHA
        session = json.loads(raw); state = json.loads(state_raw)
        assert state == baseline['state']
        assert session['sessionID'] == '6D04AF39-6A25-4729-A2F5-E22210403E3D'
        assert session['leaseEpoch'] == 13 and session['status'] == 'completed' and session['batchNumber'] == 8
        assert session.get('claim') is None and len(session['committed']) == len(session['receipts']) == 3
        operation = {'id':OPERATION_ID,'kind':'create','title':TITLE,'markdown':MARKDOWN}
        assert state['outbox'] == [operation] and state['unclaimedOutboxIDs'] == [OPERATION_ID]
        assert state['acknowledged'] == [] and 'outboxLeaseIDs' not in state and 'outboxClaimGeneration' not in state
        assert 'withdrawnOutboxIDs' not in state
        with os.scandir(LEDGER) as entries: assert sorted(x.name for x in entries) == ['session-v2.json','state.json','sync.lock']
        with os.scandir(MANAGED) as entries: assert sorted(x.name for x in entries) == ['Apple Notes']
        inventory = file_inventory(MANAGED/'Apple Notes')
        private = file_inventory(PRIVATE)
        assert inventory == sorted(baseline['managedFiles'],key=lambda x:x['name']) and len(inventory) == 8
        assert private == baseline['localFiles'] == [{'name':'Inbox/'+TITLE+'.md','bytes':97,'sha256':'3aad06cc98b60c777ba25f34d6a5f8a49da33e6ba289ffcea4c389fe9d5072f2'}]
        assert (PRIVATE/private[0]['name']).read_bytes() == MARKDOWN.encode()
        record = {**operation,'sourceNoteID':'','marker':MARKER}
        pending = json.dumps([record],sort_keys=True,separators=(',',':'),ensure_ascii=False)
        assert len(pending.encode()) == 303 and hashlib.sha256(pending.encode()).hexdigest() == 'e80f7afa99e3985e55823437190dc76c839a8db6da4530fe91833ad0ecb7d9ee'
        return {'sha256':SESSION_SHA,'stateSHA256':STATE_SHA,'sessionID':session['sessionID'],
                'session':session,'state':state,'configuration':baseline['configuration'],
                'operationID':OPERATION_ID,'operation':operation,'marker':MARKER,'expectedPendingReturn':pending,
                'existingLockDevInode':[inode.st_dev,inode.st_ino],
                'preservedFiles':inventory,'privateFiles':private,'noCreateOrProductWriteByPreflight':True}
    finally:
        os.close(descriptor)

def protected_source_unchanged(before, after):
    if not isinstance(after,dict):return False
    if any(before[k] != after[k] for k in ['folderID','folderName','notes','candidatePredicate']):return False
    old = set(before['folderNoteIDs']); current = set(after['folderNoteIDs'])
    created = {x['id'] for x in after['candidates']}
    return old.issubset(current) and len(created) <= 1 and current-old <= created and len(current) == after['wholeFolderCount']


def snapshot_owned_state():
    rows = []
    for key,root in [('ledger',LEDGER),('managed',MANAGED),('private',PRIVATE)]:
        if not root.exists():
            rows.append({'root':key,'exists':False});continue
        for path in sorted(root.rglob('*')):
            assert not path.is_symlink()
            if path.is_file():
                size = path.stat().st_size
                assert size <= DISK_CAP
                row = {'root':key,'relative':str(path.relative_to(root)),'bytes':size,'sha256':digest(path)}
                if key == 'ledger' and path.suffix == '.json' and size <= 1024*1024:
                    row['json'] = json.loads(path.read_text())
                rows.append(row)
                assert len(rows) <= 10000
    return {'atUTC':now(),'readOnly':True,'rows':rows,
            'acceptance':'Requires independent physical closure, stable locked readback and exact output/receipt reconciliation; no reset or replay.'}

def main():
    global envelope_deadline,native_deadline
    start = time.monotonic();envelope_deadline = start+ENVELOPE_SECONDS
    active_end = start+ACTIVE_SECONDS
    assert socket.gethostname() == '109bcd84-6a7a-475f-9c53-0cf427912d04' and os.getuid()==0
    assert EVIDENCE.is_dir() and not EVIDENCE.is_symlink()
    assert EVIDENCE.stat().st_uid==501 and EVIDENCE.stat().st_mode & stat.S_IWUSR
    admission=json.loads((EVIDENCE/'PHASE-ADMISSION.json').read_text())
    assert admission['phase']==PHASE and admission['authorizedByRoot'] is True
    assert admission['rootConversation']=='conv-3ffe18bd91cf4ed6903e9176b701739a'
    assert admission['maxSeconds']==SECONDS and admission['maxActiveSeconds']==ACTIVE_SECONDS
    assert admission['maxEnvelopeSeconds']==ENVELOPE_SECONDS
    assert admission['ownMaxNewDiskBytes']==DISK_CAP and admission['ownMaxRSSBytes']==RSS_CAP
    assert admission['nativeUUID']==UUID and admission['signedSHA256']==SIGNED_SHA
    assert admission['exclusiveNativeRunCustody'] is True
    assert admission['appSourceSHA']==PRODUCT
    assert digest(pathlib.Path(__file__))==admission['runnerSHA256']
    assert digest(EVIDENCE/'PLAN-02.json')==admission['planSHA256']
    assert digest(EVIDENCE/'CONSENT-DRIVER.py')==admission['promptDriverSHA256']
    assert admission['maximumStandardAllowActions']==11
    assert digest(PRIOR/'PHYSICAL-CLOSURE.json')==admission['priorPhysicalClosureSHA256']=='8e45b6376548853c8d97ef641fea98cb2ce14233c9660e16a3eda6e2e0c2977a'
    assert digest(PRIOR/'LOCKED-QUEUE-PRESERVATION.json')==admission['priorReconciliationSHA256']=='ccc7df6ecf41ada3bb63a46c6e17b558174d148e472a79f3b00dbfe0dff0c9f6'
    assert admission['priorSessionSHA256']==SESSION_SHA and admission['priorStateSHA256']==STATE_SHA
    assert admission['operationID']==OPERATION_ID and admission['maxClaimInvocations']==admission['maxWorkflowInvocations']==admission['maxNativeCreate']==1
    assert admission['maxAppend']==admission['maxRetries']==0
    assert digest(PRIOR/'CURRENT-NATIVE-GRAPH.json')==admission['currentNativeGraphSHA256']=='651b00e4a7222870f5f0748d371499f0e019a6faaee632add72e3d11e9c60267'

    age=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(admission['atUTC'])).total_seconds()
    assert 0<=age<=120,age
    for name in ['APP-LAUNCH-INTENT.json','ONE-RUN-INTENT.json','RUN-PROCESS.json','RUN-RESULT.json',
                 'CLI-OUTPUT.txt','CLI-OUTPUT-RETAINED.txt','RUN-STDOUT.txt','RUN-STDERR.txt']:
        assert not (EVIDENCE/name).exists(),name
    assert digest(ARTIFACT/(NAME+'.shortcut'))==SIGNED_SHA
    assert digest(ARTIFACT/(NAME+'.cherri'))==SOURCE_SHA
    assert digest(ARTIFACT/(NAME+'.unsigned.shortcut'))=='2647e4d1f045dfbcc5a9243f313d397a0355f07947f1f9be7ce4975cb6da9069'
    gate=json.loads((DISCOVERY/'DISCOVERY-DONE.json').read_text())
    assert digest(DISCOVERY/'DISCOVERY-DONE.json')=='3cd2a7d294993c03dd1ccc2b7c02254add980f6c007961643e77d335cf551270'
    assert gate['actualEnumCaseCount']==14 and gate['nativeShortcut']=={'id':'F6041994-99B3-4FC9-BFDA-F5500C6CB23A','name':'Notebook QA edd324e7 scoped manual v2','actionCount':175}
    assert digest(DISCOVERY/'PHYSICAL-CLOSURE.json')=='0f27fc790d61e7cc5568ec1a3e1591ef97888e90fea74caae325021b1129f5a6'
    # Preserve original14-case discovery; separately bind the actual imported QA86 graph and full handback.
    import_gate=PRIOR
    assert digest(import_gate/'IMPORT-QUALIFIED.json')=='71b7404a897eea4bfaa3b544fc6046069a270db856a848f9e382e545693d8265'
    imported=json.loads((import_gate/'IMPORT-QUALIFIED.json').read_text())
    assert imported['current86ActionsQualified'] is True and imported['syncInvocation']=='NOT_RUN'
    assert imported['nativeShortcut']=={'id':UUID,'name':NAME,'actionCount':86} and imported['signedSHA256']==SIGNED_SHA
    assert digest(import_gate/'CURRENT-GRAPH-COMPARISON.json')=='51be7169dddbefa0e7d1362522e0c723747a985e2ce5b390cb05086e24be6681'
    info=plistlib.loads((APP/'Contents/Info.plist').read_bytes())
    assert info['CFBundleIdentifier']==BID and info['CFBundleVersion']=='2026121001'
    assert digest(APP/'Contents/MacOS/Notebook')=='e57534a6e9a1fd75fcddb80a08e1ea28781008698ece1322451d5148a0a0eb4b'
    frameworks=[p for p in (APP/'Contents/Frameworks/NotebookKit.framework').rglob('NotebookKit') if p.is_file() and not p.is_symlink()]
    assert len(frameworks)==1 and digest(frameworks[0])=='87ffc1558a8b604d3f53ebb6c2abb31dc870fc95dc5c5d0522357da9ead99ead'
    assert digest(APP/'Contents/Resources/Metadata.appintents/extract.actionsdata')=='a6b3fcd2023a5c2bf67a8cae7315ccfbb92887c8452e073b0f58f5a7c05d4c80'
    assert call(['/usr/bin/codesign','--verify','--deep','--strict',str(APP)],8)['exitCode']==0
    signature=call(['/usr/bin/codesign','-dvv',str(APP)],3)
    assert signature['exitCode']==0 and 'TeamIdentifier=NA6HPWARQ2' in signature['stderr']
    before_config=config();cfg=before_config['configuration']
    assert cfg.get('destinationBookmark') is None and cfg.get('managedDestinationName') == 'Apple Notes'
    assert before_config==json.loads((PRIOR/'LOCKED-QUEUE-PRESERVATION.json').read_text())['samples'][-1]['configuration']
    assert cfg.get('enabled') is not False
    require_sealed_prior_state()
    assert not running()
    native = json.loads(checked(PRE+['/usr/bin/osascript','-l','JavaScript','-e',
        "var a=Application('Shortcuts Events').shortcuts.whose({name:{_equals:"+json.dumps(NAME)+"}})();JSON.stringify(a.map(function(s){return {id:s.id(),name:s.name(),actionCount:s.actionCount()};}));"],4))
    assert native==[{'id':UUID,'name':NAME,'actionCount':86}],native
    privacy=json.loads(checked(PRE+['/usr/bin/osascript','-l','JavaScript','-e',
        "ObjC.import('CoreGraphics');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionOnScreenOnly,$.kCGNullWindowID)));JSON.stringify(a.filter(function(w){return String(w.kCGWindowOwnerName||'').indexOf('Shortcut')>=0&&String(w.kCGWindowName||'')==='Privacy';}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),name:w.kCGWindowName,bounds:w.kCGWindowBounds};}));"],3))
    save('PRE-NATIVE-PRIVACY-BASELINE.json',{'atUTC':now(),'phase':PHASE,'nativeUUID':UUID,
        'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'admissionSHA256':digest(EVIDENCE/'PHASE-ADMISSION.json'),
        'privacyWindows':privacy,'noPreexistingPrivacy':not privacy})
    assert not privacy,'Native0: pre-existing Privacy dialog must not receive input'
    baseline=processes();assert not [row for row in baseline if native_run(row)]
    before_scope=scope()
    assert before_scope['candidateCount']==0 and before_scope['candidates']==[], 'Native0: same Name-contains query already has a candidate'
    assert before_scope['wholeFolderCount']==3 and set(before_scope['folderNoteIDs'])=={x['id'] for x in before_scope['notes']}
    pressure=int(checked(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
    disk=int(checked(['/bin/df','-k','/System/Volumes/Data']).splitlines()[-1].split()[3])*1024
    memory=checked(['/usr/bin/memory_pressure','-Q'])
    percent=int(re.search(r'free percentage:\s*(\d+)%',memory).group(1))
    physical=int(checked(['/usr/sbin/sysctl','-n','hw.memsize']))
    save('FRESH-ADMISSION-SCOPE.json',{'atUTC':now(),'configuration':before_config,'sourceScope':before_scope,
        'nativeShortcut':native,'pressure':pressure,'freeDiskBytes':disk,'estimatedFreeRAMBytes':physical*percent//100,
        'sealedPriorState':require_sealed_prior_state(),'priorReconciliationSHA256':admission['priorReconciliationSHA256'],'admission':admission})
    assert pressure==1
    assert disk>=admission['osDiskReserveBytes']+admission['peerFutureNewDiskBytes']+DISK_CAP
    assert physical*percent//100>=admission['osRAMReserveBytes']+admission['peerFutureRAMBytes']+RSS_CAP
    assert active_end-time.monotonic()>=SECONDS+3,'Preflight did not leave native60 plus app-open budget'
    app_pid=None;process=None;reason=None;error=None;samples=[];helpers={};dispatched=False;app_close={}
    argv=PRE+['/usr/bin/shortcuts','run',NAME,'--output-path',str(EVIDENCE/'CLI-OUTPUT.txt'),'--output-type','public.plain-text']
    try:
        open_argv=PRE+['/usr/bin/open','-n',str(APP),'--args','-NotebookLibrary',str(BASE/'library'),'-NotebookDemo','NO','-NotebookDemoExport','NO']
        save('APP-LAUNCH-INTENT.json',{'atUTC':now(),'argv':open_argv,'maximumLaunches':1,'controllerPID':os.getpid(),'controllerPGID':os.getpgrp()})
        opened=call(open_argv,4);save('APP-LAUNCH-RESULT.json',opened);assert opened['exitCode']==0,opened
        apps=[]
        for _ in range(5):
            apps=running()
            if apps:break
            time.sleep(.15)
        assert len(apps)==1 and apps[0]['path']==str(APP),apps
        app_pid=apps[0]['pid']
        save('APP-PROCESS.json',{'atUTC':now(),'appPID':app_pid,'appPath':str(APP),'actual':apps[0]})
        assert active_end-time.monotonic()>=SECONDS,'App entry did not leave original native60 window'
        # Recheck the in-process app's preference domain after its normal launch.
        assert config()==before_config
        require_sealed_prior_state()
        save('ONE-RUN-INTENT.json',{'atUTC':now(),'argv':argv,'nativeUUID':UUID,'maximumInvocations':1,
            'maxClaimInvocations':1,'maxNativeCreate':1,'maxAppend':0,'maxRetries':0,'operationID':OPERATION_ID,
            'nativeSeconds':SECONDS,'activeWorkSeconds':ACTIVE_SECONDS,'wholeSeconds':ENVELOPE_SECONDS,
            'sourceScope':before_scope,'appPID':app_pid,'expectedWrites':'Original QA pendingChanges claims only DC2C; one native Notes Create from exact title/full97B/marker; original returned-note Body is read once and must contain full97B plus complete marker before original ACK53. Existing completed incoming session, eight managed files and97B source stay unchanged. Any uncertain result retains actual note/claim without automatic retry or recovery.',
            'nativeNotesCreateAuthorized':True,'noProductionWorkflow':True,'noAutomaticRetry':True})
        with (EVIDENCE/'RUN-STDOUT.txt').open('xb') as stdout,(EVIDENCE/'RUN-STDERR.txt').open('xb') as stderr:
            native_started=time.monotonic()
            assert native_started+SECONDS<=active_end,'Native0: complete unchanged60s no longer fits original80s active window'
            native_deadline=native_started+SECONDS
            process=subprocess.Popen(argv,stdout=stdout,stderr=stderr,start_new_session=True);dispatched=True
            save('RUN-PROCESS.json',{'atUTC':now(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),
                'cliPID':process.pid,'cliPGID':process.pid,'appPID':app_pid,'argv':argv,
                'nativeDeadlineUTC':(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=max(0,native_deadline-time.monotonic()))).isoformat(),
                'wholeDeadlineUTC':(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=max(0,envelope_deadline-time.monotonic()))).isoformat()})
            while process.poll() is None:
                if time.monotonic()>=native_deadline:reason='TIMEOUT_UNCERTAIN';break
                rows=processes()
                relevant=[r for r in rows if r['pid'] in [os.getpid(),app_pid] or r['pgid']==process.pid or 'BackgroundShortcutRunner' in r['args']]
                for row in relevant:helpers[(row['pid'],row['started'])]=row
                rss=sum(r['rssKiB'] for r in relevant)*1024
                pressure=int(checked(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
                sizes=state_sizes();growth=sum(x['bytes'] for x in sizes.values())
                output=EVIDENCE/'CLI-OUTPUT.txt';output_size=output.stat().st_size if output.exists() else 0
                samples.append({'atUTC':now(),'rssBytes':rss,'pressure':pressure,'ownedBytes':growth,'stateSizes':sizes,'outputBytes':output_size,'processes':relevant})
                if pressure>=4:reason='CRITICAL_PRESSURE_UNCERTAIN';break
                if rss>RSS_CAP or growth>DISK_CAP or output_size>OUTPUT_CAP:reason='RESOURCE_CAP_UNCERTAIN';break
                if any((EVIDENCE/n).stat().st_size>65536 for n in ['RUN-STDOUT.txt','RUN-STDERR.txt']):reason='LOG_CAP_UNCERTAIN';break
                time.sleep(min(.5,max(0,native_deadline-time.monotonic())))
    except NativeObservationDeadline as ex:
        boundary={'atUTC':now(),'reason':str(ex),'remainingNativeSeconds':max(0,native_deadline-time.monotonic()),
                  'noObserverChildLaunched':True,'originalNativeSeconds':SECONDS,'deadlineUnchanged':True}
        if process is not None and process.poll() is None:
            try:process.wait(timeout=max(0,native_deadline-time.monotonic()))
            except subprocess.TimeoutExpired:reason='TIMEOUT_UNCERTAIN'
        boundary['atNativeBoundaryUTC']=now()
        boundary['nativeExitCode']=process.poll() if process is not None else None
        save('MONITOR-DEADLINE-BOUNDARY.json',boundary)
    except Exception as ex:
        error=repr(ex);reason='OBSERVER_OR_ENTRY_ERROR_UNCERTAIN' if dispatched else 'PRE_NATIVE_ENTRY_FAILED'
        save('CONTROLLER-ERROR-TRACEBACK.json',{'atUTC':now(),'error':repr(ex),'traceback':traceback.format_exc(),'dispatched':dispatched,'noErrorSuppressionOrRetry':True})
    finally:
        # Native control stops at its original deadline; this is the original closure reserve.
        native_deadline=None
        if process is not None and process.poll() is None:
            signal_owned_group(process.pid,signal.SIGTERM)
            try:process.wait(timeout=min(2,max(.01,envelope_deadline-time.monotonic()-5)))
            except subprocess.TimeoutExpired:
                signal_owned_group(process.pid,signal.SIGKILL)
                process.wait(timeout=min(2,max(.01,envelope_deadline-time.monotonic()-4)))
        try:
            apps=running();owned=[x for x in apps if x['path']==str(APP)]
            assert len(owned)<=1,owned
            if owned:
                if app_pid is not None:assert owned[0]['pid']==app_pid
                else:app_pid=owned[0]['pid']
                code="ObjC.import('AppKit');var x=$.NSRunningApplication.runningApplicationWithProcessIdentifier("+str(app_pid)+");if(!x||ObjC.unwrap(x.bundleIdentifier)!=="+json.dumps(BID)+"||ObjC.unwrap(x.bundleURL.path)!=="+json.dumps(str(APP))+")throw Error('Owned app identity changed');JSON.stringify({pid:"+str(app_pid)+",normalTerminateRequested:Boolean(x.terminate)});"
                closed=call(PRE+['/usr/bin/osascript','-l','JavaScript','-e',code],4)
                save('APP-NORMAL-TERMINATE.json',closed)
            for _ in range(4):
                final=running()
                if not any(x['path']==str(APP) for x in final):break
                time.sleep(.2)
            app_close={'atUTC':now(),'appPID':app_pid,'appAbsent':not any(x['path']==str(APP) for x in final),'actualQAApplications':final}
        except Exception as ex:app_close={'atUTC':now(),'appPID':app_pid,'appAbsent':False,'error':repr(ex)}
        save('APP-CLOSURE.json',app_close)
    output=EVIDENCE/'CLI-OUTPUT.txt';custody={'exists':output.exists(),'retained':False}
    if output.exists() and output.is_file() and not output.is_symlink() and output.stat().st_size<=OUTPUT_CAP:
        data=output.read_bytes();retained=EVIDENCE/'CLI-OUTPUT-RETAINED.txt'
        with retained.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
        os.chown(retained,501,20)
        custody.update({'retained':True,'bytes':len(data),'sha256':digest(output),'retainedSHA256':digest(retained)})
    save('OUTPUT-CUSTODY.json',custody)
    after_call=call(PRE+['/usr/bin/osascript','-l','JavaScript','-e',SCOPE_JXA],8)
    after=None
    if after_call['exitCode']==0:
        try:after=json.loads(after_call['stdout'])
        except ValueError:pass
    save('SOURCE-SCOPE-AFTER.json',{'atUTC':now(),'call':after_call,'scope':after,'originalSourceIDsTitlesPreserved':protected_source_unchanged(before_scope,after),'newOutgoingCandidateMetadata':after.get('candidates') if isinstance(after,dict) else None,'bodyEqualityNotMeasured':True})
    try:
        state=snapshot_owned_state();save('OWNED-STATE-READBACK.json',state)
    except Exception as ex:save('OWNED-STATE-READBACK-ERROR.json',{'atUTC':now(),'error':repr(ex),'noMutation':True})
    try:
        final_rows=processes()
        remaining=[r for r in final_rows if (process is not None and r['pgid']==process.pid) or native_run(r)]
    except Exception as ex:remaining=[{'observerError':repr(ex)}]
    result={'atUTC':now(),'phase':PHASE,'dispatchCount':int(dispatched),'exitCode':process.returncode if process else None,
        'reason':reason,'error':error,'appClosure':app_close,'remainingNativeRunProcesses':remaining,
        'observedOwnedProcessIdentities':list(helpers.values()),'custody':custody,
        'originalSourceIDsTitlesPreserved':protected_source_unchanged(before_scope,after),'samples':samples,
        'elapsedWholeSeconds':round(time.monotonic()-start,3),'maxWholeSeconds':ENVELOPE_SECONDS,
        'nativeNotesCreateAuthorized':True,'nativeCreateCountNotInferredFromCLI':True,'noAutomaticRetry':True,'noSuccessorRun':True,
        'durableACKAcceptance':'NOT_AUTOMATIC: external physical closure then stable locked sole-operation ACK/state/file reconciliation and exact actual new-note body/marker readback required. Failed/empty CLI is not promoted; no replay.',
        'independentPhysicalClosureRequired':True}
    receipt=save('RUN-RESULT.json',result)
    print(json.dumps({'receipt':receipt,'dispatchCount':int(dispatched),'exitCode':result['exitCode'],
        'reason':reason,'appClosure':app_close,'remainingNativeRuns':remaining,'custody':custody},ensure_ascii=False))

if __name__=='__main__':
    try:main()
    except BaseException as exc:
        if EVIDENCE.is_dir() and not (EVIDENCE/'ENTRY-FAILURE.json').exists():
            save('ENTRY-FAILURE.json',{'atUTC':now(),'exception':repr(exc),
                'oneRunIntentExists':(EVIDENCE/'ONE-RUN-INTENT.json').exists(),
                'processReceiptExists':(EVIDENCE/'RUN-PROCESS.json').exists(),
                'noAutomaticRetry':True,'actualStateMustBeReconciled':True})
        raise
