import pathlib,json,hashlib,datetime,os,runpy
E=pathlib.Path('/Users/m1/builds/notebook-sync-quality-d2f85ca0/fixtures/mac-qa-edd324e7-2d29-453a-8f02-740d0aff92e7/notes-evidence/qa-manual175-firstbatch-03')
p=E/'ALLOW-QUALIFIED-PROMPT.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='646d02bc28524467511e24552a12de46aa3963bd16ba27df2fec6bd9c812d0ad'
review={'atUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'observationSHA256':'d1b682e30ac0eb4d365a881126137bf3076f16219402ebbd9b5390f50ee8d9dc','reviewedActualCurrentImageAndText':True,'exactOwnedF604AndQATargetQualified':True,'currentQARouteIdentityQualified':True,'nativeUUID':'F6041994-99B3-4FC9-BFDA-F5500C6CB23A','nativeCLI_PID':39200,'qaAppPID':39195,'buttonTitle':'Allow','buttonTextAttribute':'AXDescription','windowNumber':5391,'reviewedScreenshotSHA256':'791e36764df53009abf2143df87fb9e7c15d1c3b1b4485553057d8cda1d458fc','visibleTargetLabel':'Notebook','rootAdmissionSHA256':'eaea9fada695f5add400f83d98a097146a5d6b803d96b22979f619d142ff2afe','independentIdentityReviewSHA256':'812a521d8719b08b68d8ce754923867e310c96d68e35b5e5d1436cd7857a2d00'}
q=E/'OPERATOR-PROMPT-REVIEW.json'
with q.open('x') as f:json.dump(review,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
os.chown(q,501,20)
runpy.run_path(str(p),run_name='__main__')
