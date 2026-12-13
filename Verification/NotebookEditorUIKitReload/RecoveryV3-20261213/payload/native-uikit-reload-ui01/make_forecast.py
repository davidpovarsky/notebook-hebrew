#!/usr/bin/env python3
"""Create one expiring phase forecast from an explicit fresh peer ledger."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,time
ROOT=Path('/Users/m1/builds/notebook-reload-xcui3-v3-3ebed39c');CONTROL=ROOT/'native-uikit-reload-ui01'
def main():
 p=argparse.ArgumentParser()
 p.add_argument('phase',choices=['resolve','build','test']);p.add_argument('--peer-ledger',required=True);p.add_argument('--owner-evidence',required=True);p.add_argument('--output',required=True);p.add_argument('--ui-authorization-receipt')
 args=p.parse_args()
 contract=json.loads((CONTROL/'CONTRACT.json').read_text())
 assert hashlib.sha256((CONTROL/'run_uikit4.py').read_bytes()).hexdigest()==contract['runnerSHA256']
 spec=importlib.util.spec_from_file_location('original_reload',CONTROL/'run_uikit4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.PHASE=args.phase
 peers=json.loads(Path(args.peer_ledger).read_text());now=time.time()
 assert 0<=now-peers['observedAtEpoch']<180 and peers['evidence'].strip()
 assert len(args.owner_evidence.strip())>15
 for peer in peers['phases']:
  assert peer['owner'] and peer['scope'] and peer['RAMGiB']>=0 and peer['newDiskGiB']>=0
 own={'resolve':(1.0,1.0,420),'build':(3.0,3.0,1020),'test':(2.0,3.0,900)}[args.phase]
 env=m.original_environment()
 value={'sourceSHA':m.SOURCE_SHA,'namespace':str(ROOT),'rootAgentID':m.ROOT_AGENT,'phase':'uikit4-'+args.phase,'hostname':m.metadata(['/bin/hostname'],env),'observedAtEpoch':now,'workspaceOwnershipConfirmed':True,'packageCacheLaneOwnershipConfirmed':True,'ownershipEvidence':args.owner_evidence,'ownNeedGiB':own[0],'foreignMarginGiB':0.5+sum(x['newDiskGiB'] for x in peers['phases']),'osMarginGiB':4.0,'ownRAMNeedGiB':own[1],'foreignRAMMarginGiB':0.5+sum(x['RAMGiB'] for x in peers['phases']),'osRAMMarginGiB':2.5,'foreignPhases':peers['phases'],'peerLedgerSHA256':hashlib.sha256(Path(args.peer_ledger).read_bytes()).hexdigest(),'outerObservationDeadlineEpoch':now+own[2],'noAutochain':True,'old301RetentionDebitBytes':0,'old301RestorationClaim':False}
 if args.phase=='test':
  assert args.ui_authorization_receipt,'Original legitimate UI authorization is required'
  receipt=Path(args.ui_authorization_receipt)
  auth=json.loads(receipt.read_text())
  assert auth['hostname']==value['hostname'] and auth['legitimateUIAutomationAuthorizationConfirmed'] is True and auth['evidence'].strip()
  value.update({'legitimateUIAutomationAuthorizationConfirmed':True,'uiAuthorizationReceipt':str(receipt),'uiAuthorizationSHA256':hashlib.sha256(receipt.read_bytes()).hexdigest()})
 admission=m.capacity(value,env)
 with Path(args.output).open('x') as f:json.dump(value,f,indent=2);f.write('\n')
 print(json.dumps({'forecast':str(Path(args.output)),'admission':admission}))
if __name__=='__main__':main()
