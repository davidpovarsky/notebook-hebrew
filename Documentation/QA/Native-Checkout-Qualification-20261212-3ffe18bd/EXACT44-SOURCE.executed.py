import os,stat,time,datetime,hashlib,json,socket,signal
EXPECTED=json.loads("[{\"name\":\"ADMISSION.stage.example.json\",\"bytes\":775,\"sha256\":\"76da5e5547d5ffbe18d34c39e7e9cb0f9198555f604ac540bd40b2bfaaffd045\"},{\"name\":\"before/FILE-STAGE-PHYSICAL-SOURCE.py\",\"bytes\":2107,\"sha256\":\"560a74e14ff05e763133fdcbe048ac3a19358746399e3aeec51fc8a249e71d3d\"},{\"name\":\"before/FILE-STAGE-SOURCE.py\",\"bytes\":57806,\"sha256\":\"329a2b4319789a61ca12df814ec01f242aa45b1056c5fc2b6d07d0ebdc3412bb\"},{\"name\":\"before/RUN-FILE-STAGE.prepared.py\",\"bytes\":11208,\"sha256\":\"8481383f4169c67aabd9e2fea8b14ee1a23075e122e51e3a5750418cfcf0e28a\"},{\"name\":\"EXECUTION-BINDING.json\",\"bytes\":12110,\"sha256\":\"3047c8d0a201f5e67a069a7d42393777e34e1614c50ccbb79a6f1239c9109cac\"},{\"name\":\"FILE-STAGE-ENTRY.template.py\",\"bytes\":9616,\"sha256\":\"e55c3a6f59d3dedf18a999fda69eb5ee4fc2728d91ad5b220084177388ab57db\"},{\"name\":\"inputs/F-ATTACH24/A01.png\",\"bytes\":175,\"sha256\":\"ec5ba3096bffe52f4fc0bd137d274528e41f68588be95c0ed7159fd25d48f413\"},{\"name\":\"inputs/F-ATTACH24/A02.png\",\"bytes\":180,\"sha256\":\"52337214fffb1cfb3c47e0051b0bc3c19337e98b70e4ddc411f99efc8e771d0d\"},{\"name\":\"inputs/F-ATTACH24/A03.png\",\"bytes\":180,\"sha256\":\"6b437de8b8a802ce516835fb79199fe7725dd855efc3f7f78cc226e0b28f266d\"},{\"name\":\"inputs/F-ATTACH24/A04.png\",\"bytes\":181,\"sha256\":\"c1dd39bb5036db840bb061b3e90f0d4fe6c5fdb8514153c461872c66dcb8d1ff\"},{\"name\":\"inputs/F-ATTACH24/A05.png\",\"bytes\":176,\"sha256\":\"79dbe4653bcf8b97644c932098ed8b5e8a74b847d6e180bc70b0dfa30c38c4e3\"},{\"name\":\"inputs/F-ATTACH24/A06.png\",\"bytes\":182,\"sha256\":\"d55d70f07583d5db85033958ff5c3c971ebe5b890a1cc7322ee8276137fb4d5d\"},{\"name\":\"inputs/F-ATTACH24/A07.png\",\"bytes\":179,\"sha256\":\"c6ba81ed8cfdd49b586ae2330761535f1667704e6734bd623007200e281f5c54\"},{\"name\":\"inputs/F-ATTACH24/A08.png\",\"bytes\":182,\"sha256\":\"400c70fa8f38bf04423b5964b0b1c17ddda3d01565073726ec2d522319516bd9\"},{\"name\":\"inputs/F-ATTACH24/A09.png\",\"bytes\":177,\"sha256\":\"d8c7ae6786f5c7d5157249e45f5e0904a31f8d5e2f96c05ef7361a5297666e1c\"},{\"name\":\"inputs/F-ATTACH24/A10.png\",\"bytes\":182,\"sha256\":\"a556f288729fed96feb55513ad97682c33ffa8b5686d189af47f1653c3cb171e\"},{\"name\":\"inputs/F-ATTACH24/A11.png\",\"bytes\":179,\"sha256\":\"95fb6d7073db3f53730ea1294c4ddd2085e05e86c9cd11d9fc265c52791b5af7\"},{\"name\":\"inputs/F-ATTACH24/A12.png\",\"bytes\":181,\"sha256\":\"de9d9abd9ac951de1f365521255225bb2f434bb0dd85c0056aca5f88884a068a\"},{\"name\":\"inputs/F-ATTACH24/A13.png\",\"bytes\":177,\"sha256\":\"daeb2edfaac2569a1fb1b434d9cbf86cffd48b9516c59438ef620a1f83886c44\"},{\"name\":\"inputs/F-ATTACH24/A14.png\",\"bytes\":181,\"sha256\":\"edc33ea9e9c5f39a2c6ea957aa0f1e93df8c18ab071f9f70fb0c7ca139810765\"},{\"name\":\"inputs/F-ATTACH24/A15.png\",\"bytes\":177,\"sha256\":\"7bcfac3f9354f7b5f6efd2ecfa78f58539b9fb0d327a9f2e95bf88426b288e43\"},{\"name\":\"inputs/F-ATTACH24/A16.png\",\"bytes\":177,\"sha256\":\"32efcab4feb51493be4cc99f573dd969be76afed11740396d305a147ebb37dee\"},{\"name\":\"inputs/F-ATTACH24/A17.png\",\"bytes\":177,\"sha256\":\"529df5fe99db0aa23aaf4d0ce4801e0b7e485dc30ee20122ce01b4a76d2f1fa0\"},{\"name\":\"inputs/F-ATTACH24/A18.png\",\"bytes\":177,\"sha256\":\"0ad5aea4ef182e10dde6588287dfe80d3b047ec014143ac87c6b45997e63fdac\"},{\"name\":\"inputs/F-ATTACH24/A19.png\",\"bytes\":179,\"sha256\":\"e1b6c8b2eda9dfec1490c8168238e604b6936c6523ed00494464565b497a0523\"},{\"name\":\"inputs/F-ATTACH24/A20.png\",\"bytes\":178,\"sha256\":\"0d0f62cae6de51c46a9d5ee79777b20fe45ee9f15b3f97116f87b8e4d06d176d\"},{\"name\":\"inputs/F-ATTACH24/A21.png\",\"bytes\":178,\"sha256\":\"4f8e729db6ea0eda9425f645a88aff925fe4c417a6b1dc526eade3ad05e890b4\"},{\"name\":\"inputs/F-ATTACH24/A22.png\",\"bytes\":178,\"sha256\":\"9adcbd13fefc911cb7456cdcda78aef0a4bec0a6b6480d4c4266041b4349b192\"},{\"name\":\"inputs/F-ATTACH24/A23.png\",\"bytes\":179,\"sha256\":\"40372406abd6764aae24cd4446e0e267bfacee90cb04b8756db98feaa3ffa4a0\"},{\"name\":\"inputs/F-ATTACH24/A24.png\",\"bytes\":179,\"sha256\":\"8f463d41c293647134bbf80491439e465301c486d68db20afe03329c1d26767a\"},{\"name\":\"inputs/F-PDF3/three-pages.pdf\",\"bytes\":1444,\"sha256\":\"489a2ece2b61c1704e21297167e9f079c027b9a410e4b80e05e92fd619cf00db\"},{\"name\":\"inputs/F-PNG/four-quadrants.png\",\"bytes\":162,\"sha256\":\"160fcb9dc5f153090f84d1da8fb7b43a6f720045ea40f59b804b07b46678683a\"},{\"name\":\"inputs/F-RICH/rich-mixed-direction.html\",\"bytes\":966,\"sha256\":\"f9b9ab37f32687d775a47acd4157d3e1eba1feb0ec787bde23383669bcad3866\"},{\"name\":\"inputs/FIXTURE-MANIFEST.json\",\"bytes\":12316,\"sha256\":\"4e261c35e4792f8707da58f643000d250dccac7ea185b0289143d7d5989ba65b\"},{\"name\":\"inputs/native-notes.applescript\",\"bytes\":7707,\"sha256\":\"06bb217c042b563156c7eac009e347e24d04977ff15b8e2164ed19c8eed89ab2\"},{\"name\":\"inputs/synthetic_notes.py\",\"bytes\":15275,\"sha256\":\"8d128b664b5e8b3c7e1f89d1d848c4f5e88cefcb4356e994e016c4288d9faace\"},{\"name\":\"OPERATIONAL-EXCERPT.diff\",\"bytes\":25121,\"sha256\":\"04e09d20feceb9fb2a01b1b4a8040b2d171e1ec42ecbea67dbe2ae937a9146aa\"},{\"name\":\"PHYSICAL-FILE-STAGE.template.py\",\"bytes\":4387,\"sha256\":\"bdaf65a43b58e9f485bf9c4dca24bea930adf3003caffe042724c0dbaff8e6a3\"},{\"name\":\"README.md\",\"bytes\":3014,\"sha256\":\"ee4605cc155e8c4656ad88aeaee21d90b21c865f9b3616a693263c0422fec64b\"},{\"name\":\"RUN-FILE-STAGE.prepared.py\",\"bytes\":11469,\"sha256\":\"f1afbb7e012418965aa0f438ed54cdf134131cf624d6fbb8ebca485127194676\"},{\"name\":\"SOURCE-MANIFEST.json\",\"bytes\":6674,\"sha256\":\"36933e8b29a14c7c5887a93e2c5268ab2c31252149866058e6e0bcdd5f77ab13\"},{\"name\":\"SOURCE-PROOF.json\",\"bytes\":4836,\"sha256\":\"bea1d86b61ebf1b37ed5d9e89b39ef535d345eed17ae5189ca7c226b2c5cc3fb\"},{\"name\":\"STAGE-BINDING.diff\",\"bytes\":74504,\"sha256\":\"7e85ea5c347950f575101a97657d9d5dd4071a66d15304788fe01e4b71d8b369\"},{\"name\":\"STAGE-BINDING.inverse.diff\",\"bytes\":74504,\"sha256\":\"ab92dea3a34e92a4aa01eff57f4f50ff6fbb6085c7bf0878c18f074df3caefd4\"}]")
ROOT="/mnt/development/projects/notebook-stable1102-source-3ffe18bd"
PREFIX="Documentation/QA/Stable-Release-1102-20261211-3ffe18bd/rich-cohort-stage-01"
start=time.monotonic();deadline=start+20
out={"schema":"Exact44UntrackedByteQualification.v1","checkout":ROOT,"relativeRoot":PREFIX,"immutableCommit":"e64094c678c87ff7fb1aedfe2ef40044746ce036","startedAtUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"readOnly":True,"scope":"Exactly44 previously observed leaves; no enumeration or holder rescan","files":[],"directoryMetadata":[],"filesystemWrites":False,"deletionAuthorized":False}
fds=[]
def meta(s):
    return {"device":s.st_dev,"inode":s.st_ino,"uid":s.st_uid,"gid":s.st_gid,"mode":oct(stat.S_IMODE(s.st_mode)),"nlink":s.st_nlink,"bytes":s.st_size,"allocatedBytes":s.st_blocks*512,"mtimeNS":str(s.st_mtime_ns),"ctimeNS":str(s.st_ctime_ns)}
def remaining():
    if time.monotonic()>=deadline:raise TimeoutError("Exact44 read deadline")
def alarm(*_):raise TimeoutError("Exact44 absolute read deadline")
signal.signal(signal.SIGALRM,alarm);signal.setitimer(signal.ITIMER_REAL,20)
try:
    assert socket.gethostname()=="development-server" and os.geteuid()==0
    assert len(EXPECTED)==44 and len({x["name"]for x in EXPECTED})==44 and sum(x["bytes"]for x in EXPECTED)==340292
    flags=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|getattr(os,"O_NOATIME",0)
    fd=os.open("/",flags);fds.append(fd)
    for part in ROOT.strip("/").split("/"):
        fd=os.open(part,flags,dir_fd=fd);fds.append(fd)
    rootfd=fd;s=os.fstat(fd);assert(s.st_dev,s.st_ino,s.st_uid,s.st_gid)==(2049,8492963,999,1003)
    out["checkoutRoot"]=meta(s)
    for part in PREFIX.split("/"):
        fd=os.open(part,flags,dir_fd=fd);fds.append(fd)
    base=fd;out["selectedRootBefore"]=meta(os.fstat(base))
    directories={"":base}
    for row in EXPECTED:
        remaining();name=row["name"];parts=name.split("/")
        assert name and not name.startswith("/")and all(p not in("",".","..")for p in parts)
        current=base;rel=""
        for part in parts[:-1]:
            rel=rel+"/"+part if rel else part
            if rel not in directories:
                child=os.open(part,flags,dir_fd=current);fds.append(child);directories[rel]=child
            current=directories[rel]
        child=os.open(parts[-1],os.O_RDONLY|os.O_NOFOLLOW|getattr(os,"O_NOATIME",0),dir_fd=current)
        try:
            before=os.fstat(child);assert stat.S_ISREG(before.st_mode)and before.st_nlink==1 and(before.st_uid,before.st_gid)==(999,1003)
            assert before.st_size<=131072
            h=hashlib.sha256();n=0
            while True:
                remaining();b=os.read(child,65536)
                if not b:break
                n+=len(b);assert n<=131072;h.update(b)
            after=os.fstat(child);assert meta(before)==meta(after)and n==before.st_size
            out["files"].append({"name":name,"sha256":h.hexdigest(),"metadata":meta(after),"matchesImmutableBytes":n==row["bytes"]and h.hexdigest()==row["sha256"]})
        finally:os.close(child)
    out["directoryMetadata"]=[{"relativePath":name,"metadata":meta(os.fstat(fd))}for name,fd in sorted(directories.items())]
    out["selectedRootAfter"]=meta(os.fstat(base))
    assert out["selectedRootBefore"]==out["selectedRootAfter"]
    out["fileCount"]=len(out["files"]);out["logicalBytes"]=sum(x["metadata"]["bytes"]for x in out["files"])
    out["allocatedLeafBytes"]=sum(x["metadata"]["allocatedBytes"]for x in out["files"])
    out["mismatches"]=[x["name"]for x in out["files"]if not x["matchesImmutableBytes"]]
    out["outcome"]="ALL44_EXACT_IMMUTABLE_BYTES"if not out["mismatches"]else"BYTE_MISMATCH_NOT_QUALIFIED"
except BaseException as e:
    out["outcome"]="READ_INCOMPLETE_NOT_QUALIFIED";out["error"]=type(e).__name__+": "+str(e)[:1500]
finally:
    signal.setitimer(signal.ITIMER_REAL,0)
    for fd in reversed(fds):os.close(fd)
    out["endedAtUTC"]=datetime.datetime.now(datetime.timezone.utc).isoformat();out["elapsedSeconds"]=time.monotonic()-start;out["externalSymlinksFollowed"]=0
    print(json.dumps(out,sort_keys=True),flush=True)
