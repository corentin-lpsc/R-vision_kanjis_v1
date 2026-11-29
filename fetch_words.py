import json, re, sys, time, urllib.parse, urllib.request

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
    cands = []
    for w in get(f"words/{kanji}"):
        gloss = w["meanings"][0]["glosses"][0]
        for v in w["variants"]:
            if v["priorities"] and kanji in v["written"] and 1 < len(v["written"]) <= 3 and not re.search(r"[0-9０-９]", v["written"]):
                cands.append(((0 if "ichi1" in v["priorities"] else 1, nf_rank(v["priorities"])), v["written"], v["pronounced"], gloss))
                break
    cands.sort()
    seen, out = set(), []
    for _, written, pron, gloss in cands:
        if written not in seen:
            seen.add(written)
            out.append({"written": written, "reading": pron, "gloss": gloss})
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
