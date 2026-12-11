#!/usr/bin/env python3
"""Native Save picker adapter03: bounded public AX/CG, no System Events traversal."""
import argparse,datetime,hashlib,json,os,pathlib,signal,socket,subprocess,time
import ctypes as C


class NativeAX:
    """Public, bounded AX calls in the already trusted Sentinel process."""

    class Point(C.Structure):
        _fields_ = [('x', C.c_double), ('y', C.c_double)]

    class Size(C.Structure):
        _fields_ = [('width', C.c_double), ('height', C.c_double)]

    def __init__(self, seconds_left):
        self.left = seconds_left
        self.refs = []
        self.a = C.CDLL('/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices')
        self.f = C.CDLL('/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation')
        self.g = C.CDLL('/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics')
        bindings = [
            (self.a, 'AXIsProcessTrusted', [], C.c_bool),
            (self.a, 'AXUIElementCreateApplication', [C.c_int], C.c_void_p),
            (self.a, 'AXUIElementSetMessagingTimeout', [C.c_void_p, C.c_float], C.c_int),
            (self.a, 'AXUIElementCopyAttributeValue', [C.c_void_p, C.c_void_p, C.POINTER(C.c_void_p)], C.c_int),
            (self.a, 'AXUIElementSetAttributeValue', [C.c_void_p, C.c_void_p, C.c_void_p], C.c_int),
            (self.a, 'AXUIElementPerformAction', [C.c_void_p, C.c_void_p], C.c_int),
            (self.a, 'AXValueGetValue', [C.c_void_p, C.c_int, C.c_void_p], C.c_bool),
            (self.f, 'CFStringCreateWithCString', [C.c_void_p, C.c_char_p, C.c_uint], C.c_void_p),
            (self.f, 'CFStringGetCString', [C.c_void_p, C.c_char_p, C.c_long, C.c_uint], C.c_bool),
            (self.f, 'CFArrayGetCount', [C.c_void_p], C.c_long),
            (self.f, 'CFArrayGetValueAtIndex', [C.c_void_p, C.c_long], C.c_void_p),
            (self.f, 'CFGetTypeID', [C.c_void_p], C.c_ulong),
            (self.f, 'CFArrayGetTypeID', [], C.c_ulong),
            (self.f, 'CFStringGetTypeID', [], C.c_ulong),
            (self.f, 'CFBooleanGetTypeID', [], C.c_ulong),
            (self.f, 'CFBooleanGetValue', [C.c_void_p], C.c_bool),
            (self.f, 'CFRelease', [C.c_void_p], None),
            (self.g, 'CGEventCreateKeyboardEvent', [C.c_void_p, C.c_ushort, C.c_bool], C.c_void_p),
            (self.g, 'CGEventSetFlags', [C.c_void_p, C.c_ulonglong], None),
            (self.g, 'CGEventKeyboardSetUnicodeString', [C.c_void_p, C.c_ulong, C.POINTER(C.c_ushort)], None),
            (self.g, 'CGEventPost', [C.c_uint, C.c_void_p], None),
        ]
        for lib, name, arguments, result in bindings:
            fn = getattr(lib, name)
            fn.argtypes = arguments
            fn.restype = result
        assert self.a.AXIsProcessTrusted(), 'Existing AX trust absent; no permission change attempted'

    def __enter__(self):
        return self

    def __exit__(self, *_):
        for ref in reversed(self.refs):
            self.f.CFRelease(ref)
        self.refs.clear()

    def hold(self, ref):
        assert ref, 'Native API returned no object'
        self.refs.append(ref)
        return ref

    def string(self, text):
        return self.hold(self.f.CFStringCreateWithCString(None, text.encode('utf-8'), 0x08000100))

    def limit(self, element):
        seconds = min(1.0, self.left() - 0.05)
        assert seconds > 0, 'Original observation deadline expired'
        assert self.a.AXUIElementSetMessagingTimeout(element, seconds) == 0

    def application(self, pid):
        app = self.hold(self.a.AXUIElementCreateApplication(pid))
        self.limit(app)
        return app

    def copy(self, element, attribute):
        self.limit(element)
        out = C.c_void_p()
        code = self.a.AXUIElementCopyAttributeValue(element, self.string(attribute), C.byref(out))
        assert code == 0, {'attribute': attribute, 'AXError': code}
        return self.hold(out.value)

    def text(self, element, attribute):
        value = self.copy(element, attribute)
        assert self.f.CFGetTypeID(value) == self.f.CFStringGetTypeID(), attribute
        data = C.create_string_buffer(16384)
        assert self.f.CFStringGetCString(value, data, len(data), 0x08000100), attribute
        return data.value.decode('utf-8')

    def boolean(self, element, attribute):
        value = self.copy(element, attribute)
        assert self.f.CFGetTypeID(value) == self.f.CFBooleanGetTypeID(), attribute
        return bool(self.f.CFBooleanGetValue(value))

    def array(self, element, attribute):
        value = self.copy(element, attribute)
        assert self.f.CFGetTypeID(value) == self.f.CFArrayGetTypeID(), attribute
        count = self.f.CFArrayGetCount(value)
        assert 0 <= count <= 64, {'attribute': attribute, 'unexpectedDirectChildCount': count}
        return [self.f.CFArrayGetValueAtIndex(value, index) for index in range(count)]

    def geometry(self, window):
        position, size = self.Point(), self.Size()
        assert self.a.AXValueGetValue(self.copy(window, 'AXPosition'), 1, C.byref(position))
        assert self.a.AXValueGetValue(self.copy(window, 'AXSize'), 2, C.byref(size))
        return {'X': position.x, 'Y': position.y, 'Width': size.width, 'Height': size.height}

    def focused_window(self, bound):
        app = self.application(bound['pid'])
        assert self.boolean(app, 'AXFrontmost'), 'Bound picker is not frontmost'
        window = self.copy(app, 'AXFocusedWindow')
        if self.text(window, 'AXRole') == 'AXSheet':
            window = self.copy(window, 'AXWindow')
        assert self.text(window, 'AXRole') == 'AXWindow', 'Focused native surface is not a window or its sheet'
        assert self.text(window, 'AXTitle') == 'Open', 'Focused native window is not Open'
        assert self.geometry(window) == bound['bounds'], 'Focused native window bounds differ'
        return window

    def sheets(self, window):
        return [child for child in self.array(window, 'AXChildren') if self.text(child, 'AXRole') == 'AXSheet']

    def path_field(self, window, require_focus=False):
        sheets = self.sheets(window)
        if not sheets:
            return None
        assert len(sheets) == 1, 'Expected one native Go To Folder sheet'
        fields = [child for child in self.array(sheets[0], 'AXChildren') if self.text(child, 'AXRole') == 'AXTextField']
        assert len(fields) == 1, 'Expected one native path text field'
        if require_focus:
            assert self.boolean(fields[0], 'AXFocused'), 'Native path text field is not focused'
        return self.text(fields[0], 'AXValue')

    def keyboard(self, keycode, flags=0, text=None):
        assert self.left() > 0.1, 'Original observation deadline expired before keyboard dispatch'
        encoded = text.encode('utf-16-le') if text is not None else None
        units = (C.c_ushort * (len(encoded) // 2)).from_buffer_copy(encoded) if encoded else None
        events = [self.hold(self.g.CGEventCreateKeyboardEvent(None, keycode, down)) for down in (True, False)]
        for event in events:
            self.g.CGEventSetFlags(event, flags)
            if units is not None:
                self.g.CGEventKeyboardSetUnicodeString(event, len(units), units)
        for event in events:
            self.g.CGEventPost(0, event)

assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04' and os.getuid()==0
B=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7')
E=B/'notes-evidence/shortcuts-raw-webarchive-v1-attempt03'
D=B/'notes-fixtures/wa-edd324e7-save03'
UUID='35B80766-432A-4690-96C7-419AD7A90280'
SERVICE='/System/Library/PrivateFrameworks/WorkflowKit.framework/XPCServices/ShortcutsViewService.xpc/Contents/MacOS/ShortcutsViewService'
pre=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
parser=argparse.ArgumentParser()
parser.add_argument('action',choices=['observe','open-goto','recover-goto','fill-and-navigate','confirm'])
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
def ax_seconds_left():
 budget=remaining()-2
 if readiness_deadline is not None:budget=min(budget,readiness_deadline-time.monotonic())
 return budget
def field(w,require_focus=False,allow_pending=False):
 with NativeAX(ax_seconds_left) as ax:
  native=ax.focused_window(w)
  value=ax.path_field(native,require_focus=require_focus)
 if value is None:
  assert allow_pending,'Expected native Go To Folder sheet absent'
  return None
 return value
def no_sheet(w,allow_pending=False):
 with NativeAX(ax_seconds_left) as ax:
  native=ax.focused_window(w)
  count=len(ax.sheets(native))
 if count==1:
  assert allow_pending,'Native sheet is still open'
  return False
 assert count==0,{'unexpectedNativeSheetCount':count}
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
def keyboard(w,keycode,flags=0,text=None,require_field=False):
 if text is not None:assert text==str(D),'Only the exact fixed owned destination may be typed'
 live,current=target(3);assert live==w
 with NativeAX(ax_seconds_left) as ax:
  native=ax.focused_window(w)
  if require_field:
   assert ax.path_field(native,require_focus=True) is not None,'Expected focused native path field'
  ax.keyboard(keycode,flags=flags,text=text)

try:
 if args.action=='observe':
  w,current=target(70);im=capture('PICKER-OBSERVED.png',w)
  r={'atUTC':now(),'window':w,'image':im,'originalDeadlineUTC':deadline.isoformat(),'newWindowComparedWithAllPreRunWindows':True,'noUIAction':True}
  result=save('PICKER-BINDING.json',r)
 elif args.action=='recover-goto':
  assert (E/'OPEN-GOTO-INTENT.json').is_file()
  assert not (E/'GOTO-FIELD.json').exists()
  failure=json.loads((E/'HELPER-OPEN-GOTO-ERROR.json').read_text())
  assert "'AXTitle'" in failure['error'] and '-25205' in failure['error']
  readiness=json.loads((E/'READINESS-VISIBLE.json').read_text())
  assert readiness['outcome']=='ERROR'
  w,current=target(40)
  value=field(w,require_focus=True)
  im=capture('GOTO-FIELD.png',w)
  result=save('GOTO-FIELD.json',{'atUTC':now(),'window':w,'nativeSingleTextFieldQualified':True,'image':im,'priorPathNotRetained':True,'readOnlyRecoveryAfterFocusMovedToSheet':True,'CmdShiftGReplays':0})
 elif args.action=='open-goto':
  reviewed('PICKER-BINDING.json');w,current=target(55)
  no_sheet(w)
  save('OPEN-GOTO-INTENT.json',{'atUTC':now(),'window':w,'action':'CmdShiftG once','maxDispatches':1})
  keyboard(w,5,flags=(1<<20)|(1<<17))
  value=await_expected_sheet(w,'visible')  # Only qualification; prior path value is not retained.
  im=capture('GOTO-FIELD.png',w)
  result=save('GOTO-FIELD.json',{'atUTC':now(),'window':w,'nativeSingleTextFieldQualified':True,'image':im,'priorPathNotRetained':True})
 elif args.action=='fill-and-navigate':
  reviewed('GOTO-FIELD.json');w,current=target(40);field(w,require_focus=True)
  save('FILL-PATH-INTENT.json',{'atUTC':now(),'window':w,'path':str(D),'nativePathFieldFocused':True,'maxDispatches':1})
  # Fixed owned ASCII destination; no clipboard, prior content or guessed entity IDs.
  keyboard(w,0,flags=(1<<20),require_field=True)
  keyboard(w,0,text=str(D),require_field=True)
  actual=field(w,require_focus=True);assert actual==str(D),{'actualOwnedPath':actual,'expected':str(D)}
  save('PATH-READBACK.json',{'atUTC':now(),'actualPath':actual,'exact':True,'window':w})
  active(25);again=cg();assert again['frontmostPID']==w['pid']
  assert any(x==w for x in again['windows'])
  save('NAVIGATE-INTENT.json',{'atUTC':now(),'window':w,'validatedPath':actual,'action':'Return once','maxDispatches':1})
  keyboard(w,36)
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

