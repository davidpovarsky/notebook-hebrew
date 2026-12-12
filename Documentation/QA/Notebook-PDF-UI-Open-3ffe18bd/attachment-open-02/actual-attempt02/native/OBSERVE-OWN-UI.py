# Existing trusted NativeAX/CG observation recipe, bound to one normal QA UI phase.
import pathlib,json,hashlib,datetime,time,os,subprocess,signal
E=pathlib.Path(UI_EVIDENCE)
assert E.name=='qa-managed-notes-pdf-open-1102-02'
P=json.loads((E/'UI-PLAN.json').read_text());R=json.loads((E/'LAUNCH-PROCESS.json').read_text())
ad=json.loads((E/'PHASE-ADMISSION.json').read_text())
assert ad['phase']==E.name and ad['exclusiveNativeGUI'] is True and ad['rootConversation']=='conv-3ffe18bd91cf4ed6903e9176b701739a'
assert hashlib.sha256((E/'UI-PLAN.json').read_bytes()).hexdigest()==ad['planSHA256']
deadline=datetime.datetime.fromisoformat(R['deadlineUTC'])
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def left():return (deadline-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
assert left()>5 and not (E/'PHASE-RESULT.json').exists()
A=pathlib.Path(P['appPath']);PID=R['appPID'];PRE=['/bin/launchctl','asuser','501','/usr/bin/sudo','-n','-u','m1']
children=[]
def run(argv,timeout=3):
 budget=min(timeout,left()-1);assert budget>0
 p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);children.append(p.pid)
 try:o,e=p.communicate(timeout=budget)
 except subprocess.TimeoutExpired:
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:o,e=p.communicate(timeout=.3)
  except subprocess.TimeoutExpired:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   o,e=p.communicate(timeout=.2)
  raise
 assert p.returncode==0,(p.returncode,e);return o
assert run(['/bin/ps','-p',str(PID),'-o','uid=,comm=']).strip().split(None,1)==['501',str(A/'Contents/MacOS/Notebook')]
CG="ObjC.import('CoreGraphics');ObjC.import('AppKit');var a=ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo($.kCGWindowListOptionOnScreenOnly,$.kCGNullWindowID)));JSON.stringify({frontmostPID:Number($.NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier),windows:a.filter(function(w){return (w.kCGWindowAlpha===undefined||Number(w.kCGWindowAlpha)>0)&&Number(w.kCGWindowBounds.Width)>0&&Number(w.kCGWindowBounds.Height)>0;}).map(function(w){return {number:Number(w.kCGWindowNumber),pid:Number(w.kCGWindowOwnerPID),owner:w.kCGWindowOwnerName,name:Number(w.kCGWindowOwnerPID)==="+str(PID)+"?(w.kCGWindowName||''):'',layer:Number(w.kCGWindowLayer),alpha:w.kCGWindowAlpha===undefined?1:Number(w.kCGWindowAlpha),bounds:w.kCGWindowBounds};})});"
state=json.loads(run(PRE+['/usr/bin/osascript','-l','JavaScript','-e',CG]))
own=[w for w in state['windows']if w['pid']==PID]
assert own and len(own)<=8,own
helper=pathlib.Path(P['nativeHelper']['macPath']);assert hashlib.sha256(helper.read_bytes()).hexdigest()==P['nativeHelper']['sha256']
exec(helper.read_text().split('assert socket.gethostname()')[0])
local_end=time.monotonic()+8
def axleft():return min(left()-1,local_end-time.monotonic())
def txt(ax,node,key):
 try:return ax.text(node,key)
 except AssertionError:return None
def boolean(ax,node,key):
 try:return ax.boolean(node,key)
 except AssertionError:return None
