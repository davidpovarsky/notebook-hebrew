"""One read-only ASC ciProduct request using the existing installed release credentials."""
from pathlib import Path
import os,sys,json,time,hashlib,stat,datetime,resource,signal,urllib.request,urllib.error
sys.dont_write_bytecode=True
R=Path(sys.argv[1]);P=json.loads((R/'control/PLAN.actual.json').read_bytes());A=json.loads((R/'control/ADMISSION.actual.json').read_bytes());E=R/'response'
END=datetime.datetime.fromisoformat(A['absoluteDeadlineUTC']).timestamp()-20
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def put(name,b):
 if not isinstance(b,bytes):b=(json.dumps(b,ensure_ascii=False,indent=2,sort_keys=True)+'\n').encode()
 assert len(b)<=P['responseCapBytes']
 p=E/name
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,0o600)
 return hashlib.sha256(b).hexdigest()
def metadata(path):
 p=Path(path)
 for q in (p,*p.parents):assert not stat.S_ISLNK(q.lstat().st_mode)
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and (s.st_uid,s.st_gid)==(501,20) and s.st_nlink==1
 return {'device':s.st_dev,'inode':s.st_ino,'mode':stat.S_IMODE(s.st_mode),'uid':s.st_uid,'gid':s.st_gid,'nlink':s.st_nlink,'bytes':s.st_size,'mtimeNS':s.st_mtime_ns,'ctimeNS':s.st_ctime_ns}
