"""Structural tests against the current shipping-shaped generator."""
import copy, importlib.util, json, plistlib, re, unittest
from pathlib import Path
D=Path(__file__).resolve().parent
S=importlib.util.spec_from_file_location("handoff",D/"generate.py")
m=importlib.util.module_from_spec(S);S.loader.exec_module(m)
class DirectHandoffTests(unittest.TestCase):
 def setUp(self):
  self.h,self.a=m.build()
  self.by={q.get("UUID"):q for _,q in self.a}
 def test_no_staging(self):
  self.assertEqual(len(self.a),172)
  self.assertFalse(any("documentpicker" in i or i.endswith(".file.createfolder") for i,_ in self.a))
 def test_same_native_inventory(self):
  loop=self.by["7EC082B7-E6EE-5141-8C5E-405C2CCD2FC2"]
  self.assertEqual(loop["WFInput"]["Value"]["OutputUUID"],"25DCC958-DC51-53EB-B427-14981AF84EE6")
  export=self.by["9A0E5762-597E-5C80-A032-D7E490A1FC6B"]
  self.assertEqual(export["WFInput"]["Value"],{"Type":"Variable","VariableName":"Repeat Item"})
  self.assertEqual(export["WFFileType"],"com.apple.webarchive")
 def test_named_archive_is_committed(self):
  self.assertEqual(self.by[m.APPEND]["WFInput"]["Value"]["OutputUUID"],m.NAMED)
  commit=self.by["5BFECD20-9D09-550B-96F8-3FE11184C97C"]
  self.assertEqual(commit["files"]["Value"],{"Type":"Variable","VariableName":"Batch files"})
  ids=[q.get("UUID") for _,q in self.a]
  self.assertLess(ids.index(m.NAMED),ids.index(m.APPEND))
  self.assertLess(ids.index(m.APPEND),ids.index("5BFECD20-9D09-550B-96F8-3FE11184C97C"))
  self.assertLess(ids.index("5BFECD20-9D09-550B-96F8-3FE11184C97C"),ids.index("88AA76BF-99B6-5716-92F4-AD0CDCEBA2EA"))
 def test_preserve_header_and_every_other_action(self):
  h,old=m.base.build()
  self.assertEqual(h,self.h)
  kept=[(i,q) for i,q in old if q.get("UUID") not in m.REMOVE]
  self.assertEqual(len(kept),len(self.a))
  for (i,q),(j,r) in zip(kept,self.a):
   self.assertEqual(i,j)
   if q.get("UUID")==m.APPEND:
    expected=copy.deepcopy(q);expected["WFInput"]=m.p.attachment(m.p.ref(m.NAMED,"Name rich archive"));self.assertEqual(expected,r)
   else:self.assertEqual(q,r)
  m.base.validate(self.a)
 def test_source_deterministic(self):
  h,a=m.build()
  expected=h+"\n"+"\n".join(m.p.render(*x) for x in a)+"\n"
  self.assertEqual(expected,(D/"Notebook Notes Sync.cherri").read_text())
if __name__=="__main__":unittest.main()
