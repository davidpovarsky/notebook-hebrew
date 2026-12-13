"""New GCP-only independent closure binding; no compiler or Mac action."""
import os,sys,json,time,datetime
REQ=json.loads(sys.argv[1])
end=REQ["deadlineEpoch"]
known=set(REQ["knownPIDs"]);groups=set(REQ["knownPGIDs"])
assert len(known)<=4096 and len(groups)<=32
def census():
 rows=[]
 for name in os.listdir("/proc"):
  if not name.isdigit():continue
  try:
   s=open("/proc/"+name+"/stat").read()
   tail=s.rsplit(")",1)[1].split()
   pid=int(name);pg=int(tail[2])
   if pid in known or pg in groups:rows.append({"pid":pid,"ppid":int(tail[1]),"pgid":pg,"state":tail[0]})
  except FileNotFoundError:continue
  except ProcessLookupError:continue
  except BaseException:raise
 return rows
checks=[]
for i in range(2):
 assert time.time()+.6<end
 checks.append({"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"remaining":census()})
 if i==0:time.sleep(.5)
full=all(not x["remaining"] for x in checks) and time.time()<end
record={"schema":"NotebookRichImportLinuxCompilePhysical.v1","outcome":"FULL_COMPILER_GROUP_RETURN" if full else "HANDOFF_REQUIRED","checks":checks,"knownPIDs":sorted(known),"knownPGIDs":sorted(groups),"providerNaturalTerminalRequired":True,"deadlineEpoch":end}
print(json.dumps(record,sort_keys=True),flush=True)
sys.exit(0 if full else 1)