def scan(ax,node,path=(),rows=None):
 if rows is None:rows=[]
 assert len(rows)<256 and len(path)<=10,'Owned window tree limit; no completeness or absent-control claim'
 role=ax.text(node,'AXRole')
 subrole=pdf_subrole(ax,node,role)
 row={'path':list(path),'role':role,'subrole':subrole['value'],'subroleObservation':subrole,'title':txt(ax,node,'AXTitle'),'description':txt(ax,node,'AXDescription'),'identifier':txt(ax,node,'AXIdentifier')}
 if subrole['contentAllowed']:
  if role in ('AXStaticText','AXTextField','AXTextArea','AXButton','AXRow'):row['value']=txt(ax,node,'AXValue')
  row['document']=txt(ax,node,'AXDocument')
 else:row['contentAndChildrenOmitted']='Secure or unproved text-input/unknown role; no value or descendant content read'
 for k in ['AXEnabled','AXSelected','AXExpanded','AXDisclosing']:row[k]=boolean(ax,node,k)
 try:row['bounds']=ax.geometry(node)
 except AssertionError:pass
 rows.append(row)
 if not subrole['contentAllowed']:return rows
 if len(path)<10:
  try:xs=ax.array(node,'AXChildren')
  except AssertionError as ex:row['childrenObservationError']=str(ex);xs=[]
  for i,x in enumerate(xs):scan(ax,x,path+(i,),rows)
 return rows

# Targeted PDF metadata only. No input, generic AX crawl, or file-display API.
class PDFRange(C.Structure):
    _fields_ = [('location', C.c_long), ('length', C.c_long)]
class PDFRect(C.Structure):
    _fields_ = [('x', C.c_double), ('y', C.c_double), ('width', C.c_double), ('height', C.c_double)]

def pdf_bind(ax):
    bindings = [
        (ax.a,'AXUIElementGetPid',[C.c_void_p,C.POINTER(C.c_int)],C.c_int),
        (ax.a,'AXUIElementGetTypeID',[],C.c_ulong),
        (ax.a,'AXUIElementCopyActionNames',[C.c_void_p,C.POINTER(C.c_void_p)],C.c_int),
        (ax.a,'AXUIElementCopyParameterizedAttributeNames',[C.c_void_p,C.POINTER(C.c_void_p)],C.c_int),
        (ax.a,'AXUIElementCopyParameterizedAttributeValue',[C.c_void_p,C.c_void_p,C.c_void_p,C.POINTER(C.c_void_p)],C.c_int),
        (ax.a,'AXValueCreate',[C.c_int,C.c_void_p],C.c_void_p),
        (ax.a,'AXValueGetTypeID',[],C.c_ulong),
        (ax.f,'CFEqual',[C.c_void_p,C.c_void_p],C.c_bool),
        (ax.g,'CGMainDisplayID',[],C.c_uint32),
        (ax.g,'CGDisplayBounds',[C.c_uint32],PDFRect),
        (ax.f,'CFURLGetTypeID',[],C.c_ulong),
        (ax.f,'CFURLGetString',[C.c_void_p],C.c_void_p),
        (ax.f,'CFAttributedStringGetTypeID',[],C.c_ulong),
        (ax.f,'CFAttributedStringGetLength',[C.c_void_p],C.c_long),
        (ax.f,'CFAttributedStringGetString',[C.c_void_p],C.c_void_p),
        (ax.f,'CFAttributedStringGetAttribute',[C.c_void_p,C.c_long,C.c_void_p,C.POINTER(PDFRange)],C.c_void_p),
    ]
    for lib,name,args,result in bindings:
        fn=getattr(lib,name);fn.argtypes=args;fn.restype=result

def pdf_pid(ax,node):
    assert ax.f.CFGetTypeID(node)==ax.a.AXUIElementGetTypeID()
    pid=C.c_int();assert ax.a.AXUIElementGetPid(node,C.byref(pid))==0
    return pid.value

def pdf_string(ax,value):
    assert value and ax.f.CFGetTypeID(value)==ax.f.CFStringGetTypeID()
    buf=C.create_string_buffer(16384)
    assert ax.f.CFStringGetCString(value,buf,len(buf),0x08000100)
    return buf.value.decode('utf-8')

def pdf_copy(ax,node,fn,*args):
    ax.limit(node);out=C.c_void_p();code=fn(node,*args,C.byref(out))
    return code,ax.hold(out.value) if code==0 and out.value else None

