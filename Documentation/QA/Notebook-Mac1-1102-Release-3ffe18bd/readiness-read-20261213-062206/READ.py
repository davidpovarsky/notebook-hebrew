import sys
sys.dont_write_bytecode=True
import os,json,time,datetime,hashlib,subprocess,resource,signal,shutil,re
END=1797142952.361
MAX_BYTES=1048576
MAX_RSS=268435456
VETO=("xcodebuild","swift-frontend","xcbuildservice","xctest","notebook.app","clang","mac-storage")
def utc():
 return datetime.datetime.now(datetime.timezone.utc).isoformat()
result={"schema":"NotebookOriginalMac1ReadSummary.v1","startedUTC":utc(),"status":"FAILED","admissionQualified":False,"exclusiveGUIQualified":False,"commands":[],"matches":[]}
phase="entry"; used=0
def ram():
 own=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 children=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
 assert own+children<=MAX_RSS,("RSS cap",own,children)
 return {"selfPeakRSSBytes":own,"sequentialChildPeakRSSBytes":children,"combinedPeakUpperBoundBytes":own+children}
def read(args,cap,byte_cap):
 global used
 remaining=END-time.time()
 assert remaining>.5,"Whole read deadline exhausted"
 row={"command":args,"startedUTC":utc(),"timeoutSeconds":min(cap,remaining-.25)}
 result["commands"].append(row)
 try:
  p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=row["timeoutSeconds"],check=False)
 except subprocess.TimeoutExpired as e:
  row.update(finishedUTC=utc(),status="TIMEOUT",stdoutBytes=len(e.stdout or b""),stderrBytes=len(e.stderr or b""))
  raise
 row.update(finishedUTC=utc(),returncode=p.returncode,stdoutBytes=len(p.stdout),stderrBytes=len(p.stderr),stdoutSHA256=hashlib.sha256(p.stdout).hexdigest(),stderrSHA256=hashlib.sha256(p.stderr).hexdigest(),complete=True)
 count=len(p.stdout)+len(p.stderr);used+=count
 assert p.returncode==0 and count<=byte_cap and used<=MAX_BYTES,("Read refused",p.returncode,count,used)
 assert time.time()<END,"Whole read deadline exhausted"
 row["rss"]=ram()
 return p.stdout.decode("utf-8","strict")
try:
 assert sys.platform=="darwin","Unexpected platform"
 result["rssBefore"]=ram()
 phase="process census"
 raw=read(["/bin/ps","-axo","pid=,ppid=,pgid=,rss=,comm="],3,MAX_BYTES)
 assert raw.endswith("\n"),"Incomplete final process row"
 rows=[]
 for line in raw.splitlines():
  if not line.strip():continue
  fields=line.strip().split(None,4)
  assert len(fields)==5 and all(x.isdigit() for x in fields[:4]),"Invalid process row"
  pid,ppid,pgid,rss=map(int,fields[:4]);comm=fields[4]
  assert comm and "\x00" not in comm,"Invalid process command"
  rows.append((pid,ppid,pgid,rss,comm))
 result["processRowCount"]=len(rows)
 result["matches"]=[{"pid":p,"ppid":pp,"pgid":pg,"rssBytes":rss*1024,"basename":comm.rsplit("/",1)[-1]} for p,pp,pg,rss,comm in rows if any(v in comm.lower() for v in VETO)]
 phase="memory pressure"
 p=read(["/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"],4,262144).strip()
 assert p.isdigit(),"Invalid pressure scalar"
 result["pressureLevel"]=int(p)
 phase="physical memory"
 n=read(["/usr/sbin/sysctl","-n","hw.memsize"],4,262144).strip()
 assert n.isdigit() and int(n)>0,"Invalid physical memory scalar"
 result["physicalRAMBytes"]=int(n)
 phase="free memory percentage"
 q=read(["/usr/bin/memory_pressure","-Q"],4,262144)
 percentages=re.findall(r"free percentage:\s*(\d+)%",q)
 assert len(percentages)==1 and 0<=int(percentages[0])<=100,"Invalid free-memory percentage"
 result["freeMemoryPercentage"]=int(percentages[0])
 result["estimatedAvailableRAMBytes"]=result["physicalRAMBytes"]*result["freeMemoryPercentage"]//100
 phase="Data-volume free disk"
 assert END-time.time()>.5,"Whole read deadline exhausted"
 def alarm(signum,frame):raise TimeoutError("Disk read timed out")
 signal.signal(signal.SIGALRM,alarm)
 disk_started=utc()
 signal.setitimer(signal.ITIMER_REAL,min(4,END-time.time()-.25))
 try:
  free=shutil.disk_usage("/System/Volumes/Data").free
 finally:
  signal.setitimer(signal.ITIMER_REAL,0)
 assert type(free) is int and free>=0 and time.time()<END,"Invalid or late disk read"
 result["disk"]={"path":"/System/Volumes/Data","startedUTC":disk_started,"finishedUTC":utc(),"freeBytes":free}
 result["rssAfter"]=ram()
 result["status"]="OBSERVATION_COMPLETE"
except Exception as e:
 result["error"]={"phase":phase,"type":type(e).__name__,"message":str(e)[:300]}
finally:
 result["finishedUTC"]=utc()
 result["capturedOutputBytes"]=used
 result["withinWholeDeadline"]=time.time()<=END
 wire=json.dumps(result,separators=(",",":"),ensure_ascii=True)
 if len(wire.encode())>65536 or used+len(wire.encode())>MAX_BYTES:
  result["status"]="FAILED"
  wire=json.dumps({"schema":result["schema"],"status":"FAILED","startedUTC":result["startedUTC"],"finishedUTC":result["finishedUTC"],"error":{"phase":"summary","type":"OutputCap","message":"Summary exceeded 65536 bytes"},"admissionQualified":False,"exclusiveGUIQualified":False},separators=(",",":"))
 print(wire,flush=True)
sys.exit(0 if result["status"]=="OBSERVATION_COMPLETE" and result["withinWholeDeadline"] else 1)
