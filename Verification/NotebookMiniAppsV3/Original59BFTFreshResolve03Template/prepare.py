import pathlib,json,hashlib,ast,difflib,datetime,subprocess
w=pathlib.Path('/mnt/development/projects/notebook-miniapps-v3-yoav-3ebed39c')
inputs=pathlib.Path('/mnt/development/projects/notebook-miniapps-set-order-inputs-yoav-3ebed39c')
d=inputs/'ORIGINAL59-BFT-RESOLVE03-TEMPLATE01';d.mkdir(exist_ok=False)
sha=lambda b:hashlib.sha256(b).hexdigest()
originalpath=w/'Verification/NotebookMiniAppsV3/Native59NoMaintenance13DC/ENTRY-BUILD-V3-03.py'
original=originalpath.read_text();assert sha(original.encode())=='c53ac3998a1118f4a138e0f8bcc95643ea6e38132b2691e047e15a2af77d6b43'
resolvepath=w/'Verification/NotebookMiniAppsV3/Original59FreshResolve03Control/ENTRY-RESOLVE-V3-04.py'
resolve=resolvepath.read_text();assert sha(resolve.encode())=='f3cd3ea33f1419a4a15dd0a51b9a27fa6e6c693d09c593ff53ed2700b45f9097'
controller=w/'Verification/NotebookMiniAppsV3/Native59NoMaintenance13DC/run_union10_native_host.no-maintenance-v3.py'
assert sha(controller.read_bytes())=='42786b97ba36ea0b41441c3cf02bf7b4dc8bd353636c74a6d500d234a5713026'
(d/'ENTRY-BUILD-V3-03.original.py').write_text(original)
(d/'ENTRY-RESOLVE-V3-04.peer-source.py').write_text(resolve)
# Explicitly non-executable until the real resolve03/outer/current-peer receipts are bound.
new=original.replace("entry-build-v3-03","entry-build-v3-04").replace("original13dc-build-v3-03","original13dc-build-v3-04")
new=new.replace("SDK/'original-control-f871/run_union10_native_host.py'","C")
a=new.index("closures=[");b=new.index("for p,h in closures:")
new=new[:a]+"""closures=[
('__CURRENT_QUALIFIED_PEER_CLOSURE_PATH__','__CURRENT_QUALIFIED_PEER_CLOSURE_SHA256__'),
('/Users/m1/builds/notebook-native-ud73ff-daniel-3ebed39c/mac-check-attempt01/CLOSURE.json','5d88a0c3d690777ebb737f16f1edc55dfdfad4f7bdf604d6bd26620f4b09ca75')]
"""+new[b:]
fresh="""# Current graph custody must be the genuinely completed fresh resolver, not old02.
R3=H/'original59-resolve-03'
O3=H/'entry-resolve-v3-04/OUTER-PHYSICAL-READBACK.json'
assert sha(R3/'RESULT.json')=='__RESOLVE03_RESULT_SHA256__'
assert sha(R3/'PHYSICAL-CLOSURE.json')=='__RESOLVE03_PHYSICAL_SHA256__'
assert sha(O3)=='__RESOLVE03_OUTER_SHA256__'
r3=json.loads((R3/'RESULT.json').read_text());q3=json.loads((R3/'PHYSICAL-CLOSURE.json').read_text());o3=json.loads(O3.read_text())
assert r3['phase']=='resolve' and r3['state']=='RESOLVED' and r3['resolvedDependencies']==20
assert r3['controllerSHA256']=='42786b97ba36ea0b41441c3cf02bf7b4dc8bd353636c74a6d500d234a5713026'
assert q3['state']=='PHYSICALLY_CLOSED' and q3['nextPhaseEligible'] is True and q3['originalWholeSatisfied'] is True
assert q3['resultSHA256']==sha(R3/'RESULT.json') and q3['sourceAndProductsReverified'] is True
assert o3['state']=='PHYSICALLY_CLOSED' and o3['sourceClosureSHA256']==sha(R3/'PHYSICAL-CLOSURE.json')
assert o3['naturalExitCode']==0 and o3['knownControllersAndChildrenAbsentTwice'] is True
assert o3['ownFutureRAMGiB']==o3['ownFutureNewGiB']==0
"""
a=new.index("raw=subprocess.run");b=new.index("E.mkdir();")
ra=resolve.index("raw=subprocess.run");rb=resolve.index("E.mkdir();")
peer=resolve[ra:rb].replace("required=(2.5+1+peerRAM)","required=(2.5+4+peerRAM)").replace("diskRequired=(4+4+peerNEW)","diskRequired=(4+2.5+peerNEW)")
new=new[:a]+fresh+peer+new[b:]
a=new.index("ad={");b=new.index("\nap=",a)
newad="""ad={'phase':'build','agent':'agent-01487939bbb644a78cd91b7d62ec829b','createdAtUnix':now,'startByUnix':now+120,'osRAMGiB':2.5,'osDiskGiB':4,'ownRAMGiB':4,'ownNewGiB':2.5,'peerRAMGiB':peerRAM,'peerNewGiB':peerNEW,
'forecastBasis':'Original BFT4RAM/2.5NEW, settings240/BFT900/whole1440/jobs2 retained. Current joined-peer ledger is the reviewed f3 resolver ledger with only own phase budgets changed: ordinary.5/.5 plus heldSQC2.5/3 minimumone, each actual Shira2.5/4, Ayala2/2, Daniel2/3. Any unknown heavy root refuses; fresh pending-phase lease and owner evidence must also be bound before entry. The historical extra archive forecast is not assumed to be a standing allocation; a real current archive phase must be added explicitly. OldOtz preboot qualification binds only its historical futureNEW0; no foreign lease or retained bytes are changed. Source custody is fresh resolve03 original whole completion plus independently returned outer, never old02 cache custody. No current source/SDK/pin/guard/Native floor changes.',
'sourceCustodyReceipt':str(R3/'PHYSICAL-CLOSURE.json'),'sourceCustodyReceiptSHA256':sha(R3/'PHYSICAL-CLOSURE.json'),
'resolvedInputs':{'resultSHA256':sha(R3/'RESULT.json'),'newResolveRequired':False},
'swiftpmMirrorConfig':None,'swiftpmMirrorSHA256':None,'joinedPeerRoots':joined,'actualCensusAt':m.utc(),'actualPreflightMemory':mem,'actualPreflightDiskBytes':free,
'qualifiedPeerClosures':[{'path':p,'sha256':h} for p,h in closures],
'historicalOtzFutureOnlyQualification':{'path':str(oq),'sha256':sha(oq),'rootCommit':'f56dcfd7fdb2228000998e8fa775f5983c19d343'},
'freshResolveOuterReceipt':str(O3),'freshResolveOuterReceiptSHA256':sha(O3),
'queue':'P2 Archive separate; no native successor reservation'}
"""
new=new[:a]+newad.rstrip()+new[b:]
assert new.count("'--resolver-attempt','2'")==1
new=new.replace("'--resolver-attempt','2'","'--resolver-attempt','3'")
new="raise RuntimeError('UNBOUND TEMPLATE: fresh resolve03 and current peer physical receipts have not been bound; do not execute')\n"+new
t=ast.parse(new)
def advalue(s):
 t=ast.parse(s)
 return next(n.value for n in t.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='ad' for x in n.targets))
