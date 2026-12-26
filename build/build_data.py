"""Build site/data.json from _out/table.json (assembled from content/) plus the overview, the Guide and the threads (content/threads/)."""
import json, re, os, glob, yaml
def load(p): return yaml.safe_load(open(p, encoding="utf-8"))
D = json.load(open("_out/table.json"))
R = {r["id"]: r for r in D["rows"]}

SHORT = load("content/atlas/short_names.yaml")
def short(a, rid=None):
    if rid in SHORT: return SHORT[rid]
    a = re.sub(r"\s*\([^)]*\)", "", a).strip()
    return a if len(a) <= 34 else a[:33].rsplit(" ", 1)[0] + "…"

# ---------------- overview and Guide (content/atlas/) and threads (content/threads/) ----------------
SPINE = load("content/atlas/overview.yaml")
THREADS = []
for p in sorted(glob.glob("content/threads/*.yaml")):
    t = load(p); t["_file"] = p; THREADS.append(t)

# ---------------- AI on AI (Claude's assessment), from the workbook tab ----------------
LEGACY = load("content/ai_on_ai_legacy.yaml")
PICKS = {k: (v["strong"], v["weak"]) for k, v in LEGACY["picks"].items()}
AION = []
for row in D["ai_on_ai"][1:]:
    k = "all" if row[0].startswith("Overall") else row[0].split(".")[0]
    s, w = PICKS[k]
    assert all(i in R for i in s + w)
    AION.append(dict(k=k, q=row[1], strong_txt=row[2], weak_txt=row[3], land=row[4], follow=row[5], strong=s, weak=w))
AION_INTRO = D["ai_on_ai_intro"][1]
MODELS = [] if os.path.exists("content/ai_models/claude.json") else [dict(key="claude", name="Claude", maker="Anthropic", collected="19 November 2026", collected_by="Daniel Estrada",
               method="Written by Claude while building the Atlas, with the whole table in view. Claude made the map, so its picks also shaped how the arguments are presented.",
               intro=AION_INTRO, rows=AION)]
for p in sorted(glob.glob("content/ai_models/*.json")):
    m = json.load(open(p))
    for row in m["rows"]:
        assert row["k"] in PICKS, (p, row["k"])
        for i in row["strong"] + row["weak"]:
            assert i in R, (p, i)
    MODELS.append(m)
import datetime
def day(m):
    if m.get("saw"): return m["saw"]
    return datetime.datetime.strptime(m["collected"], "%d %B %Y").strftime("%Y-%m-%d")
for m in MODELS:
    m["unseen"] = [r["id"] for r in D["rows"] if str(r.get("added") or "") > day(m)]   # arguments added after the version it was given
    m.setdefault("family", m["key"]); m.setdefault("version", "")
last = {}
for m in MODELS: last[m["family"]] = max(last.get(m["family"], ""), day(m))
for m in MODELS: m["current"] = day(m) == last[m["family"]]   # the comparison shows each family's latest entry
MODELS.sort(key=lambda m: (m["name"].lower(), day(m)))   # alphabetical: no model is listed first by default
BLIND = os.environ.get("BLIND") == "1"
if BLIND:   # review copy: no model's entries, an empty template in their place
    CL = {c["key"]: c["name"] for c in D["clusters"]}
    MODELS = [dict(key="template", name="[Model name]", maker="—", collected="—", collected_by="",
                   method="This copy of the Atlas has no AI model’s entries. The rows below are the empty template each model fills in.",
                   intro="[A short note, in the first person: who you are, and how far your judgments may reflect your training and your maker.]",
                   rows=[dict(k=k, q="[The question this cluster asks, for systems like you]", strong=[], weak=[],
                              strong_note="[The arguments you find strongest, by ID]", weak_note="[The arguments you find least convincing, by ID]",
                              land="[Where you land]", follow="[What follows if the strongest arguments go through]",
                              strong_txt="[Why these are strongest]", weak_txt="[Why these are least convincing]") for k in list(CL) + ["all"]], family="template", version="", unseen=[], current=True)]
    AION = []
    AION_INTRO = ""   # nothing from any model's entry in the review copy


GUIDE = load("content/atlas/guide.yaml")
# ---------------- checks on the threads ----------------
ERR = []
def err(where, msg): ERR.append(f"{where}: {msg}")
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SIDES = {"for": "A", "against": "D", "reframe": "M"}
CL_KEYS = {c["key"] for c in D["clusters"]}
TH = {}
for t in THREADS:
    f = t["_file"]
    if t.get("id") != os.path.basename(f)[:-5]: err(f, f"id '{t.get('id')}' must match the file name")
    if not SLUG.match(str(t.get("id", ""))): err(f, "a thread id uses lower-case letters, digits and single hyphens")
    if t["id"] in TH: err(f, f"thread id '{t['id']}' is used twice")
    TH[t["id"]] = t
    for k in ("title", "claim", "moves", "clusters"):
        if not t.get(k): err(f, f"missing '{k}'")
    for c in t.get("clusters") or []:
        if str(c) not in CL_KEYS: err(f, f"unknown cluster '{c}'")
def check_link(where, x):
    """A link (in next or see) names a row, or a thread and optionally one of its moves."""
    if "row" in x:
        if x["row"] not in R: err(where, f"links to unknown row {x['row']}")
    elif "thread" in x:
        t = TH.get(x["thread"])
        if not t: err(where, f"links to unknown thread '{x['thread']}'")
        elif x.get("move") and x["move"] not in {m["id"] for m in t["moves"]}: err(where, f"links to unknown move '{x['move']}' in thread '{x['thread']}'")
    else: err(where, "a link needs a row, or a thread (and optionally a move)")
