import os,json,time,jwt,urllib.request,urllib.parse,urllib.error,datetime,sys
from pathlib import Path
from release_config import release_context
sha=sys.argv[1]
root, VERSION, BUILD = release_context(sha)
assert len(sha)==40 and all(c in "0123456789abcdef" for c in sha)
now=int(time.time())
token=jwt.encode({"iss":os.environ["ASC_ISSUER_ID"],"iat":now-10,"exp":now+300,"aud":"appstoreconnect-v1"},Path(os.environ["ASC_KEY_PATH"]).read_text(),algorithm="ES256",headers={"kid":os.environ["ASC_KEY_ID"],"typ":"JWT"})
def api(path,params=None):
 url="https://api.appstoreconnect.apple.com/v1/"+path
 if params:url+="?"+urllib.parse.urlencode(params)
 req=urllib.request.Request(url,headers={"Authorization":"Bearer "+token})
 try:
  with urllib.request.urlopen(req,timeout=30) as r:return json.load(r)
 except urllib.error.HTTPError as e:
  return {"requestError":{"status":e.code,"response":e.read(4000).decode("utf-8","replace")}}
data=api("builds",{"filter[app]":"6840483652","filter[version]":BUILD,"include":"preReleaseVersion","limit":"10"})
versions={x["id"]:x.get("attributes",{}).get("version") for x in data.get("included",[])}
assert "requestError" not in data, data
rows=[]
for b in data.get("data",[]):
 a=b["attributes"];v=b.get("relationships",{}).get("preReleaseVersion",{}).get("data",{}).get("id")
 row={"id":b["id"],"build":a.get("version"),"version":versions.get(v),"state":a.get("processingState"),"uploaded":a.get("uploadedDate"),"expired":a.get("expired"),"usesNonExemptEncryption":a.get("usesNonExemptEncryption")}
 if a.get("processingState")=="VALID":
  row["betaGroups"]=api("betaGroups",{"filter[builds]":b["id"],"limit":"100"})
  row["internalGroupBuilds"]=api("betaGroups/87e4847f-6797-4b45-af74-739901d9e8df/builds",{"limit":"200","fields[builds]":"version,processingState,expired"})
  row["betaBuildDetails"]=api("builds/"+b["id"]+"/buildBetaDetail")
 rows.append(row)
uploads_response=api("apps/6840483652/buildUploads",{"limit":"100"})
assert "requestError" not in uploads_response, uploads_response
uploads=[{"id":b["id"],"version":b["attributes"].get("cfBundleShortVersionString"),"build":b["attributes"].get("cfBundleVersion"),"state":b["attributes"].get("state"),"uploaded":b["attributes"].get("uploadedDate")} for b in uploads_response.get("data",[]) if b["attributes"].get("cfBundleVersion")==BUILD]
out={"uploads":uploads,"checkedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sourceSHA":sha,"appId":"6840483652","builds":rows}
folder=root/"validation"/sha[:12]
folder.mkdir(parents=True,exist_ok=True)
(folder/("asc-observation-"+datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")+".json")).write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
print(json.dumps(out,ensure_ascii=False))