oldad=advalue(original);nad=advalue(new)
oldkeys=[k.value for k in oldad.keys];newkeys=[k.value for k in nad.keys]
assert 'resolvedInputs' not in oldkeys and 'resolvedInputs' in newkeys
nested=nad.values[newkeys.index('resolvedInputs')]
assert [k.value for k in nested.keys]==['resultSHA256','newResolveRequired']
assert isinstance(nested.values[1],ast.Constant) and nested.values[1].value is False
assert all(k not in newkeys for k in ['lateResolvePhysicalQualification','lateQualificationOuterReceipt','lateQualificationOuterReceiptSHA256'])
suffix="start=time.monotonic();m.EV=E;"
assert new[new.index(suffix):]==original[original.index(suffix):]
restoredpeer=peer.replace("required=(2.5+4+peerRAM)","required=(2.5+1+peerRAM)").replace("diskRequired=(4+2.5+peerNEW)","diskRequired=(4+4+peerNEW)")
assert restoredpeer==resolve[ra:rb]
assert "['resolvedInputs']['resultSHA256']" in controller.read_text() and "['resolvedInputs']['newResolveRequired'] is False" in controller.read_text()
required=['__CURRENT_QUALIFIED_PEER_CLOSURE_PATH__','__CURRENT_QUALIFIED_PEER_CLOSURE_SHA256__','__RESOLVE03_RESULT_SHA256__','__RESOLVE03_PHYSICAL_SHA256__','__RESOLVE03_OUTER_SHA256__']
assert all(new.count(x)==1 for x in required)
assert isinstance(t.body[0],ast.Raise)
p=d/'ENTRY-BUILD-V3-04.UNBOUND.py.in';p.write_text(new)
diff=''.join(difflib.unified_diff(original.splitlines(True),new.splitlines(True),fromfile='ENTRY-BUILD-V3-03.original.py',tofile=p.name))
(d/'ENTRY-DELTA.patch').write_text(diff)
binding={'schema':1,'status':'UNBOUND_SOURCE_PREPARATION_ONLY','preparedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'actualMacAllocation':{'RAMGiB':0,'NEWGiB':0},'originalEntrySHA256':sha(original.encode()),'templateSHA256':sha(new.encode()),'originalControllerSHA256':sha(controller.read_bytes()),'originalCloserSHA256':'34501118f5a272e7ceca93acadf6cc21dfb5f34729c9cc479c4a24e076cb5db6','sourceSHA':'13dcbbf42c4d30126716c17632b8866a6dc2ccee','hostSourceSHA':'4ace59ad94b5a31a29b396b3a99d4abbfa1a0f8b','currentPeerSourceEntrySHA256':sha(resolve.encode()),'unboundValues':required,'reasonForSourceDelta':'Existing BFT entry omitted required resolvedInputs and still pointed to physically absent historical resolved02 caches. Current source must use genuine normal fresh resolve03 custody.','unchanged':['original controller42786 and closer345011 bytes','private no-maintenance helpera8fb and installed global612 source','SDK13dc and host4ace','APP20 lock and all20 revisions','original BFT4RAM/2.5NEW and OS2.5RAM/4NEW','settings240/BFT900/whole1440/jobs2','original native floor8GiB and Native59/mounted14 prerequisites','entire original post-submit lifecycle/closure suffix'],'currentMinimumWithHeldSQC':{'RAMGiB':9.5,'NEWGiB':10},'withShiraActive':{'RAMGiB':12,'NEWGiB':14},'beforeBinding':['Read actual fresh resolve03 RESULT and standard PHYSICAL-CLOSURE; both original whole deadline and nextPhaseEligible must be true','Qualify its outer controller/children with original lifetime-aware two observations and actual natural exit0, and bind exact outer receipt','Read current peer active/pending/returned scopes and leases; update the concrete peer closure tuple and forecast if necessary','Verify actual cache paths/20 pins/clean HEADs/workspace state in original controller; no warm credit from prior02','Generate a separate bound successor with exact receipt digests, preserve this UNBOUND template, then review the narrow binding delta','Only after fresh resource/peer admission may one original BFT enter'],'noDispatch':True,'noAppleRun':True}
(d/'BINDING-CONTRACT.json').write_text(json.dumps(binding,ensure_ascii=False,indent=2)+'\n')
checks={'schema':1,'status':'SOURCE_BINDING_CHECK_PASS_NOT_APPLE','checks':{'oldEntryMissingRequiredResolvedInputs':True,'newEntryHasBothOriginalRequiredKeys':True,'normalResolve3NoLateFlag':True,'all5PendingBindingsExplicit':True,'sourcePrefixHasUnconditionalUnboundRaise':True,'originalPostSubmitSuffixByteExact':True,'currentPeerBlockExactAfterOnlyOwnBudgetSubstitutions':True,'originalControllerAndCloserUntouched':True,'astParsedOnly':True},'actualResolve':'NOT_ENTERED','actualBFT':'NOT_ENTERED','actualNative':'NOT_RUN','templateSHA256':sha(new.encode())}
(d/'SOURCE-CHECK.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n')
(d/'prepare.py').write_bytes(pathlib.Path(__file__).read_bytes())
print(json.dumps({'directory':str(d),'template':p.name,'templateBytes':len(new.encode()),'templateSHA256':sha(new.encode()),'diffLines':len(diff.splitlines()),'bindingSHA256':sha((d/'BINDING-CONTRACT.json').read_bytes()),'sourceCheckSHA256':sha((d/'SOURCE-CHECK.json').read_bytes()),'status':'UNBOUND_SOURCE_ONLY','missingOriginalKeyFound':'resolvedInputs','currentMacAllocation':0},ensure_ascii=False))
