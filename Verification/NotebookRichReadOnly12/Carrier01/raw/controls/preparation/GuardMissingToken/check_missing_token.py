import importlib.util,pathlib,sys,json,os,hashlib,datetime
p=pathlib.Path(sys.argv[1]);root=pathlib.Path(sys.argv[2]);assert not os.environ.get("GH_TOKEN")
spec=importlib.util.spec_from_file_location("original_route_guard",p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);g=m.RouteGuard(root)
try:
 g.require_clear("missing-real-workflow-token")
 raise AssertionError("missing real token was incorrectly accepted")
except Exception as error:
 assert g.failure is not None and g.records and g.records[-1]["exitCode"]==1
 assert g.records[-1]["waited"] is True and not g.records[-1]["clear"]
 g.end_work();assert g.summary()["observerJoined"]
 result={"at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"status":"PASS_MISSING_TOKEN_REFUSED","python":sys.version,"guardSHA256":hashlib.sha256(p.read_bytes()).hexdigest(),"actualErrorType":type(error).__name__,"guardSummary":g.summary(),"HTTPRequests":0,"Apple": "NOT_RUN","Native":"NOT_RUN"}
 (root/"RESULT.json").write_text(json.dumps(result,indent=2)+"\n");print(json.dumps(result))