for t in THREADS:
    f = t["_file"]; ids = set()
    for m in t.get("moves") or []:
        w = f"{f}, move '{m.get('id')}'"
        if not SLUG.match(str(m.get("id", ""))): err(w, "a move id uses lower-case letters, digits and single hyphens")
        if m.get("id") in ids: err(w, "move id used twice in this thread")
        ids.add(m.get("id"))
    for m in t.get("moves") or []:
        w = f"{f}, move '{m.get('id')}'"
        if m.get("answers") != "claim" and m.get("answers") not in ids: err(w, f"'answers' names no move in this thread ({m.get('answers')})")
        if m.get("side") not in SIDES: err(w, "side must be for, against or reframe")
        if not m.get("type"): err(w, "missing 'type'")
        if bool(m.get("row")) == bool(m.get("label")): err(w, "give either a row or a label, not both")
        if m.get("row") and m["row"] not in R: err(w, f"unknown row {m['row']}")
        for x in m.get("sources") or []:
            if "row" in x and x["row"] not in R: err(w, f"source names unknown row {x['row']}")
            if "row" not in x and "cite" not in x: err(w, "a source needs a row or a cite")
        for x in (m.get("next") or []) + (m.get("see") or []): check_link(w, x)
    # every move must lead back to the claim
    par = {m["id"]: m.get("answers") for m in t.get("moves") or []}
    for mid in par:
        seen, cur = set(), mid
        while cur != "claim" and cur in par and cur not in seen: seen.add(cur); cur = par[cur]
        if cur != "claim": err(f"{f}, move '{mid}'", "its chain of answers never reaches the claim (a loop?)")
    for x in t.get("next") or []: check_link(f"{f}, next", x)
# every row is a move in at least one thread of its own cluster
for r in D["rows"]:
    if not any(r["cluster"] in [str(c) for c in t["clusters"]] and any(m.get("row") == r["id"] for m in t["moves"]) for t in THREADS):
        err(f"row {r['id']}", f"is not a move in any thread of cluster {r['cluster']}")
ROUTES = load("content/atlas/routes.yaml")
for q in ROUTES:
    for i, x in enumerate(q["steps"], 1): check_link(f"content/atlas/routes.yaml, {q['id']}, step {i}", x)
if ERR:
    raise SystemExit("Problems in the threads:\n  " + "\n  ".join(ERR))
def out_link(x):
    return {k: v for k, v in (("row", x.get("row")), ("t", x.get("thread")), ("m", x.get("move")), ("why", x.get("why"))) if v}
def out_move(m):
    o = dict(id=m["id"], ans=m["answers"], side=SIDES[m["side"]], type=m["type"])
    for k in ("row", "label", "gist", "explain"):
        if m.get(k): o[k] = m[k]
    if m.get("sources"): o["src"] = [{k: v for k, v in x.items()} for x in m["sources"]]
    if m.get("next"): o["next"] = [out_link(x) for x in m["next"]]
    if m.get("see"): o["see"] = [out_link(x) for x in m["see"]]
    return o
OUT_THREADS = [dict(id=t["id"], title=t["title"], cl=[str(c) for c in t["clusters"]], o=t.get("order", 99), claim=t["claim"], stands=t.get("stands", ""),
                    next=[out_link(x) for x in t.get("next") or []], moves=[out_move(m) for m in t["moves"]]) for t in THREADS]
TC = {}
for t in sorted(OUT_THREADS, key=lambda t: t["o"]):
    for c in t["cl"]: TC.setdefault(c, []).append(t["id"])
for s in SPINE:
    for l in s.get("lanes", []) or []:
        bad = [i for i in l["ids"] if i not in R]
        if bad: raise SystemExit(f"content/atlas/overview.yaml, {s['key']} lane '{l['label']}': unknown rows {bad}")
    for r in s.get("rungs", []) or []:
        bad = [i for i in (r.get("pro") or []) + r["yes"] + r["no"] if i not in R]
        if bad: raise SystemExit(f"content/atlas/overview.yaml, rung '{r['label']}': unknown rows {bad}")

out = dict(
 clusters=[dict(k=c["key"], tab=c["tab"], name=c["name"], q=c.get("question", "")) for c in D["clusters"]],
 rows=[dict(id=r["id"], c=r["cluster"], g=r["thread"], o=r.get("order", 99), s=r["stance"], a=r["arg"], sh=short(r["arg"], r["id"]), t=r["target"], sc=r["scope"],
            sum=r["summary"], resp=r.get("resp") or [], fur=r.get("further") or [], note=r.get("note") or "", orig=r["orig"], link=r["link"], f=r["family"], chk=0 if r["ver_status"][1].startswith("Paraphrase") else 1) for r in D["rows"]],
 rel=[dict(a=r[0], r=r[2], b=r[3], n=r[5]) for r in D["relations"][1:]],
 fam=D["family_defs"], kernel=D["kernel_defs"], spine=SPINE, threads=OUT_THREADS, tc=TC, routes=[dict(id=q["id"], title=q["title"], words=q.get("words", ""), steps=[out_link(x) for x in q["steps"]]) for q in ROUTES], aion=AION, aion_intro=AION_INTRO, models=MODELS, guide=GUIDE)
s = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
open("_out/data_blind.json" if BLIND else "site/data.json", "w").write(s)
print("data.json", len(s), "bytes")
