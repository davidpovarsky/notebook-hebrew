import os,pathlib,json,hashlib,subprocess,shlex,concurrent.futures,datetime,time,base64,shutil
B=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd');E=B/'stable-release-1102-signed-app-transfer-01';C=B/'stable-release-1102-signed-app-transfer-01-control'
PROVIDER=json.loads("{\"id\":\"job_6e91f4d7ed08\",\"type\":\"job_result\",\"source\":\"script_run@host_d9371d7904a92eba\",\"severity\":\"info\",\"tool\":\"script_run\",\"host\":\"host_d9371d7904a92eba\",\"status\":\"succeeded\",\"exit_code\":0,\"created_at\":1797025632.9540272,\"started_at\":\"2026-12-11T21:47:13.114092+00:00\",\"finished_at\":\"2026-12-11T21:47:24.803580+00:00\",\"duration_s\":11.69,\"error\":null,\"output_truncated\":false,\"timeout_s\":180,\"read\":false,\"notified\":{\"telegram\":null,\"resend\":null},\"notify_spec\":{},\"output\":\"{\\\"status\\\": \\\"DISPATCHING_ORIGINAL_STREAM\\\", \\\"entry\\\": {\\\"atUTC\\\": \\\"2026-12-11T21:47:13.216869+00:00\\\", \\\"pid\\\": 1453963, \\\"pgid\\\": 1453963, \\\"admissionSHA256\\\": \\\"377585dd4fcc8455193078938c989274bb1f18cbc85fd6b05619a85f90b65e72\\\", \\\"wholeDeadlineUTC\\\": \\\"2026-12-11T21:50:13.216869+00:00\\\", \\\"sourcePacketBytes\\\": 28562789, \\\"sourcePacketSHA256\\\": \\\"cb2520b52d3ee61b464d3edbd235e66089f3ae2c181df07e6c1361a692c9476a\\\", \\\"evidence\\\": \\\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/stable-release-1102-signed-app-transfer-01\\\"}}\\n{\\\"status\\\": \\\"STREAM_ENTERED\\\", \\\"senderSSH\\\": 1453968, \\\"receiverSSH\\\": 1453966, \\\"controllerPID\\\": 1453963, \\\"packetBytes\\\": 28562789}\\n{\\\"outcome\\\": \\\"TRANSFER_VERIFIED\\\", \\\"resultPath\\\": \\\"/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/stable-release-1102-signed-app-transfer-01/RESULT.json\\\", \\\"resultSHA256\\\": \\\"9c2a5863620949a9da4c4f821921f4d874c82f37510a93bf852c440dd0df8144\\\", \\\"sentBytes\\\": 28562789, \\\"allHostPhysicalRequired\\\": true}\"}")
REMOTE="import os,sys,json,pathlib,hashlib,shutil,socket,time,datetime,subprocess,base64,stat\nP=ROOT_PHYSICAL_PARAMS\nassert os.getuid()==501 and socket.gethostname()==P['hostname']\nroot=pathlib.Path(P['root']);packet=pathlib.Path(P['packet'])\ndef gone(n,g=False):\n try:(os.killpg if g else os.kill)(n,0);return False\n except ProcessLookupError:return True\n except PermissionError:return False\nsamples=[]\nfor i in range(2):\n samples.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pids':[{'pid':x,'absent':gone(x)}for x in P['pids']],'groups':[{'pgid':x,'absent':gone(x,True)}for x in P['pgids']]})\n if i==0:time.sleep(5)\nassert all(x['absent']for s in samples for k in ('pids','groups')for x in s[k])\nh=hashlib.sha256()\nwith packet.open('rb')as f:\n for b in iter(lambda:f.read(1048576),b''):h.update(b)\nassert h.hexdigest()==P['packetSHA256']and packet.stat().st_size==P['packetBytes']\ncmd=subprocess.Popen(['/usr/sbin/lsof','-nP','-F','pcfan','--',str(packet)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)\ntry:o,e=cmd.communicate(timeout=5)\nexcept subprocess.TimeoutExpired:\n if cmd.poll()is None:os.killpg(cmd.pid,15)\n o,e=cmd.communicate(timeout=2);raise\nassert cmd.returncode==1 and not o.strip(),(cmd.returncode,o,e)\nfiles=[]\nfor name in P['files']:\n p=root/name;assert p.is_file()and not p.is_symlink()and p.stat().st_uid==501\n raw=p.read_bytes();assert len(raw)<131072\n files.append({'name':name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'base64':base64.b64encode(raw).decode()})\nfull={'outcome':'FULL_TRANSFER_PHYSICAL_RETURN','role':P['role'],'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'hostname':socket.gethostname(),'observations':samples,'operationLocksAcquired':0,'exclusiveAbsentNamespaceAndProofFilesWereOriginalOwnershipGuards':True,'packetSHA256':h.hexdigest(),'packetBytes':packet.stat().st_size,'packetNoOpenHandles':True,'lsofPID':cmd.pid,'lsofPGID':cmd.pid,'lsofExit':cmd.returncode,'freeDiskBytes':shutil.disk_usage(root).free,'appLaunches':0,'noForeignSignals':True,'futureRAMBytes':0,'futureDiskBytes':0,'physicalObserverPID':os.getpid(),'physicalObserverPGID':os.getpgrp(),'originalGCPResultSHA256':P['resultSHA256']}\np=root/'STREAM-PHYSICAL-CLOSURE-01.json';assert not p.exists()\nraw=(json.dumps(full,indent=2)+'\\n').encode()\nwith p.open('xb')as f:f.write(raw)\nfiles.append({'name':p.name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'base64':base64.b64encode(raw).decode()})\nprint(json.dumps({'role':P['role'],'physicalSHA256':hashlib.sha256(raw).hexdigest(),'physical':full,'files':files}))\n"
rp=E/'RESULT.json';rb=rp.read_bytes();rh=hashlib.sha256(rb).hexdigest();assert rh=='9c2a5863620949a9da4c4f821921f4d874c82f37510a93bf852c440dd0df8144';R=json.loads(rb);assert R['outcome']=='TRANSFER_VERIFIED'
P=json.loads((C/'DUAL-HOST-PREFLIGHT.json').read_bytes());ad=json.loads((C/'ADMISSION.json').read_bytes());assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat(ad['latestWholeStopUTC'])
assert shutil.disk_usage(E).free>=98*1024**2
assert not (E/'PHYSICAL-CLOSURE.json').exists()
def lines(n):return[json.loads(x)for x in(E/n).read_text().splitlines()if x.strip()]
sender=lines('sender.stderr')[0];receiver=lines('receiver.stderr')[0];init=lines('remote-init.stderr')[0];verify=lines('remote-verify.stderr')[0]
params=[]
for role in ['source','target']:
 old=next(x['result']for x in P['hosts']if x['role']==role)
 pids=[old['pid']]+[x['pid']for x in old['children']];pgids=[old['pgid']]+[x['pgid']for x in old['children']]
 if role=='source':
  pids+=[sender['pid']];pgids+=[sender['pgid']]
  root='/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/qa-signed-app-packet-01';packet=root+'/notebook-qa-2026121102-57f8ff69.tar.gz';files=['STREAM-SEND-01.json'];alias='scaleway-mac-2'
 else:
  pids+=[init['pid'],receiver['pid'],verify['pid']]+[x['pid']for x in R['remoteAdmission']['commands']+R['verification']['commands']]
  pgids+=[init['pgid'],receiver['pgid'],verify['pgid']]+[x['pgid']for x in R['remoteAdmission']['commands']+R['verification']['commands']]
  root='/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/qa-team-signature-mac2-transfer-01';packet=root+'/received/notebook-qa-2026121102-57f8ff69.tar.gz';files=['TRANSFER-ADMISSION.json','STREAM-RECEIVE-01.json','TRANSFER-RESULT.json','TRANSFER-APP-MEMBERS.json'];alias='scaleway-mac'
 params.append({'role':role,'alias':alias,'hostname':old['hostname'],'root':root,'packet':packet,'files':files,'pids':sorted(set(pids)),'pgids':sorted(set(pgids)),'packetBytes':28562789,'packetSHA256':R['packetSHA256'],'resultSHA256':rh})