assert os.getuid()==os.geteuid()==501 and os.getgid()==20 and os.environ.get('HOME')=='/Users/m1'
assert P['endpoint']=='https://api.appstoreconnect.apple.com/v1/apps/6840483652/ciProduct'
assert A['getAttemptsMax']==1 and A['writesMax']==0 and A['rootAllocationConfirmed'] is True
entry={'schema':'NotebookASCCiProductEntry.v1','at':utc(),'pid':os.getpid(),'pgid':os.getpgrp(),'uid':os.getuid(),'method':'GET','endpoint':P['endpoint'],'admissionSHA256':hashlib.sha256((R/'control/ADMISSION.actual.json').read_bytes()).hexdigest()}
put('ENTRY.json',entry)
r={'schema':'NotebookASCCiProductResult.v1','at':utc(),'pid':os.getpid(),'pgid':os.getpgrp(),'outcome':'FAILED_OR_UNKNOWN','getAttempts':0,'httpStatus':None,'responsePath':None,'responseSHA256':None,'responseBytes':None,'responseComplete':False,'productID':None,'productAccessible':False,'writes':0,'credentialsPrinted':False,'tokenPersisted':False,'automaticRetry':False,'automaticSuccessor':False}
complete=False
try:
 assert time.time()<END
 source=Path(P['originalObserverPath']);before=metadata(source);raw=source.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==P['originalObserverSHA256'] and metadata(source)==before
 env_before=metadata(P['environmentLoader'])
 import jwt
 # Exact original observe_release_build.py token construction; token stays only in memory.
 now=int(time.time())
 token=jwt.encode({"iss":os.environ["ASC_ISSUER_ID"],"iat":now-10,"exp":now+300,"aud":"appstoreconnect-v1"},Path(os.environ["ASC_KEY_PATH"]).read_text(),algorithm="ES256",headers={"kid":os.environ["ASC_KEY_ID"],"typ":"JWT"})
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,req,fp,code,msg,headers,newurl):return None
 req=urllib.request.Request(P['endpoint'],headers={'Authorization':'Bearer '+token},method='GET')
 opener=urllib.request.build_opener(NoRedirect())
 timeout=min(30,END-time.time());assert timeout>0
 put('GET-INTENT.json',{'at':utc(),'method':'GET','endpoint':P['endpoint'],'attempt':1,'timeoutSeconds':timeout,'requestHeadersPrinted':False})
 timeout=min(timeout,END-time.time());assert timeout>0
 previous_timer=signal.getitimer(signal.ITIMER_REAL)
 assert previous_timer==(0.0,0.0),'No preexisting request timer may be displaced'
 def request_timeout(signum,frame):raise TimeoutError('Single ASC GET exceeded its total wall-time limit')
 previous_handler=signal.signal(signal.SIGALRM,request_timeout)
 request_started=time.monotonic()
 r.update(requestStartedAt=utc(),requestTimeoutSeconds=timeout)
 try:
  signal.setitimer(signal.ITIMER_REAL,timeout)
  r['getAttempts']=1
  try:
   response=opener.open(req,timeout=timeout)
  except urllib.error.HTTPError as exc:
   response=exc
  with response:
   status=int(response.code);r['httpStatus']=status
   lengths=response.headers.get_all('Content-Length',[])
   r['contentLengthHeaderCount']=len(lengths)
   assert len(lengths)<=1,'Multiple Content-Length headers are unqualified'
   declared=None
   if lengths:
    value=lengths[0].strip(' \t')
    assert value and all('0'<=c<='9' for c in value),'Malformed Content-Length'
    declared=int(value)
    assert declared<=P['responseCapBytes'],'Declared response exceeds the complete-body cap'
   r['declaredContentLength']=declared
   body=response.read(P['responseCapBytes']+1)
   r['observedResponseBytes']=len(body)
   assert len(body)<=P['responseCapBytes'],'Complete response exceeds explicit local 128KiB envelope'
   assert declared is None or len(body)==declared,'Declared response length does not match complete bytes'
   r['contentLengthValidated']=True
 finally:
  signal.setitimer(signal.ITIMER_REAL,0)
  signal.signal(signal.SIGALRM,previous_handler)
  signal.setitimer(signal.ITIMER_REAL,*previous_timer)
  elapsed=time.monotonic()-request_started
  r.update(requestElapsedSeconds=elapsed,requestWithinTimeLimit=elapsed<=timeout)
 assert r['requestWithinTimeLimit'],'Single ASC GET exceeded its total wall-time limit'
 r['responsePath']=str(E/'HTTP-RESPONSE.raw.json');r['responseSHA256']=put('HTTP-RESPONSE.raw.json',body);r['responseBytes']=len(body);r['responseComplete']=True
 try:doc=json.loads(body)
 except (ValueError,UnicodeDecodeError):doc=None
 product=None;codes=[]
 if isinstance(doc,dict) and isinstance(doc.get('errors'),list):
  for err in doc['errors']:
   if isinstance(err,dict) and isinstance(err.get('code'),str) and 0<len(err['code'])<=256:codes.append(err['code'])
 assert len(codes)<=64,'Bounded complete error-code summary'
 prefixes={code.split('.',1)[0] for code in codes}
 if 200<=status<300 and isinstance(doc,dict):
  candidate=doc.get('data')
  if isinstance(candidate,dict) and candidate.get('type')=='ciProducts' and isinstance(candidate.get('id'),str) and 0<len(candidate['id'])<=256 and all(ord(c)>=32 and ord(c)!=127 for c in candidate['id']):product=candidate['id']
 if product:outcome='ACCESSIBLE_EXISTING_CI_PRODUCT'
 elif status==401:outcome='AUTHENTICATION_NOT_QUALIFIED'
 elif status==403:outcome='ACCESS_NOT_QUALIFIED'
 elif status==404 and 'PATH_ERROR' in prefixes:outcome='REQUEST_PATH_ERROR'
 elif status==404 and 'NOT_FOUND' in prefixes:outcome='REQUESTED_RESOURCE_NOT_FOUND'
 elif status==404:outcome='UNCLASSIFIED_NOT_FOUND'
 elif status==429:outcome='RATE_LIMITED'
 elif 500<=status<=599:outcome='UPSTREAM_ERROR_UNKNOWN'
 elif not isinstance(doc,dict):outcome='INVALID_RESPONSE_UNKNOWN'
 else:outcome='UNQUALIFIED_RESPONSE_UNKNOWN'
 r.update(outcome=outcome,errorCodes=codes,productID=product,productAccessible=bool(product),accountWideProductAbsenceProven=False,relationshipLinksFollowed=False,responseLimitProvenance='Explicit local phase envelope; not an Apple-documented numeric limit')
 assert metadata(source)==before and hashlib.sha256(source.read_bytes()).hexdigest()==P['originalObserverSHA256']
 assert metadata(P['environmentLoader'])==env_before
 r.update(originalObserverUnchanged=True,environmentLoaderMetadataUnchanged=True,ownPeakRSSBytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 assert r['ownPeakRSSBytes']<=P['ownRAMBytes']
 complete=True
except BaseException as exc:
 r.update(outcome='FAILED_OR_UNKNOWN',errorType=type(exc).__name__,errorStage='bounded ASC GET or source qualification',productID=None,productAccessible=False)
r.update(finishedAt=utc(),withinActiveDeadline=time.time()<=END)
if not r['withinActiveDeadline']:complete=False;r.update(outcome='FAILED_OR_UNKNOWN',productID=None,productAccessible=False)
r['completedRead']=complete
digest=put('RESULT.json',r)
print(json.dumps({'phase':'ASC_READ_TERMINAL','resultSHA256':digest,'result':r},ensure_ascii=False),flush=True)
sys.exit(0 if complete else 1)