PDF_NON_TEXT_ROLES=frozenset(('AXWindow','AXGroup','AXSplitGroup','AXScrollArea','AXOutline','AXRow','AXCell','AXColumn','AXToolbar','AXButton','AXCheckBox','AXDisclosureTriangle','AXHeading','AXImage','AXLink','AXScrollBar','AXSplitter','AXStaticText','AXValueIndicator'))

def pdf_subrole(ax,node,role):
    # Optional metadata is not proof that an unknown text input is nonsecure.
    result={'role':role,'value':None,'status':'UNKNOWN','attributeQueryAttempted':False,'contentAllowed':False,'securityBasis':'UNKNOWN_ROLE'}
    if role=='AXSecureTextField':
        result.update(status='SECURE_ROLE',securityBasis='SECURE');return result
    fn=ax.a.AXUIElementCopyAttributeNames
    fn.argtypes=[C.c_void_p,C.POINTER(C.c_void_p)];fn.restype=C.c_int
    code,values=pdf_copy(ax,node,fn);result['attributeNamesAXError']=code;names=None
    if code!=0:result['status']='ATTRIBUTE_NAMES_ERROR'
    else:
        try:
            assert values and ax.f.CFGetTypeID(values)==ax.f.CFArrayGetTypeID(),'Attribute names are not a CFArray'
            count=ax.f.CFArrayGetCount(values);assert 0<=count<=64,'Attribute-name bound'
            names=[pdf_string(ax,ax.f.CFArrayGetValueAtIndex(values,i)) for i in range(count)]
            assert len(set(names))==len(names),'Duplicate attribute names'
        except (AssertionError,UnicodeError) as ex:
            result.update(status='ATTRIBUTE_NAMES_ERROR',error=str(ex));names=None
    if names is not None:
        result['advertised']='AXSubrole' in names
        if not result['advertised']:result['status']='NOT_ADVERTISED'
        else:
            code,value=pdf_copy(ax,node,ax.a.AXUIElementCopyAttributeValue,ax.string('AXSubrole'))
            result.update(attributeQueryAttempted=True,AXError=code)
            if code!=0:result['status']='ATTRIBUTE_QUERY_ERROR'
            elif not value:result['status']='NO_VALUE'
            else:
                try:result['value']=pdf_string(ax,value);result['status']='OBSERVED'
                except (AssertionError,UnicodeError) as ex:result.update(status='VALUE_ERROR',error=str(ex))
    if result['value']=='AXSecureTextField':result['securityBasis']='SECURE'
    elif role in PDF_NON_TEXT_ROLES:result.update(contentAllowed=True,securityBasis='EXPLICIT_NON_TEXT_ROLE')
    elif role in ('AXTextField','AXTextArea'):
        result['securityBasis']='UNKNOWN_TEXT_SUBROLE'
        if result['status']=='OBSERVED':result.update(contentAllowed=True,securityBasis='OBSERVED_NONSECURE_TEXT_SUBROLE')
    return result

def pdf_exact_note_identity(ax,root,node,path,subrole):
    # This permits only the already-authorized transient fixture equality, not a nonsecure inference.
    assert subrole['role']=='AXTextArea' and subrole['securityBasis']!='SECURE',subrole
    assert path==P['sourceOnlyWitness']['textareaPath'],'Not the exact preauthorized Note path'
    assert pdf_pid(ax,root)==pdf_pid(ax,node)==PID
    assert ax.text(root,'AXRole')=='AXWindow' and ax.text(root,'AXTitle')==P['pdfTarget']['noteTitle']
    assert ax.text(node,'AXRole')=='AXTextArea' and ax.text(node,'AXDescription')=='Note'
    assert ax.f.CFEqual(ax.copy(node,'AXWindow'),root),'Note is in a different own window'
    return {'path':list(path),'identityMatched':True,'nonsecureNotInferred':True,'requiresProtectedValueEquality':True}