def save(path,d):
 raw=(json.dumps(d,indent=2)+'\n').encode()
 with path.open('xb')as f:f.write(raw)
 os.chown(path,999,1003);return hashlib.sha256(raw).hexdigest()
save(C/'PROVIDER-TERMINAL.json',PROVIDER)
def one(p):
 code=REMOTE.replace('P=ROOT_PHYSICAL_PARAMS','P='+repr(p));argv=['sudo','-n','-u','ubuntu','ssh','-oBatchMode=yes','-oStrictHostKeyChecking=yes','-oConnectTimeout=8',p['alias'],'/usr/bin/python3 -c '+shlex.quote(code)]
 child=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 try:o,e=child.communicate(timeout=20)
 except subprocess.TimeoutExpired:
  if child.poll()is None:os.killpg(child.pid,15)
  o,e=child.communicate(timeout=2);raise
 assert child.returncode==0,(p['alias'],child.returncode,e)
 data=json.loads(o);d=E/'native'/p['role'];d.mkdir(parents=True)
 for x in data['files']:
  raw=base64.b64decode(x.pop('base64'));assert len(raw)==x['bytes']and hashlib.sha256(raw).hexdigest()==x['sha256'];q=d/x['name']
  with q.open('xb')as f:f.write(raw)
  os.chown(q,999,1003)
 data['observerSSH']={'pid':child.pid,'pgid':child.pid,'naturalExit':child.returncode};return data
