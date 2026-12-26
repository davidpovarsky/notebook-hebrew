import os,sys,json,pathlib,datetime,subprocess,plistlib,hashlib,fnmatch
from release_config import release_context, check_app_entitlements
sha=sys.argv[1]
r, VERSION, BUILD = release_context(sha)
team=os.environ["APPLE_TEAM_ID"];identity=os.environ["APPLE_CODESIGN_SHA1"]
k=pathlib.Path.home()/"Library/Keychains/apple-signing.keychain-db"
ids=subprocess.check_output(["/usr/bin/security","find-identity","-v","-p","codesigning",str(k)],text=True)
assert identity in ids, "Expected installed identity not valid"
default_ids=subprocess.check_output(["/usr/bin/security","find-identity","-v","-p","codesigning"],text=True)
export_identity_visible=identity.lower() in default_ids.lower()
rows=[]
for p in sorted((r/"provisioning-appstore").glob("com.davidpovarsky.NotebookHebrew*.mobileprovision")):
 raw=subprocess.check_output(["/usr/bin/openssl","cms","-verify","-noverify","-inform","DER","-in",str(p)],stderr=subprocess.DEVNULL)
 profile=plistlib.loads(raw);bid=p.stem
 assert profile["TeamIdentifier"]==[team]
 assert profile["ExpirationDate"].replace(tzinfo=datetime.timezone.utc)>datetime.datetime.now(datetime.timezone.utc)
 assert identity.lower() in [hashlib.sha1(c).hexdigest() for c in profile["DeveloperCertificates"]]
 ent=profile["Entitlements"]; required=plistlib.loads((r/"required-entitlements"/(bid+".plist")).read_bytes())
 if bid=="com.davidpovarsky.NotebookHebrew":check_app_entitlements(required)
 assert fnmatch.fnmatchcase(team+"."+bid,ent["application-identifier"])
 def allowed(needed,provided):
  if isinstance(needed,list):return all(any(allowed(n,p) for p in provided) for n in needed)
  if isinstance(needed,str) and isinstance(provided,str):return fnmatch.fnmatchcase(needed,provided)
  return needed==provided
 for key,value in required.items():
  assert key in ent and allowed(value,ent[key]), (bid,key,"entitlement mismatch")
 rows.append({"bundleID":bid,"profileName":profile["Name"],"expires":profile["ExpirationDate"].isoformat(),"validIdentityMatched":True,"requiredEntitlementsAllowed":True})
assert len(rows)==5, len(rows)
out={"sourceSHA":sha,"checkedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"team":team,"identityValidInInstalledKeychain":True,"defaultKeychainSearchIdentityVisible":export_identity_visible,"exportRequiresExistingGUIContext":not export_identity_visible,"profiles":rows}
p=r/"validation"/sha[:12]/"signing-preflight.json";p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2)+"\n");print(json.dumps(out))
