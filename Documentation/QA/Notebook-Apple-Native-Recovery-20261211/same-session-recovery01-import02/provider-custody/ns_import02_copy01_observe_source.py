import pathlib,json,sys,time,datetime,os,hashlib,re
OLD=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-import02-complete01')
F=OLD.parent/'qa-session6d04-recovery-control-import02-copy01';p=OLD/'RECOVERY-CONTROL-IMPORT.py';s=p.read_text()
assert hashlib.sha256((OLD/'PHYSICAL-CLOSURE.json').read_bytes()).hexdigest()=='b43018feb5dd8d0b5d4bdb35a2b6eb870f7f3ff645877aade7f4a08b905b2875'
assert not (OLD/'COPY-INTENT.json').exists() and not F.exists()
start=datetime.datetime.now(datetime.timezone.utc);absolute=datetime.datetime.fromisoformat('2026-12-11T07:04:00+00:00')
assert start<=datetime.datetime.fromisoformat('2026-12-11T07:03:00+00:00')
F.mkdir();os.chown(F,501,20);sys.argv=[str(p),'copy']
g={'__file__':str(p)};exec(s.split("\ntry:\n if MODE=='observe':")[0],g)
g['E']=F;g['deadline']=min(start+datetime.timedelta(seconds=60),absolute)
g['save']('ENTRY.json',{'atUTC':start.isoformat(),'deadlineUTC':g['deadline'].isoformat(),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'mode':'observe-current-editor','priorClosureSHA256':'b43018feb5dd8d0b5d4bdb35a2b6eb870f7f3ff645877aade7f4a08b905b2875','maximumOpen':0,'maximumAdd':0,'maximumView':0,'maximumCopy':1,'noWorkflow':True})
pressure=int(g['call'](['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
disk=int(g['call'](['/bin/df','-k','/System/Volumes/Data']).splitlines()[-1].split()[3])*1024
memory=g['call'](['/usr/bin/memory_pressure','-Q']);pct=int(re.search(r'free percentage:\s*(\d+)%',memory).group(1));ram=int(g['call'](['/usr/sbin/sysctl','-n','hw.memsize']))*pct//100
a={'atUTC':g['now'](),'rootConversation':'conv-3ffe18bd91cf4ed6903e9176b701739a','authorizedByRoot':True,'delegatedCompletion':'One Copy of already-imported editor5417/nativeE709, no Add/open/view, absolute07:04; root explicitly confirmed after prior physical closure.','operatorSHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'maximumCopy':1,'ownMaxNewDiskBytes':33554432,'ownMaxRSSBytes':268435456,'osDiskReserveBytes':4294967296,'osRAMReserveBytes':2147483648,'peerFutureNewDiskBytes':5502926848,'peerFutureRAMBytes':4563402752,'actualPressure':pressure,'actualFreeDiskBytes':disk,'actualEstimatedFreeRAMBytes':ram,'absoluteDeadlineUTC':absolute.isoformat(),'deadlineUTC':g['deadline'].isoformat()}
g['save']('PHASE-ADMISSION.json',a)
assert pressure==1 and disk>=9831448576 and ram>=6979321856
identity=json.loads((OLD/'NATIVE-IMPORTED-IDENTITY.json').read_text())['nativeShortcut']
assert identity=={'id':'E7094509-000B-42E6-AA3D-25841C363A30','name':'Notebook-QA-edd324e7-recover-session6D04-v1','actionCount':3}
assert g['native'](identity['name'])==[identity]
g['save']('NATIVE-IMPORTED-IDENTITY.json',{'atUTC':g['now'](),'nativeShortcut':identity,'signedSHA256':g['SIGNED'],'priorAddOnly':True})
oldbefore=json.loads((OLD/'PRE-IMPORT.json').read_text());assert g['old_shortcuts']()==oldbefore['protectedShortcuts'];g['save']('PRE-IMPORT.json',oldbefore)
g['exact_session']();state=g['cg']()
wins=[w for w in state['windows'] if w['number']==5417 and w['pid']==79088 and w['name']==identity['name'] and w['layer']==0 and w['onScreen']]
assert len(wins)==1;g['windows']=wins;g['identity']=identity
startblock=s.index("  w=windows[0];process_identity");end=s.index("\n else:\n  obs=json.loads((E/'EDITOR-OBSERVATION",startblock)
block=s[startblock:end];exec('\n'.join(x[2:] if x.startswith('  ') else x for x in block.splitlines()),g)
