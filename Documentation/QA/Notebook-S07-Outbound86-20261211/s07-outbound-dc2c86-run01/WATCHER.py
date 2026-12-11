import pathlib,time,json,hashlib,datetime,os,traceback
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-s07-outbound-dc2c86-run01');end=time.monotonic()+20
while not (E/'RUN-PROCESS.json').exists():
 if (E/'ENTRY-FAILURE.json').exists() or (E/'RUN-RESULT.json').exists():print('Native did not enter; watcher no input');raise SystemExit(0)
 assert time.monotonic()<end,'Original preflight watcher wait exhausted'
 time.sleep(.15)
r=json.loads((E/'RUN-PROCESS.json').read_text());p=E/'CONSENT-DRIVER.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='17a453e2d8939f83538ffb093f6dc35886603af5340427dd90a2f712c1d29ae9'
with (E/'WATCHER-ENTRY.json').open('x') as f:json.dump({'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'PID':os.getpid(),'PGID':os.getpgrp(),'run':r},f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(E/'WATCHER-ENTRY.json',501,20)
exec(compile(p.read_text(),str(p),'exec'),globals(),globals())
