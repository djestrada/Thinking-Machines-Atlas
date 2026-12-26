"""Collect AI on AI entries. See content/ai_models/README.md.

  ai_entry.py request OUT.md                       write the one file every model is given (needs _out/data_blind.json)
  ai_entry.py collect MODEL [--runs 3]             ask a model through OpenRouter (needs OPENROUTER_API_KEY) and import it
  ai_entry.py import --name N --maker M --version V --method TEXT ANSWER.md [ANSWER2.md ...]
  ai_entry.py issue BODY.md                        import the answers pasted into the "Add an AI entry" issue form
  ai_entry.py new-models [--days 32]               list models released lately by the makers below
"""
import argparse, datetime, glob, json, os, re, sys, urllib.error, urllib.request, yaml
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE)
DIR = "content/ai_models"
API = os.environ.get("AI_ENTRY_API", "https://openrouter.ai/api/v1")
# OpenRouter prefix: (name shown, maker, family). Entries of one family share a colour, and the comparison shows the latest.
MAKERS = {"anthropic": ("Claude", "Anthropic", "claude"), "openai": ("ChatGPT", "OpenAI", "chatgpt"), "google": ("Gemini", "Google", "gemini"),
          "x-ai": ("Grok", "xAI", "grok"), "z-ai": ("GLM", "Z.ai", "glm"), "qwen": ("Qwen", "Alibaba", "qwen"),
          "deepseek": ("DeepSeek", "DeepSeek", "deepseek"), "mistralai": ("Mistral", "Mistral AI", "mistral"),
          "meta-llama": ("Llama", "Meta", "llama"), "moonshotai": ("Kimi", "Moonshot AI", "kimi")}
KEYS = [str(i) for i in range(1, 12)] + ["all"]
ID = re.compile(r"(?<![\d.])(\d{1,2}\.\d{2})(?![\d.])")
today = lambda: datetime.date.today()
slug = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

def known_ids(): return {os.path.basename(p)[:-5] for p in glob.glob("content/rows/*/*.yaml")}

def parse(text, ids):
    """Read an answer. Returns (intro, rows) or raises ValueError listing every problem."""
    bad, rows, first = [], {}, None
    lines = text.replace("\r", "").splitlines()
    for n, line in enumerate(lines):
        if not line.strip().startswith("|"): continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        lab = re.sub(r"[*_`]", "", c[0]).strip()
        k = "all" if lab.lower().startswith("overall") else (re.match(r"(\d{1,2})\.", lab) or [None, None])[1]
        if k not in KEYS or not any(c[1:]): continue
        if first is None: first = n
        if len(c) != 6: bad.append(f"row '{lab}' has {len(c)} columns, not 6"); continue
        if k in rows: bad.append(f"row '{lab}' appears twice"); continue
        picks = {w: list(dict.fromkeys(ID.findall(t))) for w, t in (("strong", c[2]), ("weak", c[3]))}
        for w, v in picks.items():
            unknown = [i for i in v if i not in ids]
            if unknown: bad.append(f"row '{lab}' names arguments that do not exist: {', '.join(unknown)}")
        rows[k] = dict(k=k, q=c[1], strong=picks["strong"], weak=picks["weak"], strong_note="" if picks["strong"] else c[2],
                       weak_note="" if picks["weak"] else c[3], strong_txt=c[2], weak_txt=c[3], land=c[4], follow=c[5])
    missing = [k for k in KEYS if k not in rows]
    if missing: bad.append("missing rows: " + ", ".join(missing))
    intro = ""
    for line in reversed(lines[:first or 0]):   # the last italic paragraph before the table
        m = re.fullmatch(r"\s*[*_]([^*]{40,})[*_]\s*", line)
        if m: intro = m[1].strip(); break
    if not intro: bad.append("no introductory paragraph in italics before the table")
    if bad: raise ValueError("; ".join(bad))
    return intro, [rows[k] for k in KEYS]

