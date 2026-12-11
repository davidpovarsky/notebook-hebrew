import pathlib,hashlib,json,os,fcntl,runpy,datetime,sys
E=pathlib.Path(__file__).parent
helper=E/'run_session15_v2.py'
assert hashlib.sha256(helper.read_bytes()).hexdigest()=='a288d1d0ec58719c300ce918ef663cc50208da0781230a3da04c71a2bb36436c'
assert os.getuid()==501
locks=[]
rc=1
try:
    for name in ['d23e592e545e6b56021efaf3.workspace.lock','531d350288f23d256d9f2e49.packages.lock']:
        p=pathlib.Path('/Users/m1/.local/state/mac-storage/locks')/name
        f=p.open('a')
        try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BaseException: f.close();raise
        locks.append(f)
    with (E/'ROOT-LOCK-ADMISSION.json').open('x') as f:
        json.dump({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':os.getpid(),'pgid':os.getpgrp(),'locks':[x.name for x in locks],'forecastSHA256':hashlib.sha256((E/'PHASE-FORECAST.json').read_bytes()).hexdigest()},f,indent=2)
    try: runpy.run_path(str(helper),run_name='__main__');rc=0
    except SystemExit as e: rc=e.code if isinstance(e.code,int) else 1;raise
finally:
    for f in reversed(locks): f.close()
    with (E/'ROOT-WRAPPER-EXIT.json').open('x') as f:
        json.dump({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':os.getpid(),'exitCode':rc,'locksReleased':True},f,indent=2)
