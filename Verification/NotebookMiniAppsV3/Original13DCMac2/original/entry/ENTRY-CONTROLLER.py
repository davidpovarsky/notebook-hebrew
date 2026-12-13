import os,json,hashlib,shutil,time,datetime,subprocess,importlib.util,sys
from pathlib import Path
R=Path('/Users/m1/builds/notebook-hanlin-app9ab-5d1c1ec6');E=R/'original13dc-install-entry-v3-01';EV=R/'union-profile-13dc-v3-01';U=Path('/Users/m1/sentinelx/uploads');H=Path('/Users/m1/builds/hanlin-reviewed-media13dc-5d1c1ec6')
assert os.getuid()==501 and os.uname().nodename=='b9c3396a-d75c-4700-870e-9cb7387c97ae'
assert not E.exists() and not EV.exists()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
C=U/'NOTEBOOK13DC-INSTALL-V3-3ebed39c.py';V=U/'NOTEBOOK13DC-CLOSER-V3-3ebed39c.py';original=R/'original-control-f871/run_union10_native_host.py'
assert sha(C)=='34bd2dc4535855ff7ce321c893866a5ecda224d28bd88abadc6c34a1b01f71f9' and sha(V)=='27119eb998a743721567b9cded62120cc3232889465d6fed0354e718f09fff13'
assert sha(original)=='f8714617ac9e4a61a58756ec0be7191b254c72afbe2f6f1cac3a7ccce793eb68'
assert sha(U/'SDK13DC-CONTINUATION02-5d1c1ec6.tar.gz')=='6bd42e840e2c7e13239611725715f28c3906e2db7a8275a466c2046426481885'
assert sha(H/'SOURCE-STAGING-V3-01.json')=='9e7fde29e5f710dcf5060541a3b57f57bbd685268e3a6fa947e6e42a909ca34a'
spec=importlib.util.spec_from_file_location('original13dc_entry_custody',original);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
mem=m.memory_state();free=shutil.disk_usage('/System/Volumes/Data').free;peerRAM=2*1024**3;peerNEW=15*1024**3
required=max(6*1024**3,int((.75+2.5+.5)*1024**3)+peerRAM);requiredDisk=int((.25+.5+6)*1024**3)+peerNEW
assert mem['pressureLevel']!=4 and mem['availableEstimateBytes']>=required and free>=requiredDisk,(mem,free,required,requiredDisk)
shiraResult=Path('/Users/m1/builds/pinkha-shira-v3-49d39a71/bft-attempt07/RESULT.json');shiraLease=Path('/Users/m1/.local/state/mac-storage/leases/f2fd275075ae854207fff4c7.json')
assert sha(shiraResult)=='05470ebaa7835e51c26efe78a08d55aa068dbff28d5af2b2708dfabb96089b41' and sha(shiraLease)=='073a86d47b82dabdf377c78ee5677404817ad2c8a41526daf57404b89c097e82'
sr=json.loads(shiraResult.read_text());assert sr['ownedCompilerReturnComplete'] and sr['groupObservations']==[[],[]] and sr['ownedCompilerObservations']==[[],[]]
peers={'agentID':'agent-01487939bbb644a78cd91b7d62ec829b','host':'Mac2','scope':'original-sdk13dc-install','createdAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'startByEpoch':time.time()+120,'otherRAMBytes':peerRAM,'otherNEWBytes':peerNEW,'entries':[{'owner':'Daniel','RAMGiB':2,'NEWGiB':3,'basis':'Conservative max of serial assembly05 .75/2 and separately announced future producer2/3; no double count; collaboration15:48'}, {'owner':'Shira07','actualReturned':True,'resultPath':str(shiraResult),'resultSHA256':sha(shiraResult),'leasePath':str(shiraLease),'leaseSHA256':sha(shiraLease),'futureUnknownDiskGiB':6,'futureRAMReservationAsserted':False},{'owner':'historical Otzaria Mac2','remainingDiskGiB':6,'RAMReservationAsserted':False,'basis':'Only6GiB NEW recorded; no invented6GiB RAM'}],'queue':'P2 Archive queue preserved; no new native/build allocation granted by this source-only entry','notice':'msg-12927a7583bf4792ab9d3aeb8ed5c060','freshMemory':mem,'freshDisk':free}
p=R/'CURRENT-PEERS-V3-01.json';assert not p.exists();p.write_text(json.dumps(peers,indent=2)+'\n')
pin=H/'.storage-pin';assert not pin.exists();pin.write_text(json.dumps({'agentID':'agent-01487939bbb644a78cd91b7d62ec829b','conversationID':'conv-3ebed39c804c4c5e8b9c540ddfb68003','source':'4ace59ad94b5a31a29b396b3a99d4abbfa1a0f8b','createdAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'reviewByUTC':'2026-12-14T13:00:00Z','reason':'Original Native59 source17 and control inputs protected between separately admitted phases','activeComputeClaim':False,'sourceReceipt':str(H/'SOURCE-STAGING-V3-01.json')},indent=2)+'\n')
E.mkdir();(E/'ENTRY-CONTROLLER.py').write_bytes(Path(__file__).read_bytes());start=time.monotonic();m.EV=E;m.PHASE='original13dc-entry';m.WHOLE_DEADLINE=start+220;m.save('CONTROLLER-IDENTITY.json',m.process_identity(os.getpid()))
r={'at':m.utc(),'state':'ENTERED','originalControllerSHA256':sha(C),'originalCloserSHA256':sha(V),'originalCustodySHA256':sha(original),'peersSHA256':sha(R/'CURRENT-PEERS-V3-01.json'),'deadlineSeconds':220,'children':[],'nativeTests':False,'build':False}
m.save('ENTRY.json',r)
try:
 rc,closed=m.run_owned(['/opt/homebrew/bin/python3.12',str(C)],R,m.ENV,timeout=180,phase='original-install-controller');r['children'].append({'phase':'original-install-controller','exitCode':rc,'closure':closed})
 assert (EV/'RESULT.json').is_file(),'Original controller did not leave its own result'
 remaining=220-(time.monotonic()-start)
 assert remaining>0,'No independent original closer time remains'
 vr,vclosed=m.run_owned(['/opt/homebrew/bin/python3.12',str(V)],R,m.ENV,timeout=min(40,remaining),phase='original-independent-close');r['children'].append({'phase':'original-independent-close','exitCode':vr,'closure':vclosed})
 result=json.loads((EV/'RESULT.json').read_text());full=json.loads((EV/'PHYSICAL-CLOSURE.json').read_text())
 r.update(originalResult=result['state'],originalResultSHA256=sha(EV/'RESULT.json'),physicalStatus=full['status'],physicalSHA256=sha(EV/'PHYSICAL-CLOSURE.json'),state='COMPLETE' if rc==0 and vr==0 else 'FAILED_PRESERVED')
except BaseException as error:
 r.update(state='FAILED_PRESERVED',error=repr(error))
finally:
 r.update(finishedAt=m.utc(),elapsedSeconds=time.monotonic()-start);m.EV=E;m.save('ENTRY-RESULT.json',r);print(json.dumps(r,default=str),flush=True)
sys.exit(0 if r['state']=='COMPLETE' else 1)
