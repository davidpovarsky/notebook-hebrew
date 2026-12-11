# Finite trusted in-process call wrapper; records custody even if observation/input refuses.
import pathlib,json,hashlib,datetime,os
E=pathlib.Path(UI_EVIDENCE)
assert E.name in ('qa-s07-outbound-claim-recovery-03',)
mode=UI_MODE;assert mode in ('observe','input')
name='OBSERVE-OWN-UI.py' if mode=='observe'else'UI-INPUT.py'
source=E/name
expected={'OBSERVE-OWN-UI.py':'15dbee70c6e95c8bae2c216f23fd32c26afe6689bc64bac157e67a2cbd716939','UI-INPUT.py':'45cacf6799a47997ca1866ab170dad7844fcf902c7be9bb48bcd3e514129cfae'}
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
