import pathlib,json,hashlib,datetime,os,runpy
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual175-firstbatch-04')
p=E/'CONSENT-DRIVER.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='0f7a8b867ebf363948a9a04ab31d8460136dfe7e4a29bedab1f1240fb2ee4f73'
v={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'observationSHA256':'8cff6dddb03417cbf459e226d0961d3172af780d75201b819b8a7e64fb53ebab','reviewedScreenshotSHA256':'ba3178d17a60025e1ac7b9671295f3c12eef3515dfb28a922b9f87967436aea7','nativeRunSHA256':'47eb2e3544f41d6d2ecd9312b687a2f12accc3e04be1243b203dd728f9290c14','nativeUUID':'F6041994-99B3-4FC9-BFDA-F5500C6CB23A','reviewedActualImageAndFullText':True,'ordinaryPermissionForExactSyntheticDataAndQAApp':True,'buttonLabel':'Allow Once','reason':'Actual current Privacy image and full AX text request sharing exactly3 synthetic Notes and1 text item with Notebook for the exact F604 workflow. All3 visible titles are the scoped edd324e7 PDF, Hebrew/image and English table fixtures. Current app PID/path/source and11 graph routes bind the target to QA. The prepared manifest text derives from those same3 source notes; this is ordinary one-time sharing within the explicitly authorized importOnly/batch1 sync, with no external recipient or global permission.'}
q=E/'CONSENT-REVIEW-01.json'
with q.open('x') as f:json.dump(v,f,indent=2,ensure_ascii=False);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(q,501,20)
runpy.run_path(str(p),run_name='__main__')
