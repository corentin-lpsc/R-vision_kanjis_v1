import json, time, urllib.request, urllib.parse


BASE = "https://kanjiapi.dev/v1"

def get(path):
    url = f"{BASE}/{urllib.parse.quote(path)}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

joyo = get("kanji/joyo")
data = []
for i, k in enumerate(joyo):
    d = get(f"kanji/{k}")
    if d["jlpt"]:
        data.append({
            "kanji": k,
            "jlpt": d["jlpt"],
            "on": d["on_readings"],
            "kun": d["kun_readings"],
            "meanings": d["meanings"],
            "strokes": d["stroke_count"],
        })
    if i % 100 == 0:
        print(i, len(joyo))
    time.sleep(0.05)

data.sort(key=lambda x: (-x["jlpt"], x["strokes"]))
json.dump(data, open("kanji.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for n in (5, 4, 3, 2, 1):
    print(f"N{n}:", sum(1 for x in data if x["jlpt"] == n))