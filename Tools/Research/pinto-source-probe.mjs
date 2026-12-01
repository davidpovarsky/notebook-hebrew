#!/usr/bin/env node
/**
 * Research-only probe of upstream Pinto functions, not a replacement implementation.
 * No upstream source is vendored. Node >=24 executes the exact pinned .ts file.
 * No network, compilation service, database, user notes, or native application is used.
 */
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
const [sourceRoot, receiptPath] = process.argv.slice(2);
if (!sourceRoot || !receiptPath) throw new Error("Usage: node pinto-source-probe.mjs PINNED_PINTO_CHECKOUT RECEIPT.json");
const expected = "46590fa571998a843f4f2f400fec06b9a29fe57b";
const sourcePath = "supabase/functions/mcp/app_project.ts";
const git = (...args) => execFileSync("git", ["-C", sourceRoot, ...args], {encoding:"utf8"}).trim();
assert.equal(git("rev-parse", "HEAD"), expected, "Unexpected Pinto revision");
assert.equal(git("status", "--porcelain", "--", sourcePath), "", "Probe requires unchanged upstream source");
const sourceBytes = readFileSync(resolve(sourceRoot, sourcePath));
const sourceSHA256 = createHash("sha256").update(sourceBytes).digest("hex");
let networkCalls = 0;
globalThis.fetch = async () => { networkCalls++; throw new Error("Network disabled by research probe"); };
const p = await import(pathToFileURL(resolve(sourceRoot, sourcePath)).href);
const results = [];
function check(name, fn, category="positive-control") {
  try { fn(); results.push({name,category,status:"PASS"}); }
  catch (e) { results.push({name,category,status:"FAIL",error:String(e)}); }
}
const project = (files, compiled={}) => ({amberApp:1,files,compiled});
check("path normalization keeps allowed project paths",()=> assert.equal(p.cleanPath("src/App.tsx"),"/src/App.tsx"));
check("traversal empty segments encoded separators and Unicode file paths reject",()=>{
  for (const path of ["../secret","a/../secret","a//b","a/./b","","src/","a\\b","%2e%2e/secret","קוד.js"]) assert.throws(()=>p.cleanPath(path),path);
});
check("legacy HTML round trips without a wrapper",()=>{const html="<h1>שלום</h1>";assert.equal(p.serialize(p.parseStored(html)),html);});
check("project serialization is independent of dictionary insertion order",()=>{
 const a=project({"/z.js":"z","/index.html":"<p>ok</p>","/a.js":"a"},{"/z.js":"z","/a.js":"a"});
 const b=project({"/a.js":"a","/z.js":"z","/index.html":"<p>ok</p>"},{"/a.js":"a","/z.js":"z"});
 assert.equal(p.serialize(a),p.serialize(b));assert.deepEqual(p.parseStored(p.serialize(a)),a);
});
check("Hebrew note-facing text survives JSON round trip",()=>{
 const x=project({"/index.html":"<p dir=\"rtl\">שלום עולם 123</p>","/data.json":JSON.stringify({text:"עברית English"})});
 assert.deepEqual(p.parseStored(p.serialize(x)),x);
});
check("unique exact-text edit preserves surrounding text",()=>assert.deepEqual(p.editText("a\nold\nz","old","new"),{text:"a\nnew\nz",count:1}));
check("ambiguous edit is rejected unless explicitly replacing all",()=>{assert.throws(()=>p.editText("one one","one","two"));assert.deepEqual(p.editText("one one","one","two",true),{text:"two two",count:2});});
check("empty missing and no-op edit requests reject",()=>{for(const [old,next] of [["","x"],["missing","x"],["one","one"]])assert.throws(()=>p.editText("one",old,next));});
check("replacement dollar tokens remain literal",()=>assert.equal(p.editText("left old right","old","$& $$ $'").text,"left $& $$ $' right"));
check("line paging preserves total and selected line bounds",()=>{const v=p.numbered("a\nb\nc\nd",2,2);assert.equal(v.lines,4);assert.deepEqual(v.shown,[2,3]);assert.match(v.text,/2\tb\n\s*3\tc$/);});
check("missing entrypoint rejects",()=>assert.ok(p.projectProblems(project({"/a.js":"x"})).some(x=>x.includes("/index.html"))));
check("per-file limit counts UTF-8 bytes",()=>{const x=project({"/index.html":"ok","/data.json":"א".repeat(p.MAX_FILE_BYTES/2+1)});assert.ok(p.projectProblems(x).some(x=>x.includes("file can be")));});
check("file-count limit rejects 201 source files",()=>{const files={"/index.html":"ok"};for(let i=0;i<200;i++)files["/f"+i+".js"]="x";assert.ok(p.projectProblems(project(files)).some(x=>x.includes("at most 200")));});
check("total limit includes compiled artifacts",()=>{const x=project({"/index.html":"ok"},{"/a.ts":"x".repeat(p.MAX_PROJECT_BYTES+1)});assert.ok(p.projectProblems(x).some(x=>x.includes("compiled files")));});
check("author-controlled import map rejects",()=>assert.ok(p.projectProblems(project({"/index.html":"<script type=\"importmap\">{}</script>"})).some(x=>x.includes("import map"))));
check("relative and alias imports resolve exact project files",()=>{const x=project({"/index.html":"ok","/src/main.ts":"", "/src/lib/x.ts":"export const x=1"});assert.equal(p.resolveImport(x,"/src/main.ts","./lib/x"),"/src/lib/x.ts");assert.equal(p.resolveImport(x,"/src/main.ts","@/lib/x"),"/src/lib/x.ts");});
check("missing URL and unlisted bare imports are diagnosed",()=>{
 const x=project({"/index.html":"ok","/src/main.js":'import "./absent.js";\nimport x from "https://invalid.example/x.js";\nimport y from "unlisted-library";'});
 const problems=p.brokenImports(x);assert.equal(problems.length,3);assert.ok(problems.some(x=>x.includes("no such file")));assert.ok(problems.some(x=>x.includes("no network")));assert.ok(problems.some(x=>x.includes("isn't available")));
});
check("bundled React and Preact import names are permitted",()=>assert.deepEqual(p.brokenImports(project({"/index.html":"ok","/src/main.tsx":'import x from "react";\nimport y from "preact/hooks";'})),[]));
check("direct network and iframe use produce lint diagnostics",()=>{
 const x=project({"/index.html":'<iframe src="https://invalid.example/"></iframe>',"/main.js":'new WebSocket("wss://invalid.example");'});
 const problems=p.sourceProblems(x,()=>false);assert.ok(problems.some(x=>x.includes("<iframe>")));assert.ok(problems.some(x=>x.includes("WebSocket")));
});
check("declared-host typed fetch is recognized",()=>{
 const x=project({"/index.html":"ok","/main.js":'import { fetch } from "amber";\nfetch("https://api.example/data");'});
 assert.deepEqual(p.sourceProblems(x,host=>host==="api.example"),[]);
});
check("computed network access is not detected by static lint",()=>{
 const x=project({"/index.html":"ok","/main.js":'globalThis["fet"+"ch"](destination);'});
 assert.deepEqual(p.sourceProblems(x,()=>false),[]);
},"limitation-demonstration");
check("no network invocation occurred during pure source probes",()=>assert.equal(networkCalls,0));
const receipt = {
 schemaVersion:1, purpose:"Research evidence only; no native or server integration acceptance",
 at:new Date().toISOString(),runtime:process.version,platform:process.platform,architecture:process.arch,
 upstream:{repository:"https://github.com/pinto-notes/pinto-notes",commit:expected,path:sourcePath,sha256:sourceSHA256},
 execution:{networkCalls,dependencyInstall:false,sourceModified:false},
 results, passed:results.filter(x=>x.status==="PASS").length,failed:results.filter(x=>x.status==="FAIL").length,
 notRun:["WKWebView sandbox enforcement","App Store approval","Supabase OAuth/RLS/integration","MCP transaction concurrency","React compilation/rendering","physical device tests"],
 interpretation:"One PASS records a known static-analysis limitation, not a sandbox escape. The actual runtime may independently block the operation."
};
writeFileSync(receiptPath,JSON.stringify(receipt,null,2)+"\n");
console.log(JSON.stringify({receipt:receiptPath,passed:receipt.passed,failed:receipt.failed,sourceSHA256,networkCalls}));
process.exitCode=receipt.failed?1:0;