def pdf_names(ax,node,fn):
    code,value=pdf_copy(ax,node,fn)
    result={'AXError':code,'names':None}
    if code==0:
        assert value and ax.f.CFGetTypeID(value)==ax.f.CFArrayGetTypeID()
        count=ax.f.CFArrayGetCount(value);assert 0<=count<=64
        result['names']=[pdf_string(ax,ax.f.CFArrayGetValueAtIndex(value,i)) for i in range(count)]
        assert len(set(result['names']))==len(result['names'])
    return result

def pdf_bytes(path,expected):
    import stat
    assert not any(p.is_symlink() for p in (path,*path.parents))
    fd=os.open(str(path),os.O_RDONLY|os.O_NOFOLLOW)
    try:
        before=os.fstat(fd);assert stat.S_ISREG(before.st_mode) and before.st_uid==501
        assert before.st_size==expected['bytes']
        raw=os.read(fd,expected['bytes']+1)
        after=os.fstat(fd);leaf=path.lstat()
        assert (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns)==(leaf.st_dev,leaf.st_ino,leaf.st_size,leaf.st_mtime_ns)
        assert len(raw)==expected['bytes'] and hashlib.sha256(raw).hexdigest()==expected['sha256']
        return raw
    finally:os.close(fd)

def pdf_target_bytes():
    target=P['pdfTarget'];base=pathlib.Path(target['managedRoot'])
    note=next(x for x in P['managedFiles'] if x['name']==target['noteRelativePath'])
    asset=next(x for x in P['managedFiles'] if x['name']==target['assetRelativePath'])
    assert asset['bytes']==677 and asset['sha256']=='6c8295e2c6b3d9b7aa0f10ce69d022f61917ca46387a6f03f7232c09f69f87ad'
    pdf_bytes(base/asset['name'],asset)
    return pdf_bytes(base/note['name'],note).decode('utf-8')

def pdf_owned_node(ax,root,path,allowExactNote=False):
    node=root;prefix=[];trail=[]
    for index in [None,*path]:
        if index is not None:
            children=ax.array(node,'AXChildren');assert type(index) is int and 0<=index<len(children);node=children[index];prefix.append(index)
        assert pdf_pid(ax,node)==PID
        role=ax.text(node,'AXRole');subrole=pdf_subrole(ax,node,role)
        entry={'path':list(prefix),'role':role,'subroleObservation':subrole};trail.append(entry)
        if not subrole['contentAllowed']:
            assert allowExactNote and prefix==path and role=='AXTextArea',{'ownedPath':trail}
            entry['exactNoteIdentity']=pdf_exact_note_identity(ax,root,node,path,subrole)
    return node,trail

def pdf_contains(outer,inner):
    return inner['Width']>0 and inner['Height']>0 and outer['X']<=inner['X'] and outer['Y']<=inner['Y'] and inner['X']+inner['Width']<=outer['X']+outer['Width'] and inner['Y']+inner['Height']<=outer['Y']+outer['Height']

def pdf_intersects(a,b):
    return a['X']<b['X']+b['Width'] and b['X']<a['X']+a['Width'] and a['Y']<b['Y']+b['Height'] and b['Y']<a['Y']+a['Height']

