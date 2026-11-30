"""Portable cross-process proof only: not a native Notebook/Pinkha app test."""
import base64, pathlib, subprocess, tempfile, sys, os, concurrent.futures
probe = pathlib.Path(sys.argv[1]).resolve()
def enc(s): return base64.b64encode(s).decode('ascii')
def run(root, op, name, *data, failure=None):
    p = subprocess.run([str(probe), str(root), op, name, *map(enc, data)], capture_output=True)
    if failure:
        assert p.returncode != 0 and failure.encode() in p.stderr, (p.returncode, p.stdout, p.stderr)
        return None
    assert p.returncode == 0, (p.returncode, p.stderr)
    return base64.b64decode(p.stdout)
with tempfile.TemporaryDirectory() as temp:
    root = pathlib.Path(temp) / 'authorized'; root.mkdir(mode=0o700)
    other = pathlib.Path(temp) / 'other'; other.mkdir(mode=0o700)
    original = '# שלום\n\n- [x] **משימה**\n\n| A | B |\n|---|---|\n| 1 | 2 |\n'.encode()
    edit = original + '\nעוד תוכן\n'.encode()
    # Independent processes stand in for the two clients. The bytes are never transformed.
    assert run(root,'create','shared.md',original) == original
    assert run(root,'read','shared.md') == original
    assert run(root,'replace','shared.md',original,edit) == edit
    assert run(root,'read','shared.md') == edit
    assert (root/'shared.md').read_bytes() == edit
    print('PASS 1: cross-process Markdown create/read/edit/read, exact plaintext bytes')
    asciidoc = '= כותרת\n\n* bold\n'.encode()
    assert run(root,'create','shared.adoc',asciidoc) == asciidoc
    assert run(root,'read','shared.adoc') == asciidoc
    print('PASS 2: exact AsciiDoc bytes')
    run(root,'replace','shared.md',original,b'stale',failure='staleRevision')
    assert (root/'shared.md').read_bytes() == edit
    print('PASS 3: stale write refused without data loss')
    run(root,'create','shared.md',original,failure='alreadyExists')
    print('PASS 4: existing document cannot be created over')
    run(other,'read','shared.md',failure='missing')
    print('PASS 5: separate explicit folder does not reveal the document (not server ACL proof)')
    run(root,'read','../shared.md',failure='invalidName')
    run(root,'create','bad.exe',b'x',failure='unsupportedFormat')
    run(root,'create','bad.md',b'\xff',failure='notUTF8')
    print('PASS 6: traversal, unsupported extension, invalid UTF-8 refused')
    outside=other/'private.md'; outside.write_bytes(b'private')
    (root/'alias.md').symlink_to(outside)
    run(root,'read','alias.md',failure='notRegularFile')
    run(root,'create','alias.md',b'x',failure='alreadyExists')
    assert outside.read_bytes()==b'private'
    print('PASS 7: symlink refused')
    def rival(body):
        p=subprocess.run([str(probe),str(root),'replace','shared.md',enc(edit),enc(body)],capture_output=True)
        return p.returncode,p.stderr,body
    with concurrent.futures.ThreadPoolExecutor(2) as ex:
        results=list(ex.map(rival,[b'writer A',b'writer B']))
    wins=[r for r in results if r[0]==0]; losses=[r for r in results if r[0]!=0]
    assert len(wins)==len(losses)==1 and b'staleRevision' in losses[0][1]
    assert run(root,'read','shared.md')==wins[0][2]
    print('PASS 8: two simultaneous writers, one commit and one explicit conflict')
print('8/8 portable controls; no native Apple, AnySync or app integration claim')
