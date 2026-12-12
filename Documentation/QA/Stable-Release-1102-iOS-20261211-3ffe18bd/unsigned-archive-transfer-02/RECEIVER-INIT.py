import os,sys,json,pathlib,subprocess,datetime,shutil,socket,re
root=pathlib.Path('/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/unsigned-archive-mac2-transfer-02')
assert socket.gethostname()=='109bcd84-6a7a-475f-9c53-0cf427912d04' and os.getuid()==501
assert not os.path.lexists(root)
records=[]
def run(c,t=5):
 p=subprocess.Popen(c,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);records.append({'pid':p.pid,'pgid':p.pid,'tool':c[0]})
 try:o,e=p.communicate(timeout=t)
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,15)
  try:o,e=p.communicate(timeout=2)
  except subprocess.TimeoutExpired:os.killpg(p.pid,9);o,e=p.communicate(timeout=2)
  raise RuntimeError('bounded command timed out')
 assert p.returncode==0,(c[0],p.returncode,e)
 return o
pressure=run(['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level']).strip()
memory=run(['/usr/bin/memory_pressure','-Q'])
percent=int(re.search(r'free percentage:\s*(\d+)%',memory).group(1))
free=shutil.disk_usage('/Users/m1/builds').free
assert pressure=='1' and free>=(AD['osDiskBytes']+AD['peerDiskBytes']+AD['ownNewDiskBytes']) and 17179869184*percent//100>=(AD['osRAMBytes']+AD['peerRAMBytes']+AD['ownRAMBytes']),('capacity',free,percent,pressure)
assert AD['ownNewDiskBytes']==AD['receiverBudgetBytes']==268435456
root.mkdir(mode=0o700);(root/'received').mkdir(mode=0o700)
d={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'controllerPID':os.getpid(),'commands':records,'freeBytes':free,'freeMemoryPercent':percent,'pressureLevel':pressure,'requiredDiskBytes':(AD['osDiskBytes']+AD['peerDiskBytes']+AD['ownNewDiskBytes']),'requiredRAMBytes':(AD['osRAMBytes']+AD['peerRAMBytes']+AD['ownRAMBytes']),'ownNewDiskBytes':268435456,'receiverBudgetBytes':AD['receiverBudgetBytes'],'ownRAMBytes':268435456,'peerDiskBytes':AD['peerDiskBytes'],'peerRAMBytes':AD['peerRAMBytes'],'osDiskBytes':AD['osDiskBytes'],'osRAMBytes':AD['osRAMBytes'],'scope':'Receive and verify immutable complete unsigned1102 Archive; no launch/registration/signing/source/user-data changes.'}
(root/'TRANSFER-ADMISSION.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d))
