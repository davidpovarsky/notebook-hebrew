import pathlib,time,json,datetime,runpy,hashlib,ctypes,os
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-session6d04-recovery-control-run-04')
assert hashlib.sha256((E/'CONSENT-DRIVER.py').read_bytes()).hexdigest()=='cbe8cd294967076ccf0c86695b0244c0bd3fb742583f1513949df387e7c5b610'
ax=ctypes.CDLL('/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices');ax.AXIsProcessTrusted.restype=ctypes.c_bool;assert bool(ax.AXIsProcessTrusted())
end=time.monotonic()+20
while not (E/'RUN-PROCESS.json').exists() and time.monotonic()<end:
 if (E/'ENTRY-FAILURE.json').exists() or (E/'RUN-RESULT.json').exists() or (E/'NOT-ADMITTED-CAPACITY.json').exists():
  print(json.dumps({'observerNotEntered':'native0 or already completed','noInput':True}),flush=True);raise SystemExit(0)
 time.sleep(.2)
if not (E/'RUN-PROCESS.json').exists():
 print(json.dumps({'observerNotEntered':'bounded native entry wait expired','noInput':True}),flush=True);raise SystemExit(0)
r=json.loads((E/'RUN-PROCESS.json').read_text());print(json.dumps({'actualNativeEntry':r,'observerPID':os.getpid(),'observerPGID':os.getpgrp()}),flush=True)
if (E/'RUN-RESULT.json').exists():
 print(json.dumps({'observerNotEntered':'native already finalized','noInput':True}),flush=True);raise SystemExit(0)
runpy.run_path(str(E/'CONSENT-DRIVER.py'),run_name='__main__')
