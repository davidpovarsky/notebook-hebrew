#!/usr/bin/env python3
"""Pre-staged, one-action-at-a-time native Save picker adapter. Never runs a shortcut."""
import argparse,datetime,hashlib,json,os,pathlib,signal,socket,subprocess,time
assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04' and os.getuid()==0
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
E=B/'notes-evidence/shortcuts-raw-webarchive-v1-attempt03'
D=B/'notes-fixtures/wa-edd324e7-save03'
UUID='35B80766-432A-4690-96C7-419AD7A90280'
SERVICE='/System/Library/PrivateFrameworks/WorkflowKit.framework/XPCServices/ShortcutsViewService.xpc/Contents/MacOS/ShortcutsViewService'
pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
parser=argparse.ArgumentParser()
parser.add_argument('action',choices=['observe','open-goto','fill-and-navigate','confirm'])
parser.add_argument('--reviewed-image-sha')
parser.add_argument('--x',type=int);parser.add_argument('--y',type=int)
args=parser.parse_args()
deadline=datetime.datetime.fromisoformat(json.loads((E/'RUN-PROCESS.json').read_text())['deadlineUTC'])
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def remaining():return (deadline-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
def save(name,v):
 p=E/name
 with p.open('x') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20)
 return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
readiness_deadline=None
def call(argv,seconds=3):
 budget=min(seconds,remaining()-2)
 if readiness_deadline is not None:budget=min(budget,readiness_deadline-time.monotonic())
 assert budget>0,'Original run deadline: no helper launch'
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
 try:o,e=p.communicate(timeout=budget)
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,signal.SIGTERM)
  try:o,e=p.communicate(timeout=.4)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);o,e=p.communicate(timeout=.4)
  raise RuntimeError(json.dumps({'ownedHelperPID':p.pid,'timeout':budget,'exitCode':p.returncode,'stderr':e}))
 if p.returncode!=0:raise RuntimeError(json.dumps({'ownedHelperPID':p.pid,'exitCode':p.returncode,'stderr':e}))
 return o
def active(minimum):
 assert remaining()>=minimum,{'remainingSeconds':remaining(),'minimumSeconds':minimum}
 p=json.loads((E/'RUN-PROCESS.json').read_text())
 q=call(['/bin/ps','-ww','-p',str(p['cliPID']),'-o','pid=,pgid=,uid=,args='])
 fields=q.strip().split(None,3)
 assert len(fields)==4 and int(fields[0])==p['cliPID'] and int(fields[1])==p['cliPGID']
 assert UUID in fields[3] and str(E/'CLI-OUTPUT.txt') in fields[3]
 assert D.is_dir() and not D.is_symlink() and not list(D.iterdir())
 assert not (E/'RUN-RESULT.json').exists()
 return p
CG="ObjC.import('ApplicationServices');ObjC.import('CoreGraphics');ObjC.import('AppKit');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionAll,$.kCGNullWindowID)));JSON.stringify({trusted:Boolean($.AXIsProcessTrusted()),frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),windows:a.filter(function(w){return w.kCGWindowName==='Open'||w.kCGWindowName==='Force Quit Applications';}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName,name:w.kCGWindowName,layer:Number(w.kCGWindowLayer),bounds:w.kCGWindowBounds,onScreen:Boolean(w.kCGWindowIsOnscreen)};})});"
def cg():return json.loads(call(pre+['/usr/bin/osascript','-l','JavaScript','-e',CG],3))
def service(pid):
 s=call(['/bin/ps','-ww','-p',str(pid),'-o','uid=,args=']).strip().split(None,1)
 assert s==['501',SERVICE],s
def target(minimum):
 active(minimum);current=cg();assert current['trusted']
 if args.action=='observe':
  baseline=json.loads((E/'PRE-RUN-PUBLIC-WINDOWS-ALL.json').read_text())
  old={w['number'] for w in baseline['windows']}
  candidates=[w for w in current['windows'] if w['name']=='Open' and w['onScreen'] and w['pid']==current['frontmostPID'] and w['layer']==8 and w['number'] not in old]
  assert len(candidates)==1,{'newFrontOpenCandidates':candidates}
  w=candidates[0];service(w['pid'])
 else:
  w=json.loads((E/'PICKER-BINDING.json').read_text())['window']
  matches=[x for x in current['windows'] if x['number']==w['number'] and x['onScreen']]
  assert len(matches)==1 and matches[0]==w,{'expected':w,'observed':matches}
  assert current['frontmostPID']==w['pid'];service(w['pid'])
 return w,current
