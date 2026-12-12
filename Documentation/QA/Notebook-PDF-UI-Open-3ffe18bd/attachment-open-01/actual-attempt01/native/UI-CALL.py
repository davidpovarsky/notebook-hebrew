# Finite trusted in-process call wrapper; records custody even if observation/input refuses.
import pathlib,json,hashlib,datetime,os
E=pathlib.Path(UI_EVIDENCE)
assert E.name=='qa-managed-notes-pdf-open-1102-01'
mode=UI_MODE;assert mode in ('observe','input')
name='OBSERVE-OWN-UI.py' if mode=='observe'else'UI-INPUT.py'
source=E/name
expected={'OBSERVE-OWN-UI.py':'c007ba408e6d16bb52b1f06a4329700c4df96417b696bbb13890b5c71c7cd70b','UI-INPUT.py':'66f7dc2288b58062c58e22f3095a19679b52053fde02d9ee7f29c10f9ee26cd8'}
assert hashlib.sha256(source.read_bytes()).hexdigest()==expected[name]
seq=len(list(E.glob('UI-CALL-*-ENTRY.json')))+1;assert seq<=48
def mark(suffix,v):
 p=E/('UI-CALL-%02d-%s.json'%(seq,suffix))
 with p.open('x')as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
 os.chown(p,501,20)
mark('ENTRY',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'PID':os.getpid(),'PGID':os.getpgrp(),'mode':mode,'sourceSHA256':expected[name]})
ok=False;ns={'__name__':'__main__','UI_EVIDENCE':UI_EVIDENCE,'UI_REQUEST':globals().get('UI_REQUEST')}
try:
 exec(compile(source.read_text(),str(source),'exec'),ns,ns);ok=True
finally:
 mark('RETURN',{'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'PID':os.getpid(),'PGID':os.getpgrp(),'completedWithoutException':ok,'finishedHelperPIDs':ns.get('children',[]),'eachHelperStartedNewSession':True})
