from pathlib import Path
import os,json,hashlib,datetime,sys
Q=Path('/mnt/development/projects/notebook-apple-evidence-delivery-3ffe18bd/Documentation/QA/Notebook-Mac1-1102-Release-3ffe18bd/mac2-unsigned-release-route-01/cache-copy-02')
B=Path('/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd')
C=B/'stable-release-1102-mac2-archive-copy-02-control'
E=B/'stable-release-1102-mac2-archive-copy-02'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(Q/'RUN-CACHE-COPY.prepared.py')=='a1b73bd2e0dcc71b3725f5e934d3274e92ec8b3d8b648436aaea90b6b50dae08'
assert sha(Q/'PLAN.archive-cache-copy.prepared.json')=='ad85cbab5abf6c663b403f9e66ad68bf4c4ea9cbf11a3cfc259c556a9060d112'
assert sha(Q/'archive_cache_copy.py')=='dd931ea0e73e77b8d2d53108aed38eac9101c55d5e852c9dac0579bf1eff3717'
assert not os.path.lexists(C) and not os.path.lexists(E)
utc=datetime.datetime.now(datetime.timezone.utc)
window=datetime.datetime.fromisoformat('2026-12-12T05:40:52.752+00:00')
assert utc<window,'Fresh MainA finite copy window expired before any dispatch'
peerGCP=2*1024**2
st=os.statvfs(B);free=st.f_bavail*st.f_frsize
assert free>=112*1024**2+peerGCP,('Original GCP entry floor plus conservatively reserved metadata',free)
ad=json.loads((Q/'ADMISSION.example.json').read_bytes())
ad.update(rootAllocationConfirmed=True,rootAdmissionReference='Root delegated one exact 7bc80 copy02; fresh MainA msg-080b87d1566c4c318ff53d0478250edb; no Archive successor',startByUTC=min(utc+datetime.timedelta(seconds=30),window).isoformat(),absoluteDeadlineUTC=(utc+datetime.timedelta(seconds=120)).isoformat(),peerAdditionalGCPBudgetBytes=peerGCP,GCPPeerScopeReference='Fresh statvfs plus conservative 2MiB concurrent small metadata; no resident payload, original 16MiB own metadata and96MiB reserve retained')
ad['hosts']['import'].update(peerAdditionalBudgetBytes=813694976+536870912,peerAdditionalRAMBytes=3221225472+536870912,joinedProducerPIDs=[],operatingDiskMarginBytes=6442450944,operatingRAMMarginBytes=2684354560,currentPeerEvidenceReference='MainA msg-080b87d1566c4c318ff53d0478250edb; Main149 FULL60de6809/C312 FULLd37c; OTHER upper3GiBRAM813694976B NEW plus ordinary.5/.5; any newly observed compiler still refuses')
assert ad['hosts']['import']['operatingDiskMarginBytes']+ad['hosts']['import']['peerAdditionalBudgetBytes']+134217728==7927234560
assert ad['hosts']['import']['operatingRAMMarginBytes']+ad['hosts']['import']['peerAdditionalRAMBytes']+268435456==6710886400
C.mkdir(mode=0o700)
raw=(json.dumps(ad,indent=2)+'\n').encode();p=C/'ADMISSION.actual.json'
with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
entry={'atUTC':utc.isoformat(),'rootReference':ad['rootAdmissionReference'],'admissionSHA256':hashlib.sha256(raw).hexdigest(),'deadlineUTC':ad['absoluteDeadlineUTC'],'GCPFreeBytes':free,'operatorSHA256':sha(Q/'RUN-CACHE-COPY.prepared.py'),'controllerPID':os.getpid(),'controllerPGID':os.getpgrp(),'MacEntryNotYetObserved':True}
with (C/'DISPATCH.json').open('x') as f:json.dump(entry,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
print(json.dumps({'phase':'ONE_COPY02_DISPATCH','entry':entry}),flush=True)
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.execv('/usr/bin/python3',['/usr/bin/python3',str(Q/'RUN-CACHE-COPY.prepared.py'),str(p),str(E)])
