import subprocess,shlex,json
remote="""import pathlib,json,hashlib,datetime,socket,subprocess,ctypes,os,fcntl,re
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
E=B/'notes-evidence/qa-session6d04-recovery-control-run-01'
APP=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/qa-team-signature-mac2-transfer-02/restored/Notebook.app')
L=pathlib.Path('/Users/m1/Library/Application Support/AppleNotesSync/edd324e7-2d29-453a-8f02-740d0aff92e7')
PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
def call(a,t=3):
 r=subprocess.run(a,capture_output=True,text=True,timeout=t);return {'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr[:1000]}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
row={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'hostname':socket.gethostname(),'consoleUID':os.stat('/dev/console').st_uid,'boot':call(['/usr/sbin/sysctl','-n','kern.boottime']),'originalShortcutsProcess':call(['/bin/ps','-p','79088','-o','uid=,lstart=,comm='])}
x=call(['/bin/launchctl','print','gui/501/app.sentinelx.core'])
row['sentinelLaunchAgent']={'exit':x['exit'],'selectedLines':[s.strip() for s in x['stdout'].splitlines() if re.match(r'^\\s*(state|pid|runs|last exit code|program|type)\\s*=',s)],'stderr':x['stderr']}
ax=ctypes.CDLL('/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices');ax.AXIsProcessTrusted.restype=ctypes.c_bool
cg=ctypes.CDLL('/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics');cg.CGPreflightScreenCaptureAccess.restype=ctypes.c_bool
row['sshResponsibilityPublicAXTrusted']=bool(ax.AXIsProcessTrusted());row['sshResponsibilityScreenCaptureAllowed']=bool(cg.CGPreflightScreenCaptureAccess())
j="ObjC.import('AppKit');var qa=$.NSRunningApplication.runningApplicationsWithBundleIdentifier('com.davidpovarsky.NotebookHebrew.QA.d2f85ca0');var s=$.NSRunningApplication.runningApplicationsWithBundleIdentifier('com.apple.shortcuts');JSON.stringify({qaAppCount:Number(qa.count),shortcutsPIDs:Array.from({length:Number(s.count)},function(_,i){return Number(s.objectAtIndex(i).processIdentifier);}),frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier)});"
r=call(PRE+['/usr/bin/osascript','-l','JavaScript','-e',j],4);row['aqua']={'exit':r['exit'],'raw':r['stdout'],'stderr':r['stderr']}
row['appExecutableSHA256']=sha(APP/'Contents/MacOS/Notebook');row['metadataSHA256']=sha(APP/'Contents/Resources/Metadata.appintents/extract.actionsdata')
fd=os.open(str(L/'sync.lock'),os.O_RDONLY|os.O_NOFOLLOW)
try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);row['sessionSHA256']=sha(L/'session-v2.json');row['existingLockReadOnly']=True
finally:os.close(fd)
row['actualPressure']=int(call(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'])['stdout'])
row['memory']=call(['/usr/bin/memory_pressure','-Q'])['stdout']
row['freeDiskBytes']=int(call(['/bin/df','-k','/System/Volumes/Data'])['stdout'].splitlines()[-1].split()[3])*1024
row['recoveryIntentState']={n:(E/n).exists() for n in ['PHASE-ADMISSION.json','APP-LAUNCH-INTENT.json','ONE-RUN-INTENT.json','RUN-PROCESS.json','RUN-RESULT.json']}
print(json.dumps(row))
"""
argv=['sudo','-n','-u','ubuntu','ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','-o','StrictHostKeyChecking=yes','scaleway-mac','sudo -n python3 -c '+shlex.quote(remote)]
r=subprocess.run(argv,capture_output=True,text=True,timeout=22)
print(json.dumps({'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr}))
