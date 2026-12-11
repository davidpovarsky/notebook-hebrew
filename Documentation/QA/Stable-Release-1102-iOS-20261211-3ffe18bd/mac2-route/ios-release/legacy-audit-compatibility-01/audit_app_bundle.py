from pathlib import Path
import datetime,hashlib,json,plistlib,subprocess,sys
app=Path(sys.argv[1]); sha=sys.argv[2]; phase=sys.argv[3]
root=Path('/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd-mac2/candidate-source-03/ios-release')
def readplist(path):
 try: return plistlib.loads(path.read_bytes())
 except Exception:
  r=subprocess.run(['/usr/bin/plutil','-convert','json','-o','-',str(path)],text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15)
  return json.loads(r.stdout) if r.returncode==0 else {'parseError':r.stderr}
bundles=[app]+sorted(app.glob('PlugIns/*.appex'))+sorted(app.rglob('NotebookKit_*.bundle'))
rows=[]
for bundle in bundles:
 info=readplist(bundle/'Info.plist'); tables=[]
 for lang in ['en','he']:
  for p in sorted((bundle/(lang+'.lproj')).glob('*')):
   if p.is_file():
    d=readplist(p) if p.suffix in ['.strings','.stringsdict'] else None
    tables.append({'language':lang,'file':p.name,'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'keyCount':len(d) if isinstance(d,dict) and 'parseError' not in d else None,'parseError':d.get('parseError') if isinstance(d,dict) else None})
 rows.append({'bundle':str(bundle.relative_to(app)) or '.', 'identifier':info.get('CFBundleIdentifier'),'supportedLanguages':info.get('CFBundleLocalizations'),'developmentRegion':info.get('CFBundleDevelopmentRegion'),'localizations':[x.name.removesuffix('.lproj') for x in bundle.glob('*.lproj')],'tables':tables})
out={'sourceSHA':sha,'phase':phase,'collectedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'app':str(app),'bundles':rows,'allHaveEnglishAndHebrew':all(set(['en','he'])<=set(r['localizations']) for r in rows)}
p=root/'validation'/sha[:12]/(phase+'-bundle-localization.json')
p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'receipt':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'allHaveEnglishAndHebrew':out['allHaveEnglishAndHebrew'],'bundles':[{k:r[k] for k in ['bundle','identifier','localizations']} for r in rows]},ensure_ascii=False))