def capture(name,w):
 p=E/name;assert not p.exists()
 call(pre+['/usr/sbin/screencapture','-x','-o','-l',str(w['number']),str(p)],3)
 assert p.is_file() and not p.is_symlink()
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'atUTC':now(),'window':w}
def axscript(w,body):
 b=w['bounds'];pid=w['pid']
 # Only PID list + known process/window/sheet/text field. Never entire contents.
 return '''tell application "System Events"
 set ids to unix id of every application process
 set idx to 0
 repeat with j from 1 to count ids
  if item j of ids is '''+str(pid)+''' then set idx to j
 end repeat
 if idx is 0 then error "Exact picker process absent"
 if unix id of application process idx is not '''+str(pid)+''' then error "Process index changed"
 if frontmost of application process idx is not true then error "Picker not frontmost"
 if name of window 1 of application process idx is not "Open" then error "Window is not Open"
 if position of window 1 of application process idx is not {'''+str(int(b['X']))+','+str(int(b['Y']))+'''} then error "Window position changed"
 if size of window 1 of application process idx is not {'''+str(int(b['Width']))+','+str(int(b['Height']))+'''} then error "Window size changed"
 '''+body+'''
end tell'''
def field(w,require_focus=False,allow_pending=False):
 body='''set sheetCount to count of sheets of window 1 of application process idx
 if sheetCount is 0 then return "__PENDING_GOTO_SHEET__"
 if sheetCount is not 1 then error "Expected one native Go To Folder sheet"
 if count of text fields of sheet 1 of window 1 of application process idx is not 1 then error "Expected one native path text field"
 '''
 if require_focus:
  body+='''if value of attribute "AXFocused" of text field 1 of sheet 1 of window 1 of application process idx is not true then error "Native path text field is not focused"
 '''
 body+='''return "READY:" & (value of text field 1 of sheet 1 of window 1 of application process idx)'''
 value=call(pre+['/usr/bin/osascript','-e',axscript(w,body)],3).rstrip('\n')
 if value=='__PENDING_GOTO_SHEET__':
  assert allow_pending,'Expected native Go To Folder sheet absent'
  return None
 assert value.startswith('READY:'),{'unexpectedFieldReply':value}
 return value[len('READY:'):]
def no_sheet(w,allow_pending=False):
 body='''set sheetCount to count of sheets of window 1 of application process idx
 if sheetCount is 1 then return "__PENDING_SHEET_DISMISSAL__"
 if sheetCount is not 0 then error "Unexpected native sheet count"
 return "NO_SHEET"'''
 value=call(pre+['/usr/bin/osascript','-e',axscript(w,body)],3).strip()
 if value=='__PENDING_SHEET_DISMISSAL__':
  assert allow_pending,'Native sheet is still open'
  return False
 assert value=='NO_SHEET',{'unexpectedSheetReply':value}
 return True
def await_expected_sheet(w,expected):
 global readiness_deadline
 assert expected in ['visible','dismissed']
 observations=[];outcome='ERROR';started=time.monotonic();value=None
 readiness_deadline=min(started+2.5,started+remaining()-2)
 try:
  while True:
   assert time.monotonic()<readiness_deadline,'Expected native sheet readiness bound expired'
   live,current=target(3);assert live==w
   value=field(w,allow_pending=True) if expected=='visible' else no_sheet(w,allow_pending=True)
   ready=(value is not None) if expected=='visible' else value
   observations.append({'atUTC':now(),'expected':expected,'state':'ready' if ready else 'explicit_pending_sheet_count','samePIDWindowFrontmostRevalidated':True})
   if ready:outcome='READY';return value
   # Only the explicitly returned expected sheet-count transition permits another read.
   # A timeout, ambiguous count, identity/focus error or any other exception exits.
   time.sleep(min(.1,max(0,readiness_deadline-time.monotonic())))
 finally:
  readiness_deadline=None
  save('READINESS-'+expected.upper()+'.json',{'atUTC':now(),'expected':expected,'outcome':outcome,'maxObservationSeconds':2.5,'elapsedSeconds':round(time.monotonic()-started,3),'observations':observations,'keyOrClickRetries':0})
def reviewed(name):
 receipt=json.loads((E/name).read_text());f=pathlib.Path(receipt['image']['path'])
 assert args.reviewed_image_sha==receipt['image']['sha256']==hashlib.sha256(f.read_bytes()).hexdigest()
 assert (datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(receipt['atUTC'])).total_seconds()<=30
 return receipt
def keys(apple):
 return call(pre+['/usr/bin/osascript','-e','tell application "System Events"\n'+apple+'\nend tell'],3).rstrip('\n')
