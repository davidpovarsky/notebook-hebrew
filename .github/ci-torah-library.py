"""A library of two short public-domain texts with a real search index, laid out as Maayanot installs one."""
import hashlib, json, pathlib, sqlite3, subprocess, sys
crate, out = map(pathlib.Path, sys.argv[1:])
root = out / "Otzaria"
for part in (".locks", "Zayit", "SearchResources"):
    (root / part).mkdir(parents=True, exist_ok=True)
database, lexical = root / "seforim.db", root / "SearchResources/lexical.db"
index = root / "Zayit/zayit-search-index"
genesis = ["בְּרֵאשִׁית בָּרָא אֱלֹהִים אֵת הַשָּׁמַיִם וְאֵת הָאָרֶץ.",
           "וְהָאָרֶץ הָיְתָה תֹהוּ וָבֹהוּ וְחֹשֶׁךְ עַל פְּנֵי תְהוֹם וְרוּחַ אֱלֹהִים מְרַחֶפֶת עַל פְּנֵי הַמָּיִם.",
           "וַיֹּאמֶר אֱלֹהִים יְהִי אוֹר וַיְהִי אוֹר.",
           "וַיַּרְא אֱלֹהִים אֶת הָאוֹר כִּי טוֹב וַיַּבְדֵּל אֱלֹהִים בֵּין הָאוֹר וּבֵין הַחֹשֶׁךְ."]
rashi = ["בראשית ברא. אמר רבי יצחק לא היה צריך להתחיל את התורה אלא מהחודש הזה לכם.",
         "תהו ובהו. תהו לשון תמה ושממון, שאדם תוהה ומשתומם על בהו שבה."]
letters = "אבגד"
db = sqlite3.connect(database)
db.executescript("""
CREATE TABLE category(id INTEGER PRIMARY KEY,parentId INTEGER,title TEXT,level INTEGER,orderIndex INTEGER);
INSERT INTO category VALUES(1,NULL,'תנ״ך',0,0);
CREATE TABLE book(id INTEGER PRIMARY KEY,title TEXT,categoryId INTEGER,orderIndex INTEGER,totalLines INTEGER,
  heShortDesc TEXT,filePath TEXT,fileType TEXT,isBaseBook INTEGER,hasTeamim INTEGER,hasNekudot INTEGER,
  hasTargumConnection INTEGER,hasReferenceConnection INTEGER,hasSourceConnection INTEGER,
  hasCommentaryConnection INTEGER,hasOtherConnection INTEGER);
INSERT INTO book VALUES(1,'בראשית',1,0,4,NULL,'genesis.txt','txt',1,0,1,0,0,0,1,0);
INSERT INTO book VALUES(2,'רש״י על בראשית',1,1,2,NULL,'rashi.txt','txt',0,0,0,0,0,0,1,0);
CREATE TABLE line(id INTEGER PRIMARY KEY,bookId INTEGER,lineIndex INTEGER,heRef TEXT,content BLOB);
CREATE TABLE tocText(id INTEGER PRIMARY KEY,text TEXT);
INSERT INTO tocText VALUES(1,'פרק א');
CREATE TABLE tocEntry(id INTEGER PRIMARY KEY,bookId INTEGER,parentId INTEGER,textId INTEGER,level INTEGER,lineId INTEGER,hasChildren INTEGER);
INSERT INTO tocEntry VALUES(1,1,NULL,1,0,10,0);
CREATE TABLE connection_type(id INTEGER PRIMARY KEY,name TEXT);
INSERT INTO connection_type VALUES(1,'COMMENTARY');
CREATE TABLE link(id INTEGER PRIMARY KEY,sourceLineId INTEGER,targetLineId INTEGER,sourceBookId INTEGER,targetBookId INTEGER,connectionTypeId INTEGER);
INSERT INTO link VALUES(1,10,20,1,2,1),(2,11,21,1,2,1);
""")
for number, text in enumerate(genesis):
    db.execute("INSERT INTO line VALUES(?,1,?,?,?)", (10 + number, number, f"בראשית א, {letters[number]}", text))
for number, text in enumerate(rashi):
    db.execute("INSERT INTO line VALUES(?,2,?,?,?)", (20 + number, number, f"רש״י על בראשית א, {letters[number]}", text))
db.commit(); db.close()
db = sqlite3.connect(lexical)
db.executescript("""
CREATE TABLE base(id INTEGER PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE surface(id INTEGER PRIMARY KEY, base_id INTEGER NOT NULL, value TEXT NOT NULL);
CREATE TABLE variant(id INTEGER PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE surface_variant(surface_id INTEGER NOT NULL, variant_id INTEGER NOT NULL);
INSERT INTO base VALUES(1,'שמים'); INSERT INTO surface VALUES(1,1,'שמים'); INSERT INTO variant VALUES(1,'השמים'); INSERT INTO surface_variant VALUES(1,1);
"""); db.commit(); db.close()
subprocess.run(["cargo", "run", "--release", "--manifest-path", str(crate / "Cargo.toml"), "--bin", "zayit-index-builder", "--",
                str(database), str(index)], check=True)
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
metadata = json.loads((index / "zayit-index-metadata.json").read_text())
release, archive, size = "notebook-fixture", "a" * 64, database.stat().st_size
(root / "seforim-installation.json").write_text(json.dumps({"profileID": "production", "profileVersion": 1, "releaseTag": release,
    "databaseFileSize": size, "digest": "sha256:" + archive}))
(root / "Zayit/zayit-installation.json").write_text(json.dumps({
    "manifestSchemaVersion": 1, "profileID": "production", "profileVersion": 1, "artifactIdentity": "notebook-fixture-index",
    "component": "zayitIndex", "requiredDatabase": {"releaseTag": release, "compressedAssetSHA256": archive,
    "canonicalSHA256": sha(database), "bytes": size}, "engine": {"indexSchemaVersion": metadata["schema_version"]},
    "counts": {"documents": metadata["index_documents"]},
    "stableBookIdentity": {"field": "book.filePath", "fallback": "book:<numeric-id>"},
    "sharedLexicalDatabase": {"sha256": sha(lexical), "bytes": lexical.stat().st_size}}))
print(json.dumps(metadata, ensure_ascii=False), file=sys.stderr)