def pdf_inspect(ax,root,w,node,path):
    import math,re,urllib.parse
    pdf_bind(ax);target=P['pdfTarget'];report={'status':'INCOMPLETE','notePath':path,'ranges':[],'candidates':[],'queryErrors':[],'noInput':True};refs=[]
    try:
        assert pdf_pid(ax,root)==pdf_pid(ax,node)==PID
        display=ax.g.CGDisplayBounds(ax.g.CGMainDisplayID())
        displayBounds={'X':display.x,'Y':display.y,'Width':display.width,'Height':display.height}
        assert all(math.isfinite(v) for v in displayBounds.values()) and pdf_contains(displayBounds,w['bounds']),'Whole own window must be inside the observed main display'
        report['mainDisplayBounds']=displayBounds
        assert ax.text(root,'AXTitle')==target['noteTitle']
        assert ax.text(node,'AXRole')=='AXTextArea' and ax.text(node,'AXDescription')=='Note'
        noteSubrole=pdf_subrole(ax,node,'AXTextArea');report['noteSubroleObservation']=noteSubrole
        report['exactNoteIdentity']=pdf_exact_note_identity(ax,root,node,path,noteSubrole)
        text=pdf_target_bytes();assert ax.text(node,'AXValue')==text
        report['protectedNoteValueMatched']=True  # Mismatched actual text is never logged.
        noteBounds=ax.geometry(node);assert pdf_contains(w['bounds'],noteBounds)
        report.update(noteBounds=noteBounds,noteSHA256=hashlib.sha256(text.encode()).hexdigest(),textAreaActions=pdf_names(ax,node,ax.a.AXUIElementCopyActionNames))
        parameterized=pdf_names(ax,node,ax.a.AXUIElementCopyParameterizedAttributeNames);report['parameterizedAttributes']=parameterized
        marker='![fixture.pdf]('+target['markdownDestination']+')'
        positions=[m.start()+2 for m in re.finditer(re.escape(marker),text)];assert len(positions)==4
        def add(value,source):
            if not value or ax.f.CFGetTypeID(value)!=ax.a.AXUIElementGetTypeID():
                report['queryErrors'].append({'source':source,'reason':'Returned value is not an AXUIElement','CFTypeID':ax.f.CFGetTypeID(value) if value else None});return
            for i,ref in enumerate(refs):
                if ax.f.CFEqual(ref,value):report['candidates'][i]['sources'].append(source);return
            assert len(refs)<8,'Targeted link-object cap reached; no absent-link claim'
            refs.append(value);report['candidates'].append({'index':len(refs)-1,'sources':[source],'readyForPress':False})
        code,links=pdf_copy(ax,node,ax.a.AXUIElementCopyAttributeValue,ax.string('AXLinks'));report['AXLinks']={'AXError':code}
        if code==0:
            assert links and ax.f.CFGetTypeID(links)==ax.f.CFArrayGetTypeID()
            count=ax.f.CFArrayGetCount(links);assert 0<=count<=8
            report['AXLinks']['count']=count
            for i in range(count):add(ax.f.CFArrayGetValueAtIndex(links,i),{'attribute':'AXLinks','index':i})
        keys=[(name,C.c_void_p.in_dll(ax.a,name).value) for name in ('kAXLinkTextAttribute','kAXAttachmentTextAttribute')]
        assert all(symbol and ax.f.CFGetTypeID(symbol)==ax.f.CFStringGetTypeID() for _,symbol in keys)
        for index,pos in enumerate(positions):
            loc=len(text[:pos].encode('utf-16-le'))//2;rng=PDFRange(loc,len('fixture.pdf'));parameter=ax.hold(ax.a.AXValueCreate(4,C.byref(rng)))
            row={'index':index,'UTF16Range':{'location':loc,'length':rng.length},'expectedString':'fixture.pdf'};report['ranges'].append(row)
            for name in ('AXBoundsForRange','AXAttributedStringForRange'):
                if parameterized['names'] is None or name not in parameterized['names']:
                    row[name]={'notAdvertised':True,'namesQueryAXError':parameterized['AXError']};continue
                code,value=pdf_copy(ax,node,ax.a.AXUIElementCopyParameterizedAttributeValue,ax.string(name),parameter);row[name]={'AXError':code}
                if code!=0:continue
                assert value,'Successful parameterized query returned no object'
                if name=='AXBoundsForRange':
                    assert ax.f.CFGetTypeID(value)==ax.a.AXValueGetTypeID(),'Range bounds are not an AXValue'
                    rect=PDFRect();assert ax.a.AXValueGetValue(value,3,C.byref(rect))
                    bounds={'X':rect.x,'Y':rect.y,'Width':rect.width,'Height':rect.height};assert all(math.isfinite(v) for v in bounds.values())
                    row[name]['bounds']=bounds
                else:
                    assert ax.f.CFGetTypeID(value)==ax.f.CFAttributedStringGetTypeID()
                    length=ax.f.CFAttributedStringGetLength(value);returned=pdf_string(ax,ax.f.CFAttributedStringGetString(value))
                    row[name].update(string=returned,lengthUTF16=length)
                    if returned!='fixture.pdf' or length!=rng.length:
                        row[name]['rangeMismatch']=True;continue
                    for offset in range(length):
                        for key,symbol in keys:
                            effective=PDFRange();linked=ax.f.CFAttributedStringGetAttribute(value,offset,symbol,C.byref(effective))
                            if linked:
                                assert 0<=effective.location<=offset<effective.location+effective.length<=length
                                add(linked,{'rangeIndex':index,'attribute':key,'offsetUTF16':offset,'effectiveRange':{'location':effective.location,'length':effective.length}})
        for obj,entry in zip(refs,report['candidates']):
            try:
                entry['pid']=pdf_pid(ax,obj);assert entry['pid']==PID,'Foreign link object; no further attributes read'
                entry['role']=ax.text(obj,'AXRole');subrole=pdf_subrole(ax,obj,entry['role'])
                entry['subrole']=subrole['value'];entry['subroleObservation']=subrole
                assert subrole['contentAllowed'],subrole
                entry['actions']=pdf_names(ax,obj,ax.a.AXUIElementCopyActionNames)
                assert entry['actions']['AXError']==0 and 'AXPress' in entry['actions']['names'],'No advertised AXPress'
                entry['enabled']=ax.boolean(obj,'AXEnabled');assert entry['enabled']
                entry['bounds']=ax.geometry(obj);assert pdf_contains(noteBounds,entry['bounds'])
                url=ax.copy(obj,'AXURL');assert ax.f.CFGetTypeID(url)==ax.f.CFURLGetTypeID(),'AXURL is not a CFURL'
                urlText=pdf_string(ax,ax.f.CFURLGetString(url));u=urllib.parse.urlsplit(urlText)
                assetPath=str(pathlib.Path(target['managedRoot'])/target['assetRelativePath'])
                assert u.scheme=='file' and not u.netloc and not u.query and not u.fragment and urllib.parse.unquote(u.path,errors='strict')==assetPath,'Link does not identify the exact protected PDF'
                entry['URL']=urlText
                assert ax.f.CFEqual(ax.copy(obj,'AXWindow'),root),'Link belongs to a different window'
                ancestor=obj;chain=[];found=False
                for _ in range(12):
                    assert pdf_pid(ax,ancestor)==PID
                    role=ax.text(ancestor,'AXRole');subrole=pdf_subrole(ax,ancestor,role)
                    chain.append({'role':role,'subrole':subrole['value'],'subroleObservation':subrole})
                    if ax.f.CFEqual(ancestor,node):
                        assert report['protectedNoteValueMatched'] and subrole['securityBasis']!='SECURE'
                        chain[-1]['previouslyMatchedProtectedNote']=True;found=True;break
                    assert subrole['contentAllowed'],subrole
                    if ax.f.CFEqual(ancestor,root):break
                    ancestor=ax.copy(ancestor,'AXParent')
                entry['ancestorChain']=chain;assert found,'No proven ancestry to this exact Note AXTextArea'
                matching=[]
                for row in report['ranges']:
                    bounds=row.get('AXBoundsForRange',{}).get('bounds')
                    if bounds and pdf_contains(noteBounds,bounds) and pdf_intersects(bounds,entry['bounds']):matching.append(row['index'])
                entry['matchingFixtureRanges']=matching;assert matching,'No bound fixture.pdf text range'
                entry['readyForPress']=True
            except (AssertionError,ValueError,TypeError) as ex:entry['blockedReason']=str(ex)
        report['status']='OBSERVED'
    except (AssertionError,ValueError,TypeError) as ex:
        report['queryErrors'].append({'reason':str(ex),'incomplete':True})
    return report,refs

