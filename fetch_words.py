import json, re, sys, time, urllib.parse, urllib.request
from wordfreq import zipf_frequency

BASE = "https://kanjiapi.dev/v1"
LEVEL = int(sys.argv[1]) if len(sys.argv) > 1 else 5

def get(path):
    url = f"{BASE}/{urllib.parse.quote(path)}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

def nf_rank(priorities):
    # plus petit = plus fréquent ; 99 si pas de bande nf
    nfs = [int(m.group(1)) for p in priorities if (m := re.fullmatch(r"nf(\d+)", p))]
    return min(nfs) if nfs else 99

def best_words(kanji, n=10):
    found = {}
    for w in get(f"words/{kanji}"):
        gloss = w["meanings"][0]["glosses"][0]
        for v in w["variants"]:
            wr = v["written"]
            if not v["priorities"] or kanji not in wr or not (1 < len(wr) <= 3) or re.search(r"[0-9０-９]", wr):
                continue
            has_prio = bool(v["priorities"])
            cur = found.get(wr)
            # pour un même mot, on garde la lecture marquée comme courante
            if cur is None or (has_prio and not cur["prio"]):
                found[wr] = {"written": wr, "reading": v["pronounced"], "gloss": gloss, "prio": has_prio}
    ranked = sorted(found.values(), key=lambda c: (-zipf_frequency(c["written"], "ja"), c["written"]))
    out = []
    for c in ranked:
        w = c["written"]
        if w.endswith(tuple("のでにはをがもとかへや")):
            continue
        if any(o["written"] in w for o in out):
            continue
        out.append({"written": w, "reading": c["reading"], "gloss": c["gloss"]})
        if len(out) == n:
            break
    return out

data = json.load(open("kanji.json", encoding="utf-8"))
for k in data:
    if k["jlpt"] == LEVEL:
        k["words"] = best_words(k["kanji"])
        print(k["kanji"], [w["written"] for w in k["words"]])
        time.sleep(0.05)

json.dump(data, open("kanji.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
