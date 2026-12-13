import pathlib,hashlib,subprocess,shlex,datetime,json,os,base64,time
P=pathlib.Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/apple-notes/s07-saved-copy-continuation03-preparation')
src=(P/'STAGE-MAC1-FILES.py').read_bytes()
assert hashlib.sha256(src).hexdigest()=='e2a9c650984ae69daf5b1d7cd2b92affb1fb955c38829a27b8e27ed674b8659a'
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat('2026-12-11T17:03:00+00:00')
run0=subprocess.run
guard=r'''
import signal,plistlib
signal.alarm(60)
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat('2026-12-11T17:03:00+00:00')
def joined_read(a):return subprocess.run(a,capture_output=True,text=True,timeout=4,check=True).stdout
joined_b=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence')
joined_free=shutil.disk_usage(joined_b).free
joined_ram=int(joined_read(['/usr/sbin/sysctl','-n','hw.memsize']))
joined_pct=int(re.search(r'free percentage:\s*(\d+)%',joined_read(['/usr/bin/memory_pressure','-Q'])).group(1))
joined_pressure=int(joined_read(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']))
joined={'rootGrant':'msg-b00ffb494d1e4c39b3d3d7c42fba55e2','atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'phase':'queue03-file-stage-only','actualFreeDiskBytes':joined_free,'actualAvailableRAMBytes':joined_ram*joined_pct//100,'pressure':joined_pressure,'ownNewDiskBytes':33554432,'ownRAMBytes':268435456,'peerFutureNewDiskBytes':1677721600,'peerFutureRAMBytes':1207959552,'peerScopes':[{'name':'classifier-source-only-unreturned','diskBytes':67108864,'ramBytes':134217728},{'name':'potential-mounted-archive-conservatively-reserved','diskBytes':1073741824,'ramBytes':536870912},{'name':'ordinary-once','diskBytes':536870912,'ramBytes':536870912}],'osDiskReserveBytes':4294967296,'osRAMReserveBytes':2684354560,'wholeDeadlineSeconds':60}
assert joined_pressure==1 and joined_free>=6006243328 and joined_ram*joined_pct//100>=4160749568,joined
pj=next(x for x in v['files']if x['name']=='UI-PLAN.json');plan=json.loads(base64.b64decode(pj['base64']))
pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
pref=plistlib.loads(joined_read(pre+['/usr/bin/defaults','export',plan['bundleID'],'-']).encode())
cfg={'configuration':json.loads(pref['AppleNotesSync.configuration.v1']),'direction':pref['AppleNotesSync.direction.v2'],'batchSize':pref['AppleNotesSync.batchSize.v2']}
assert cfg==plan['configuration'] and cfg['direction']=='both'
note=pathlib.Path(plan['privateLibrary'])/plan['continuation']['existingUIFile']['name']
assert not note.is_symlink() and len(note.read_bytes())==97 and hashlib.sha256(note.read_bytes()).hexdigest()=='3aad06cc98b60c777ba25f34d6a5f8a49da33e6ba289ffcea4c389fe9d5072f2'
state=json.loads((pathlib.Path(plan['ledgerPath'])/'state.json').read_bytes());assert state['outbox']==[] and not state.get('unclaimedOutboxIDs')
joined['configuration']=cfg;joined['noteSHA256']=hashlib.sha256(note.read_bytes()).hexdigest();joined['emptyOutbox']=True
'''
def bounded(args,*a,**k):
 if isinstance(args,list)and'ssh'in args and args[-1].startswith('sudo -n python3 -c '):
  rs=shlex.split(args[-1])[-1]
  marker="start=time.monotonic();v=json.loads(sys.stdin.buffer.read(2097152))"
  assert rs.count(marker)==1
  rs=rs.replace(marker,marker+'\n'+guard)
  rs=rs.replace("p=E/'STAGED-COMPLETE-INPUTS.json'","o['joinedAdmission']=joined\np=E/'STAGED-COMPLETE-INPUTS.json'")
  args=list(args);args[-1]='sudo -n python3 -c '+shlex.quote(rs);k['timeout']=60
 return run0(args,*a,**k)
subprocess.run=bounded
exec(compile(src,str(P/'STAGE-MAC1-FILES.py'),'exec'),globals(),globals())
