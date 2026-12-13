import pathlib, subprocess, json, hashlib, os, signal, time, shutil, datetime
P=pathlib.Path('/mnt/development/projects/notebook-miniapps-set-order-yoav-3ebed39c')
E=pathlib.Path('/mnt/development/projects/notebook-miniapps-set-order-inputs-yoav-3ebed39c')
S=pathlib.Path('/mnt/development/projects/notebook-sdk621-yoav-v3-3ebed39c/Vendor/HanlinSDK')
C='621ab8ce82f122063c0c879219cfa1b1d93fd229'
SWIFT='/mnt/development/tools/swift-6.4.3-RELEASE-ubuntu24.04/usr/bin/swiftc'
A=E/'source-comparison01'
def sha(b): return hashlib.sha256(b).hexdigest()
def write(p,v): p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def git(path): return subprocess.check_output(['git','show',C+':'+path],cwd=S,timeout=15)
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=P,text=True).strip()=='dce965bcdb26c13cdae14708fbf801f844c4694f'
before=(E/'NotebookInlineMiniApps.before.swift').read_bytes()
after=(E/'NotebookInlineMiniApps.after.swift').read_bytes()
assert sha(before)=='159f4579d9f79d8990fe9de4ae5c96d5eac3a16f71a503fcda7d44bfa56118ee'
assert sha(after)=='898d960eb28f1a01c743bf75795a059c50aa5778bcf47603f6066a43b68b029d'
assert (P/'Packages/NotebookHanlinMiniApps/Sources/NotebookInlineMiniApps/NotebookInlineMiniApps.swift').read_bytes()==after
mem=next(int(x.split()[1])*1024 for x in pathlib.Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'))
free=shutil.disk_usage(E).free
assert mem >= 3*1024**3 and free>=int(2.2*1024**3),(mem,free)
A.mkdir()
write(A/'ENTRY.json',{'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceBase':'dce965bcdb26c13cdae14708fbf801f844c4694f','sdkSource':C,'availableRAMBytes':mem,'diskFreeBytes':free,'ownForecastRAMBytes':1024**3,'ownForecastNewBytes':int(.2*1024**3),'macAllocation':0,'scope':'Portable exact source comparison; no Apple/native/package acceptance'})
profilePath='Packages/HanlinPresentationSDK/Sources/HanlinPresentationKit/PresentationProfile.swift'
definitionPath='Packages/HanlinPresentationSDK/Sources/HanlinPresentationKit/HanlinComponentDefinition.swift'
profile=git(profilePath); definitions=git(definitionPath)
assert sha(profile)=='4ec72603c1e300e4551faf24073e3c62807b16877b2070c29712397ea141e3f4'
assert sha(definitions)=='8e71d75966cda8b7d0133cf6f9959f03908a7f0baba5892d3087c6b9d76b5b23'
start=profile.index(b'public enum OpenUIRenderTarget:')
end=profile.index(b'\n}',start)+2
render=profile[start:end]
start=definitions.index(b'public struct HanlinComponentAccessibilityRequirements:')
end=definitions.index(b'public enum HanlinComponentMetadataError:',start)
types=definitions[start:end]
harness="\nenum CheckFailure: Error { case unexpectedShape }\nlet keys = [\"platforms\", \"renderTargets\", \"requiredHostCapabilities\", \"accessibility.requiredBehaviors\"]\nfunc requirementValues() throws -> [String: Any] {\n    let requirements = HanlinComponentRequirements(\n        platforms: [.iOS, .macOS], renderTargets: [.react, .swiftui],\n        width: .containerWidth,\n        accessibility: .init(labelSource: .hostProvided, requiredBehaviors: [.dynamicType, .rightToLeft]),\n        requiredHostCapabilities: [\"filesystem.read\", \"network\"])\n    guard let values = try JSONSerialization.jsonObject(with: JSONEncoder().encode(requirements)) as? [String: Any] else { throw CheckFailure.unexpectedShape }\n    return values\n}\nfunc list(_ object: [String: Any], _ key: String) throws -> [String] {\n    let result: Any?\n    if key == \"accessibility.requiredBehaviors\" {\n        result = (object[\"accessibility\"] as? [String: Any])?[\"requiredBehaviors\"]\n    } else { result = object[key] }\n    guard let values = result as? [String], values.count == 2 else { throw CheckFailure.unexpectedShape }\n    return values\n}\nfunc replacing(_ object: [String: Any], _ key: String, _ values: [String]) throws -> [String: Any] {\n    var result = object\n    if key == \"accessibility.requiredBehaviors\" {\n        guard var a = object[\"accessibility\"] as? [String: Any] else { throw CheckFailure.unexpectedShape }\n        a[\"requiredBehaviors\"] = values\n        result[\"accessibility\"] = a\n    } else { result[key] = values }\n    return result\n}\nfunc envelope(_ requirements: [String: Any], state: [String] = [\"z\", \"a\", \"z\"]) -> [String: Any] {\n    [\"snapshot\": [\"profile\": [\"catalogs\": [[\"componentDefinitions\": [[\"requirements\": requirements]]]]], \"values\": [\"ordered\": state]]]\n}\nfunc compared(_ value: [String: Any]) throws -> Data {\n    try JSONSerialization.data(withJSONObject: NotebookInlineMiniApps.normalizedJSON(value), options: [.sortedKeys, .withoutEscapingSlashes])\n}\nvar results: [[String: Any]] = []\nfunc check(_ identity: String, _ passed: Bool) {\n    results.append([\"identity\": identity, \"passed\": passed])\n}\nlet original = try requirementValues()\nlet originalBytes = try compared(envelope(original))\nfor key in keys {\n    let values = try list(original, key)\n    check(\"set-order:\\(key)\", try compared(envelope(replacing(original, key, Array(values.reversed())))) == originalBytes)\n}\nfor key in keys {\n    let values = try list(original, key)\n    check(\"duplicates-preserved:\\(key)\", try compared(envelope(replacing(original, key, values + [values[0]]))) != originalBytes)\n}\ncheck(\"user-state-order-preserved\", try compared(envelope(original, state: [\"a\", \"z\", \"z\"])) != originalBytes)\nvar future = original\nfuture[\"futureOrderedValues\"] = [\"z\", \"a\"]\nlet futureBytes = try compared(envelope(future))\nfuture[\"futureOrderedValues\"] = [\"a\", \"z\"]\ncheck(\"unknown-requirements-order-preserved\", try compared(envelope(future)) != futureBytes)\nlet nfc = \"caf\\u{00e9}\", nfd = \"cafe\\u{0301}\"\nlet composed = try compared(envelope(replacing(original, \"requiredHostCapabilities\", [nfc, \"network\"])))\nlet decomposed = try compared(envelope(replacing(original, \"requiredHostCapabilities\", [nfd, \"network\"])))\ncheck(\"utf8-content-preserved\", nfc == nfd && !nfc.utf8.elementsEqual(nfd.utf8) && composed != decomposed)\nlet passed = results.filter { $0[\"passed\"] as? Bool == true }.count\nlet result: [String: Any] = [\"kind\": \"portable-original-source-comparison\", \"nativeApple\": false, \"passed\": passed, \"failed\": results.count - passed, \"cases\": results]\nlet bytes = try JSONSerialization.data(withJSONObject: result, options: [.sortedKeys])\nprint(String(decoding: bytes, as: UTF8.self))\nexit(passed == results.count ? 0 : 1)\n".encode()
records=[]
def run(phase,cmd,limit):
    r={'phase':phase,'command':cmd,'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'timeoutSeconds':limit}
    phaseDir=A/phase;phaseDir.mkdir()
    write(phaseDir/'PLANNED.json',r)
    with (phaseDir/'stdout.log').open('wb') as out,(phaseDir/'stderr.log').open('wb') as err:
        t=time.monotonic();p=subprocess.Popen(cmd,cwd=A,stdout=out,stderr=err,start_new_session=True)
        r.update(pid=p.pid,pgid=p.pid)
        write(phaseDir/'ENTRY.json',r)
        try: r['exitCode']=p.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            r['timedOut']=True
            os.killpg(p.pid,signal.SIGTERM)
            try:r['exitCode']=p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid,signal.SIGKILL);r['exitCode']=p.wait(timeout=5)
        r['durationSeconds']=time.monotonic()-t
    try:os.killpg(p.pid,0);r['ownedProcessGroupAbsent']=False
    except ProcessLookupError:r['ownedProcessGroupAbsent']=True
    for log in ['stdout.log','stderr.log']:
        b=(phaseDir/log).read_bytes();r[log]={'size':len(b),'sha256':sha(b)}
    write(phaseDir/'RESULT.json',r);records.append(r)
    return r
run('toolchain',[SWIFT,'--version'],15)
sources=[]
for variant,body in [('before',before),('after',after)]:
    st=body.index(b'    private static let setPaths')
    en=body.index(b'    /// Only the preview',st)
    normalizer=body[st:en]
    text=b'import Foundation\nimport Glibc\n\n'+render+b'\n\n'+types+b'\nenum NotebookInlineMiniApps {\n'+normalizer+b'}\n'+harness
    src=A/(variant+'.swift');src.write_bytes(text)
    sources.append({'variant':variant,'consumerFileSHA256':sha(body),'normalizerExcerptSHA256':sha(normalizer),'generatedSourceSHA256':sha(text),'generatedSourceSize':len(text)})
    result=run('compile-'+variant,[SWIFT,'-module-cache-path',str(A/'module-cache'),str(src),'-o',str(A/variant)],90)
    if result['exitCode']!=0: raise RuntimeError('compile failure '+variant)
    run('compare-'+variant,[str(A/variant)],20)
comparisons={v:json.loads((A/('compare-'+v)/'stdout.log').read_text()) for v in ['before','after']}
assert comparisons['before']['passed']==7 and comparisons['before']['failed']==4
assert comparisons['after']['passed']==11 and comparisons['after']['failed']==0
assert all(r['ownedProcessGroupAbsent'] for r in records)
manifest={'sdkCommit':C,'sdkInputs':[{'path':profilePath,'sha256':sha(profile)},{'path':definitionPath,'sha256':sha(definitions)}],'renderTargetExcerptSHA256':sha(render),'componentTypesExcerptSHA256':sha(types),'harnessSHA256':sha(harness),'sources':sources}
write(A/'SOURCE-BINDING.json',manifest)
summary={'kind':'portable-original-source-comparison','nativeApple':False,'before':comparisons['before'],'after':comparisons['after'],'actualExitCodes':{r['phase']:r['exitCode'] for r in records},'allOwnedGroupsAbsent':True,'nativeTests':'2 methods authored; NOT_RUN','sourceBindingSHA256':sha((A/'SOURCE-BINDING.json').read_bytes())}
write(A/'RESULT.json',summary)
print(json.dumps({'root':str(A),'resultSHA256':sha((A/'RESULT.json').read_bytes()),'result':summary},ensure_ascii=False))