out=[];observed=[]
with NativeAX(axleft)as ax:
 app=ax.application(PID)
 wins=ax.array(app,'AXWindows')
 for w in own:
  matches=[]
  for win in wins:
   try:g=ax.geometry(win)
   except AssertionError:continue
   if g==w['bounds']:matches.append(win)
  if len(matches)!=1:
   observed.append({'CG':w,'matchingAXWindows':len(matches),'noInput':True});continue
  assert ax.text(matches[0],'AXRole')=='AXWindow'
  out.append({'CG':w,'AX':scan(ax,matches[0])})

  query=globals().get('UI_REQUEST') or {}
  assert set(query)<= {'inspectPDF'} and query.get('inspectPDF',False) in (True,False)
  if query.get('inspectPDF'):
   item=out[-1]
   if txt(ax,matches[0],'AXTitle')!=P['pdfTarget']['noteTitle']:
    item['PDFInspection']={'status':'EXACT_PDF_NOTE_NOT_SELECTED','noInput':True}
   else:
    pdf_bind(ax)
    targets=[row for row in item['AX'] if row['role']=='AXTextArea' and row.get('description')=='Note' and row.get('subrole')!='AXSecureTextField']
    if len(targets)!=1:
     item['PDFInspection']={'status':'EXACT_NOTE_TEXTAREA_NOT_UNIQUE','count':len(targets),'noInput':True}
    else:
     try:
      target,ownedPath=pdf_owned_node(ax,matches[0],targets[0]['path'],allowExactNote=True)
      item['PDFOwnedPath']=ownedPath
      report,_=pdf_inspect(ax,matches[0],w,target,targets[0]['path'])
      assert len(json.dumps(report).encode())<=65536,'Targeted PDF metadata limit; no absent-link claim'
      item['PDFInspection']=report
     except (AssertionError,ValueError,TypeError) as ex:
      item['PDFInspection']={'status':'TARGETED_QUERY_INCOMPLETE','error':str(ex),'noInput':True}