try:
 if args.action=='observe':
  w,current=target(70);im=capture('PICKER-OBSERVED.png',w)
  r={'atUTC':now(),'window':w,'image':im,'originalDeadlineUTC':deadline.isoformat(),'newWindowComparedWithAllPreRunWindows':True,'noUIAction':True}
  result=save('PICKER-BINDING.json',r)
 elif args.action=='open-goto':
  reviewed('PICKER-BINDING.json');w,current=target(55)
  no_sheet(w)
  save('OPEN-GOTO-INTENT.json',{'atUTC':now(),'window':w,'action':'CmdShiftG once','maxDispatches':1})
  keys('keystroke "g" using {command down, shift down}')
  value=await_expected_sheet(w,'visible')  # Only qualification; prior path value is not retained.
  im=capture('GOTO-FIELD.png',w)
  result=save('GOTO-FIELD.json',{'atUTC':now(),'window':w,'nativeSingleTextFieldQualified':True,'image':im,'priorPathNotRetained':True})
 elif args.action=='fill-and-navigate':
  reviewed('GOTO-FIELD.json');w,current=target(40);field(w,require_focus=True)
  save('FILL-PATH-INTENT.json',{'atUTC':now(),'window':w,'path':str(D),'nativePathFieldFocused':True,'maxDispatches':1})
  # Fixed owned ASCII destination; no clipboard, prior content or guessed entity IDs.
  keys('keystroke "a" using {command down}\nkeystroke '+json.dumps(str(D)))
  actual=field(w,require_focus=True);assert actual==str(D),{'actualOwnedPath':actual,'expected':str(D)}
  save('PATH-READBACK.json',{'atUTC':now(),'actualPath':actual,'exact':True,'window':w})
  active(25);again=cg();assert again['frontmostPID']==w['pid']
  assert any(x==w for x in again['windows'])
  save('NAVIGATE-INTENT.json',{'atUTC':now(),'window':w,'validatedPath':actual,'action':'Return once','maxDispatches':1})
  keys('key code 36')
  await_expected_sheet(w,'dismissed')
  im=capture('DESTINATION-NAVIGATED.png',w)
  result=save('DESTINATION-NAVIGATED.json',{'atUTC':now(),'window':w,'exactPathReadbackBeforeNavigation':actual,'expectedVisibleFolderName':D.name,'nativeGoToSheetClosed':True,'image':im})
 else:
  r=reviewed('DESTINATION-NAVIGATED.json');w,current=target(15);no_sheet(w)
  assert r['exactPathReadbackBeforeNavigation']==str(D) and r['nativeGoToSheetClosed'] is True
  assert args.x is not None and args.y is not None
  b=w['bounds']
  assert b['X']+b['Width']-150<args.x<b['X']+b['Width']-10
  assert b['Y']+b['Height']-65<args.y<b['Y']+b['Height']-10
  for other in current['windows']:
   if other['onScreen'] and other['number']!=w['number'] and other['name']=='Force Quit Applications':
    v=other['bounds'];assert not(v['X']<=args.x<=v['X']+v['Width'] and v['Y']<=args.y<=v['Y']+v['Height'])
  save('OPEN-ONCE-INTENT.json',{'atUTC':now(),'window':w,'observedButton':'Open','point':{'x':args.x,'y':args.y},'reviewedNavigationImageSHA256':args.reviewed_image_sha,'actualNativePathBeforeNavigation':str(D),'operatorObservedVisibleFolderName':D.name,'emptyDestinationChecked':True,'maxDispatches':1})
  click="ObjC.import('ApplicationServices');ObjC.import('CoreGraphics');ObjC.import('AppKit');if(Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier)!=="+str(w['pid'])+")throw Error('Frontmost changed');var p=$.CGPointMake("+str(args.x)+","+str(args.y)+");var d=$.CGEventCreateMouseEvent(null,$.kCGEventLeftMouseDown,p,$.kCGMouseButtonLeft);var u=$.CGEventCreateMouseEvent(null,$.kCGEventLeftMouseUp,p,$.kCGMouseButtonLeft);$.CGEventPost($.kCGHIDEventTap,d);$.CGEventPost($.kCGHIDEventTap,u);'ONE_NATIVE_OPEN_CLICK';"
  output=call(pre+['/usr/bin/osascript','-l','JavaScript','-e',click],3).strip()
  assert output=='ONE_NATIVE_OPEN_CLICK',output
  result=save('OPEN-ONCE-RESULT.json',{'atUTC':now(),'window':w,'nativeClickDispatched':True,'output':output,'rawFileAcceptanceClaim':False,'noRetry':True})
 print(json.dumps({'action':args.action,'receipt':result},ensure_ascii=False))
except Exception as ex:
 name='HELPER-'+args.action.upper()+'-ERROR.json'
 if not (E/name).exists():save(name,{'atUTC':now(),'error':repr(ex),'noAutomaticRetry':True,'remainingSeconds':remaining()})
 raise