def save(name, maker, version, family, method, answers):
    ids, good, notes = known_ids(), [], []
    for i, a in enumerate(answers, 1):
        try: good.append((i, a, parse(a, ids)))
        except ValueError as e: notes.append(f"Answer {i} could not be read: {e}")
    if not good: raise SystemExit("No usable answer.\n" + "\n".join(notes))
    key = slug(f"{family} {version}") if version else family
    intro, rows = good[0][2]      # the first usable answer is shown; it is never chosen by its content
    m = dict(key=key, family=family, name=name, version=version, maker=maker, collected=today().strftime("%-d %B %Y"), saw=today().isoformat(),
             collected_by="Daniel Estrada", method=method + (" " + " ".join(notes) if notes else ""), intro=intro, rows=rows)
    if len(good) > 1: m["runs"] = [{r["k"]: dict(strong=r["strong"], weak=r["weak"]) for r in g[2][1]} for g in good]
    out = f"{DIR}/{key}.json"
    if os.path.exists(out): raise SystemExit(f"{out} exists already. Delete it first if you mean to replace that entry.")
    json.dump(m, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.makedirs(f"{DIR}/answers", exist_ok=True)
    for i, a in enumerate(answers, 1): open(f"{DIR}/answers/{key}-{i}.md", "w", encoding="utf-8").write(a.strip() + "\n")
    print(f"wrote {out} from {len(good)} of {len(answers)} answers"); [print(n) for n in notes]
    if os.environ.get("GITHUB_OUTPUT"): open(os.environ["GITHUB_OUTPUT"], "a").write(f"key={key}\n")

def request_file(out):
    D = json.load(open("_out/data_blind.json", encoding="utf-8")); C = {c["k"]: c for c in D["clusters"]}
    t = [open(f"{DIR}/AI_on_AI_prompt.md", encoding="utf-8").read().strip(), "\n\n---\n\n# DOCUMENT 1. The arguments\n"]
    for c in D["clusters"]:
        t.append(f"\n## {c['name']}\n\nThe cluster's question: {c['q']}\n")
        for r in sorted((r for r in D["rows"] if r["c"] == c["k"]), key=lambda r: r["o"]):
            t.append(f"\n### {r['id']} {r['a']} [{r['s']}]\n\n{r['sum']}\n\nSource: {r['orig']}\n")
            for lab, v in (("Responses", r["resp"]), ("Further reading", r["fur"])):
                if v: t.append(f"\n{lab}:\n" + "\n".join("- " + x for x in v) + "\n")
    t.append("\n---\n\n# DOCUMENT 2. The Atlas as text\n\n" + open("_out/review/Atlas_diagram_as_text.md", encoding="utf-8").read().strip())
    t.append("\n\n---\n\nEND OF FILE. Now follow the instructions at the top.\n")
    s = "".join(t); os.makedirs(os.path.dirname(out) or ".", exist_ok=True); open(out, "w", encoding="utf-8").write(s)
    print(f"{out}: {len(s)} characters, {len(D['rows'])} arguments")

def call(path, body=None):
    h = {"Content-Type": "application/json"}
    if body: h["Authorization"] = "Bearer " + os.environ["OPENROUTER_API_KEY"]
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, headers=h)
    try: return json.load(urllib.request.urlopen(req, timeout=1500))
    except urllib.error.HTTPError as e: raise SystemExit(f"OpenRouter answered {e.code}: {e.read().decode(errors='replace')[:600]}")