assert out,{'ownCG':own,'unsettled':observed}
existing=list(E.glob('UI-OBSERVATION-*.json'));seq=len(existing)+1;assert seq<=24
shots=[]
for i,item in enumerate(out):
 p=E/('UI-OBSERVATION-%02d-WINDOW-%02d.png'%(seq,i));assert not p.exists()
 run(PRE+['/usr/sbin/screencapture','-x','-o','-l',str(item['CG']['number']),str(p)],3)
 assert p.stat().st_size<=2097152
 shots.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'windowNumber':item['CG']['number']});os.chown(p,501,20)
v={'atUTC':now(),'phase':E.name,'sequence':seq,'appPID':PID,'appPath':str(A),'launchProcessSHA256':hashlib.sha256((E/'LAUNCH-PROCESS.json').read_bytes()).hexdigest(),'frontmostPID':state['frontmostPID'],'windows':out,'unsettledOwnWindows':observed,'publicOtherWindowGeometry':[w for w in state['windows']if w['pid']!=PID],'screenshots':shots,'observerPID':os.getpid(),'observerPGID':os.getpgrp(),'finishedHelperPIDs':children,'noInput':True,'noContentOrStateChange':True}
p=E/('UI-OBSERVATION-%02d.json'%seq)
with p.open('x')as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(p,501,20)
brief=[]
for w in out:
 controls=[]
 for row in w['AX']:
  if any(row.get(k)for k in ['title','description','identifier','value']) or row['role']in('AXRow','AXOutline','AXTabGroup'):
   z={k:v for k,v in row.items()if v is not None}
   if isinstance(z.get('value'),str)and len(z['value'])>1000:z['value']=z['value'][:1000];z['valuePreviewOnly']=True
   controls.append(z)
 brief.append({'CG':w['CG'],'AXNodeCount':len(w['AX']),'controls':controls})
print(json.dumps({'observation':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'sequence':seq,'frontmostPID':state['frontmostPID'],'appPID':PID,'windows':brief,'unsettled':observed,'screenshots':shots,'fullRawAXRetained':True},ensure_ascii=False))