def gcp():
 ids=[P['gcpPID'],R['controllerPID']]+[x['pid']for x in P['children']+R['commands']];groups=[P['gcpPGID'],R['controllerPGID']]+[x['pgid']for x in P['children']+R['commands']]
 def gone(n,g=False):
  try:(os.killpg if g else os.kill)(n,0);return False
  except ProcessLookupError:return True
  except PermissionError:return False
 rows=[]
 for i in range(2):
  rows.append({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pids':[{'pid':x,'absent':gone(x)}for x in sorted(set(ids))],'groups':[{'pgid':x,'absent':gone(x,True)}for x in sorted(set(groups))]})
  if i==0:time.sleep(5)
 assert all(x['absent']for row in rows for k in ('pids','groups')for x in row[k]);return rows
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as ex:
 futs=[ex.submit(one,p)for p in params];fg=ex.submit(gcp);hosts=[x.result()for x in futs];gp=fg.result()
full={'outcome':'FULL_ALL_HOST_TRANSFER_RETURN','atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'resultSHA256':rh,'providerJob':PROVIDER['id'],'providerStatus':PROVIDER['status'],'providerNaturalExit':PROVIDER['exit_code'],'providerFinishedAtUTC':PROVIDER['finished_at'],'hosts':hosts,'gcpObservations':gp,'noAppLaunchOrGUI':True,'noForeignSignals':True,'futureRAMBytes':0,'futureDiskBytes':0,'retainedTargetAllocatedBytes':R['verification']['allocatedBytes'],'archiveResidentOnGCP':False}
assert full['atUTC']<ad['latestWholeStopUTC'];fh=save(E/'PHYSICAL-CLOSURE.json',full)
print(json.dumps({'outcome':full['outcome'],'path':str(E),'fullSHA256':fh,'resultSHA256':rh,'hosts':[{'role':h['role'],'fullSHA256':h['physicalSHA256'],'pids':len(h['physical']['observations'][0]['pids']),'pgids':len(h['physical']['observations'][0]['groups']),'freeDiskBytes':h['physical']['freeDiskBytes']}for h in hosts],'gcpPIDs':len(gp[0]['pids']),'gcpPGs':len(gp[0]['groups']),'freeGCPBytes':shutil.disk_usage(E).free,'atUTC':full['atUTC']}))
