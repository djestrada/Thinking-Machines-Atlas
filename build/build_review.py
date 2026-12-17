"""Build site/review.html: the Atlas as reading copy, with a checklist for human reviewers.
Reads _out/table.json (from content/) and site/data.json (from build_data.py); everything is embedded in one file."""
import json, os, subprocess, datetime
T = json.load(open("_out/table.json")); A = json.load(open("site/data.json"))
SH = {r["id"]: r["sh"] for r in A["rows"]}
KEEP = ("id", "thread", "order", "stance", "arg", "target", "scope", "family", "summary", "orig", "link", "further", "resp", "note", "ver_status")
rows = []
for r in T["rows"]:
    d = {k: r.get(k) for k in KEEP}; d["c"] = r["cluster"]; d["o"] = r.get("order", 99); d["sh"] = SH[r["id"]]
    d["further"] = d["further"] or []; d["resp"] = d["resp"] or []
    rows.append(d)
sha = os.environ.get("GITHUB_SHA", "")
if not sha:
    try: sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    except Exception: sha = ""
date = datetime.date.today().isoformat()
version = dict(label=f"{date}" + (f" ({sha[:7]})" if sha else ""), sha=sha, date=date, site="https://djestrada.github.io/Thinking-Machines-Atlas/")
payload = dict(version=version, clusters=A["clusters"], rows=rows, rel=A["rel"], fam=A["fam"], spine=A["spine"], threads=A["threads"], tc=A["tc"], guide=A["guide"],
               models=[{k: m.get(k, "") for k in ("key", "name", "maker", "collected", "method")} for m in A["models"]])
js = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html = open("build/review_src.html").read().replace("/*DATA*/", js)
open("site/review.html", "w").write(html)
print("review.html", len(html), "bytes")
