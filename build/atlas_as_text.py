"""Plain-text version of the Atlas (overview and threads), for screen readers and for reviewers whose file readers cannot take the full HTML."""
import json, sys
D = json.load(open(sys.argv[1])); out = sys.argv[2]
R = {r["id"]: r for r in D["rows"]}
nm = lambda i: f"{i} {R[i]['a']} [{R[i]['s']}]"
L = ["# Atlas of Machine Minds: the diagram as text", "",
     "Created and edited by Daniel Estrada (NJIT). Drafted and built with Claude (Anthropic). This file reproduces the structure of the interactive Atlas: "
     "the overview (five questions, Q0 to Q4, with each argument placed under the answer it gives) and the threads for each cluster. "
     "Argument IDs match the workbook, which has the summaries and sources. Stance in brackets is relative to the cluster's question: For, Against or Deflationary.", "",
     "## Part A. The overview", ""]
for s in D["spine"]:
    L += [f"### {s['key']}. {s['q']}", "", s["lede"], ""]
    if "gate" in s:
        g = s["gate"]; L += [f"**{g['label']}**", f"- No, in principle: " + "; ".join(nm(i) for i in g["no"]), f"- Possible, but feasible? (practical limits): " + "; ".join(nm(i) for i in g.get("practice", [])), f"- Yes: " + "; ".join(nm(i) for i in g["yes"])]
        if g.get("note"): L.append(f"- Note: {g['note']}")
        if g.get("reply"): L.append(f"- {g['reply']}")
        L += ["", f"**The ladder** (rungs from thin to thick). For each rung: arguments that propose it ({s.get('pro_label','proposes')}); "
                  f"that say machines can meet it ({s.get('yes_label','yes')}); that say they cannot ({s.get('no_label','no')}).", ""]
        for n, r in enumerate(s["rungs"], 1):
            if r.get("step"): L.append(f"   *Step from rung {n-1}:* {r['step']}")
            L.append(f"{n}. **{r['label']}.** {r['why']}")
            for jp in r.get("jumps", []): L.append(f"   - {'Jump ahead' if jp['to'] > n else 'Back'} to rung {jp['to']}: {jp['text']}")
            for lab, key in (("Proposes it", "pro"), ("Machines can meet it", "yes"), ("Machines cannot", "no")):
                if r[key]: L.append(f"   - {lab}: " + "; ".join(nm(i) for i in r[key]))
        L.append("")
    for ln in s.get("lanes", []):
        L.append(f"- **{ln['label']}**" + (f" ({ln['note']})" if ln.get("note") else ""))
        for i in ln["ids"]: L.append(f"  - {nm(i)}")
    if s.get("next"): L += ["", f"*Connector to the next question:* {s['next']}"]
    L.append("")
SIDE = {"A": "Affirms the claim", "M": "Reframes", "D": "Denies the claim"}
TH = {t["id"]: t for t in D["threads"]}
def lk(x):
    if x.get("row"): return f"{x['row']} {R[x['row']]['a']}" + (f" ({x['why']})" if x.get("why") else "")
    t = TH[x["t"]]; m = next((m for m in t["moves"] if m["id"] == x.get("m")), None)
    return f"thread '{t['title']}'" + (f", move '{m['id']}'" if m else "") + (f" ({x['why']})" if x.get("why") else "")
L += ["## Part B. The threads, cluster by cluster", "",
      "Each thread has a contested claim and moves, each indented under the move it answers. Side: Affirms the claim, Denies it, or Reframes the question. "
      "The stance in brackets is the argument's stance on its cluster's question in the workbook; the side is its role in this thread, so the two can differ "
      "(for example, connectionism is For machine minds but Denies that thinking is symbol manipulation).", ""]
for c in D["clusters"]:
    for x, tid in enumerate(D["tc"].get(c["k"], []), 1):
        t = TH[tid]
        L += [f"### Cluster {c['name']}: thread {x}. {t['title']}", "", f"**Contested claim:** {t['claim']}", ""]
        kids = {}
        for m in t["moves"]: kids.setdefault(m["ans"], []).append(m)
        def walk(key, depth):
            for m in kids.get(key, []):
                who = nm(m["row"]) if m.get("row") else m["label"]
                line = "  " * depth + f"- {SIDE[m['side']]}, {m['type']}: {who}."
                if m.get("gist"): line += f" {m['gist']}"
                for src in m.get("src", []):
                    line += f" [{src.get('role', 'Source')}: " + (nm(src["row"]) if src.get("row") else src.get("cite", "")) + "]"
                if m.get("next"): line += " (Continues in: " + "; ".join(lk(y) for y in m["next"]) + ")"
                L.append(line)
                walk(m["id"], depth + 1)
        walk("claim", 0)
        L += ["", f"**Where it stands:** {t['stands']}", ""]
        if t["next"]: L += ["**Where the argument goes next:** " + "; ".join(lk(y) for y in t["next"]), ""]
open(out, "w").write("\n".join(L)); print(len("\n".join(L)), "chars")
