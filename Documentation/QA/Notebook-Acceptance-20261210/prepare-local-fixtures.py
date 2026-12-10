#!/usr/bin/env python3
"""Prepare synthetic local QA files. This creates no Notes and changes no ledger."""
from __future__ import annotations
import argparse, hashlib, json, pathlib, random, struct, zlib

def sha(data):
    return hashlib.sha256(data).hexdigest()

def png(width, height, variant=0):
    rows = []
    colors = [(255,0,0,255),(0,255,0,255),(0,0,255,255),(255,255,255,255)]
    for y in range(height):
        row = bytearray([0])
        for x in range(width):
            color = colors[(int(x >= width // 2) + 2 * int(y >= height // 2) + variant) % 4]
            if variant and x == variant % width:
                color = (variant * 9 % 256, variant * 17 % 256, variant * 31 % 256, 255)
            row.extend(color)
        rows.append(bytes(row))
    def chunk(kind, data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",width,height,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(rows),9))+chunk(b"IEND",b"")

def pdf(namespace, name, pages, seed, raster=None):
    objects = []
    def add(data):
        objects.append(data)
        return len(objects)
    catalog = add(b"")
    tree = add(b"")
    font = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    kids = []
    rng = random.Random(seed)
    for index in range(1,pages+1):
        marker = f"{namespace}/{name}/PAGE-{index}-OF-{pages}"
        assert all(32 <= ord(c) < 127 and c not in "()\\" for c in marker)
        image = None
        if raster:
            w,h = raster
            pixels = rng.randbytes(w*h*3)
            image = add(f"<< /Type /XObject /Subtype /Image /Width {w} /Height {h} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Length {len(pixels)} >>\nstream\n".encode()+pixels+b"\nendstream")
        commands = f"BT /F1 10 Tf 28 755 Td ({marker}) Tj ET\n0.15 0.45 0.8 rg 28 700 190 30 re f\n0 0 0 RG 2 w 28 690 m 584 690 l S\n"
        if image:
            commands += "q 556 0 0 620 28 50 cm /Im0 Do Q\n"
        data = commands.encode("ascii")
        content = add(f"<< /Length {len(data)} >>\nstream\n".encode()+data+b"endstream")
        resources = f"<< /Font << /F1 {font} 0 R >>"+(f" /XObject << /Im0 {image} 0 R >>" if image else "")+" >>"
        page = add(f"<< /Type /Page /Parent {tree} 0 R /MediaBox [0 0 612 792] /Resources {resources} /Contents {content} 0 R >>".encode())
        kids.append(page)
    objects[catalog-1] = f"<< /Type /Catalog /Pages {tree} 0 R >>".encode()
    objects[tree-1] = f"<< /Type /Pages /Count {pages} /Kids [".encode()+b" ".join(f"{i} 0 R".encode() for i in kids)+b"] >>"
    result = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for number, body in enumerate(objects,1):
        offsets.append(len(result))
        result.extend(f"{number} 0 obj\n".encode()+body+b"\nendobj\n")
    xref = len(result)
    result.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        result.extend(f"{offset:010d} 00000 n \n".encode())
    result.extend(f"trailer\n<< /Size {len(offsets)} /Root {catalog} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return bytes(result)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output",required=True)
    parser.add_argument("--namespace",required=True)
    args = parser.parse_args()
    out = pathlib.Path(args.output)
    if out.exists():
        raise SystemExit("Refusing an existing output directory; preserve prior fixtures.")
    if not args.namespace.isascii() or any(c in args.namespace for c in "()\\/"):
        raise SystemExit("Namespace must be ASCII without PDF/path metacharacters.")
    out.mkdir(parents=True)
    records=[]
    def write(group, rel, data, **extra):
        p=out/group/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
        records.append({"fixture":group,"path":str(p.relative_to(out)),"bytes":len(data),"sha256":sha(data),**extra})
    n=args.namespace
    write("F-PNG","four-quadrants.png",png(64,64),width=64,height=64,format="RGBA8 PNG",sourceNoteID=None)
    write("F-PDF3","three-pages.pdf",pdf(n,"PDF3",3,202612100402),expectedPages=3,nativeRenderStatus="NOT_RUN")
    medium=pdf(n,"PDF8",16,202612100403,(512,400))
    assert len(medium)>=8_388_608
    write("F-PDF8","sixteen-pages.pdf",medium,expectedPages=16,nativeRenderStatus="NOT_RUN")
    large=pdf(n,"PDF24",64,202612100404,(512,256))
    assert len(large)>=25_165_824
    write("F-PDF24","sixty-four-pages.pdf",large,expectedPages=64,nativeRenderStatus="NOT_RUN")
    for i in range(1,25):
        write("F-ATTACH24",f"A{i:02d}.png",png(64,64,i),assetID=f"A{i:02d}",sourceNoteID=None,attachmentStatus="NOT_ATTACHED")
    write("F-OTHER","ATTACH-OTHER.txt",(f"{n}/OTHER-01\n"+"\n".join(f"{i:02d}: Synthetic attachment line" for i in range(1,11))+"\n").encode())
    files={
      "he.md":f"# {n}/HE\n\nעברית: בדיקת מסמך מקומי.\n\n**מודגש** וְנִקּוּד; סעיף 12:34.\n",
      "en.md":f"# {n}/EN\n\nEnglish local document.\n\n**Bold** and *italic*; 12:34.\n",
      "mixed.adoc":f"= {n}/MIXED\n\nעברית / English 123.\n\n* first\n* שני\n",
      "sub/he.md":f"# {n}/SUB-HE\n\nאותו שם קובץ בתיקייה אחרת; independent identity.\n"
    }
    for name,body in files.items():
        write("F-FILES",name,body.encode())
    for index in range(1,1001):
        ident=f"LOCAL-{index:06d}"
        body=f"# {n}/{ident}\n\nToken: {n}:{ident}:v1\n\nעברית: בדיקת מסמך {index}.\nEnglish: local fixture {index}.\nMixed: סעיף {index} / item {index}; 12:34.\n\n- item A\n- פריט ב\n\nhttps://example.invalid/{n}/{index}\n"
        write("F-LOCAL1000",ident+".md",body.encode(),syntheticIdentity=ident)
    manifest={
      "schema":1,"namespace":n,"seed":202612100402,
      "state":"PREPARED_FILES_ONLY_NOT_APPLICATION_ACCEPTANCE",
      "sourceKind":"Synthetic generated local files; no Apple Notes source identifiers",
      "appleNotesCreated":0,"applicationTestsExecuted":0,"nativePDFRenderPreflight":"PENDING",
      "original10kEvidence":"Not touched or rerun",
      "files":records,"fileCount":len(records),"totalBytes":sum(x["bytes"] for x in records)
    }
    (out/"MANIFEST.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({"output":str(out),"fileCount":manifest["fileCount"],"totalBytes":manifest["totalBytes"],"manifestSHA256":sha((out/"MANIFEST.json").read_bytes()),"nativePDFRenderPreflight":"PENDING"}))

if __name__=="__main__":
    main()
