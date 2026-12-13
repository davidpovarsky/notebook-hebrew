"""Read the original test.log diagnostics; never changes Native acceptance."""
from pathlib import Path
import argparse, collections, hashlib, json, re

parser = argparse.ArgumentParser()
parser.add_argument("--log", required=True, type=Path)
parser.add_argument("--sha256", required=True)
parser.add_argument("--source", required=True)
parser.add_argument("--output", required=True, type=Path)
args = parser.parse_args()
assert args.log.name == "test.log" and args.log.parent.name == "uikit-test"
raw = args.log.read_bytes()
actual_sha = hashlib.sha256(raw).hexdigest()
assert actual_sha == args.sha256
records, comparisons, malformed = [], [], []
current_case = None
current_method = None
native_index = None
for line_number, line in enumerate(raw.decode("utf-8", errors="replace").splitlines(), 1):
    started = re.search(r"Test Case '-\[(?:\w+\.)?EditorSDKUIKitHostIdentityTests (test\w+)\]' started", line)
    if started:
        current_method = started.group(1)
    marker = "UIKIT_SELECTION_DIAGNOSTIC "
    if marker not in line:
        continue
    tail = line.split(marker, 1)[1]
    kind, _, payload = tail.partition(" ")
    try:
        value = json.loads(payload)
    except (ValueError, TypeError) as error:
        malformed.append({"line": line_number, "error": str(error), "raw": line})
        continue
    row = {"line": line_number, "method": current_method, "kind": kind, "value": value}
    records.append(row)
    if kind == "case":
        current_case = value
        native_index = None
    elif kind == "native":
        native_index = len(records) - 1
    elif kind == "endpoint-comparison":
        comparison = {"line": line_number, "method": current_method, "case": current_case,
                      "nativeRecordIndex": native_index, "rawComparison": value}
        a, n = value["actualEndpoints"], value["nativeEndpoints"]
        if len(a) == len(n) == 1 and native_index is not None:
            a, n = a[0], n[0]
            origin_x, origin_y = value["origin"]
            def edge(rect, start):
                right = start == (rect["writingDirection"] == 1)
                return rect["rect"][0] + (rect["rect"][2] if right else 0)
            native = records[native_index]["value"]
            caret = native["caretStart" if value["start"] else "caretEnd"]
            n_edge = edge(n, value["start"])
            comparison["measurements"] = {
                "actualRect": a["rect"], "nativeRectLocal": n["rect"],
                "actualWritingDirection": a["writingDirection"],
                "nativeWritingDirection": n["writingDirection"],
                "nativeWidthIsExactlyZero": n["rect"][2] == 0,
                "actualMinusNativeEdgeX": edge(a, value["start"]) - origin_x - n_edge,
                "actualMinusNativeY": a["rect"][1] - origin_y - n["rect"][1],
                "actualMinusNativeHeight": a["rect"][3] - n["rect"][3],
                "nativeCaretLocal": caret,
                "nativeEndpointMinusCaretMinX": n_edge - caret[0],
                "nativeEndpointMinusCaretMidX": n_edge - (caret[0] + caret[2] / 2),
                "nativeEndpointMinusCaretMaxX": n_edge - (caret[0] + caret[2]),
                "nativeEndpointMinusCaretY": n["rect"][1] - caret[1],
                "nativeEndpointMinusCaretHeight": n["rect"][3] - caret[3],
            }
        comparisons.append(comparison)
result = {
    "schema": 1, "analysisOnly": True, "sourceSHA": args.source,
    "input": {"path": str(args.log), "bytes": len(raw), "sha256": actual_sha},
    "status": "DIAGNOSTIC_RECORDS_PRESENT" if records else "NO_DIAGNOSTIC_RECORDS",
    "recordCounts": dict(collections.Counter(r["kind"] for r in records)),
    "malformed": malformed, "records": records, "comparisons": comparisons,
    "acceptanceClaim": "NONE; original raw/xcresult strict qualification remains authoritative",
    "interpretation": "Numeric differences are observations only. No direction, pixel or assertion normalization.",
}
with args.output.open("x") as stream:
    stream.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
print(json.dumps({"status": result["status"], "recordCounts": result["recordCounts"],
                  "comparisons": len(comparisons), "malformed": len(malformed),
                  "output": str(args.output)}, ensure_ascii=False))