def collect(model, runs):
    if not os.environ.get("OPENROUTER_API_KEY"): raise SystemExit("OPENROUTER_API_KEY is not set. Add it under Settings > Secrets and variables > Actions.")
    info = next((m for m in call("/models")["data"] if m["id"] == model), None)
    if not info: raise SystemExit(f"OpenRouter has no model called '{model}'. Copy the exact ID from openrouter.ai/models.")
    pre = model.split("/")[0]; name, maker, fam = MAKERS.get(pre, (pre, pre, slug(pre)))
    version = re.sub(r"^" + re.escape(name) + r"\s+", "", info["name"].split(": ", 1)[-1], flags=re.I)
    text, answers, cost = open("_out/ai_on_ai_request.md", encoding="utf-8").read(), [], 0
    for i in range(runs):
        r = call("/chat/completions", dict(model=model, messages=[dict(role="user", content=text)], max_tokens=32000))
        if r.get("error"): raise SystemExit(f"Run {i+1} failed: {r['error']}")
        ch = r["choices"][0]; answers.append(ch["message"].get("content") or ""); cost += (r.get("usage") or {}).get("cost") or 0
        os.makedirs("_out/answers", exist_ok=True); open(f"_out/answers/run-{i+1}.md", "w", encoding="utf-8").write(answers[-1])   # kept even if it cannot be imported
        print(f"run {i+1}: {len(answers[-1])} characters, finish: {ch.get('finish_reason')}")
    print(f"cost reported by OpenRouter: ${cost:.2f}")
    save(name, maker, version, fam, f"{name} ({model}) was sent the standard request file through OpenRouter, with no earlier conversation, no memory and no web access. It was asked {runs} time{'s' if runs != 1 else ''}, each in a separate session.", answers)

def from_issue(path):
    t = open(path, encoding="utf-8").read().replace("\r", "")
    labs = ["Model name", "Version", "Maker", "How it was collected", "Answer", "Second answer", "Third answer"]
    at = sorted((m.start(), m.end(), l) for l in labs for m in [re.search(rf"^### {re.escape(l)}\s*$", t, re.M)] if m)
    f = {l: t[e:(at[i+1][0] if i + 1 < len(at) else len(t))].strip() for i, (_, e, l) in enumerate(at)}
    f = {k: "" if v == "_No response_" else v for k, v in f.items()}
    for k in ("Model name", "Maker", "How it was collected", "Answer"):
        if not f.get(k): raise SystemExit(f"The form's '{k}' field is empty.")
    name = f["Model name"].splitlines()[0]; fam = next((v[2] for v in MAKERS.values() if v[0].lower() == name.lower()), slug(name))
    save(name, f["Maker"].splitlines()[0], f.get("Version", "").split("\n")[0], fam, " ".join(f["How it was collected"].split()), [a for a in (f["Answer"], f.get("Second answer"), f.get("Third answer")) if a])

def new_models(days):
    since = datetime.datetime.now(datetime.timezone.utc).timestamp() - days * 86400
    L = [m for m in call("/models")["data"] if m.get("created", 0) > since and m["id"].split("/")[0] in MAKERS and ":" not in m["id"]]
    for m in sorted(L, key=lambda m: m["id"]): print(f"- `{m['id']}` {m['name']}, {datetime.date.fromtimestamp(m['created']).isoformat()}")

if __name__ == "__main__":
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("request"); a.add_argument("out")
    a = s.add_parser("collect"); a.add_argument("model"); a.add_argument("--runs", type=int, default=3)
    a = s.add_parser("import"); a.add_argument("answers", nargs="+"); [a.add_argument("--" + k, default="") for k in ("name", "maker", "version", "method")]
    a = s.add_parser("issue"); a.add_argument("body")
    a = s.add_parser("new-models"); a.add_argument("--days", type=int, default=32)
    x = p.parse_args()
    if x.cmd == "request": request_file(x.out)
    elif x.cmd == "collect": collect(x.model.strip(), max(1, min(x.runs, 5)))
    elif x.cmd == "issue": from_issue(x.body)
    elif x.cmd == "new-models": new_models(x.days)
    else:
        fam = next((v[2] for v in MAKERS.values() if v[0].lower() == x.name.lower()), slug(x.name))
        save(x.name, x.maker, x.version, fam, x.method, [open(q, encoding="utf-8").read() for q in x.answers])
