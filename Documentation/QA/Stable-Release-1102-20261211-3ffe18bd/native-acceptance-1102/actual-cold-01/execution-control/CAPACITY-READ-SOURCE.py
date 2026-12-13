import datetime,json,os,re,socket,subprocess,time
assert socket.gethostname()=="109bcd84-6a7a-475f-9c53-0cf427912d04" and os.getuid()==0
start=time.monotonic()
def q(a):return subprocess.check_output(a,text=True,timeout=min(4,max(.1,18-(time.monotonic()-start))))
free=int(q(["/bin/df","-k","/System/Volumes/Data"]).splitlines()[-1].split()[3])*1024
pct=int(re.search(r"free percentage:\s*(\d+)%",q(["/usr/bin/memory_pressure","-Q"])).group(1))
total=int(q(["/usr/sbin/sysctl","-n","hw.memsize"]))
pressure=int(q(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"]))
rows=[]
for line in q(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="]).splitlines():
 s=line.strip().split(None,4)
 if len(s)==5 and any(k in s[4].lower()for k in ["xcodebuild","swift-frontend","xcbuildservice","xctest","notebook.app","clang","mac-storage"]):rows.append(s)
print(json.dumps({"atUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"hostname":socket.gethostname(),"metadataPID":os.getpid(),"metadataPGID":os.getpgrp(),"freeDiskBytes":free,"estimatedFreeRAMBytes":total*pct//100,"memoryFreePercent":pct,"pressure":pressure,"producerRows":rows,"ownColdStageEntered":False,"ownColdNativeEntered":False,"readOnly":True,"elapsedSeconds":time.monotonic()-start}))
