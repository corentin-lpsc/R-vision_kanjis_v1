import json, os, random, datetime
from PIL import Image, ImageDraw, ImageFont
import subprocess, sys

FONT_PATH = "Klee_One/KleeOne-Regular.ttf"
N = 5
START_SCORE = 15

data = json.load(open("kanji.json", encoding="utf-8"))
by_kanji = {k["kanji"]: k for k in data}
progress = json.load(open("progress.json", encoding="utf-8")) if os.path.exists("progress.json") else {}

def save_progress():
    json.dump(progress, open("progress.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def open_image(path):
    try:
        if sys.platform.startswith("win"):
            os.startfile(path)
        else:
            subprocess.Popen(["xdg-open", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        print(f"  (impossible d'ouvrir l'image : {e})")

def make_image(kanji, prefix):
    folder = os.path.join("sessions", datetime.date.today().isoformat())
    os.makedirs(folder, exist_ok=True)
    font = ImageFont.truetype(FONT_PATH, 300)
    img = Image.new("RGB", (400, 400), "white")
    ImageDraw.Draw(img).text((200, 200), kanji, font=font, fill="black", anchor="mm")
    path = os.path.join(folder, f"{prefix}_{kanji}.png")
    open_image(path)
    img.save(path)
    return path

def show(k):
    print(f"  Niveau : N{k['jlpt']}   Traits : {k['strokes']}")
    print(f"  On'yomi  : {'、'.join(k['on']) or '-'}")
    print(f"  Kun'yomi : {'、'.join(k['kun']) or '-'}")
    print(f"  Sens     : {', '.join(k['meanings'])}")
    words = k.get("words")
    if words is None:
        print(f"  Mots non récupérés (lance : python3 fetch_words.py {k['jlpt']})")
    else:
        for w in words:
            print(f"    {w['written']} ({w['reading']}) : {w['gloss']}")

def learn():
    new = [k for k in data if k["kanji"] not in progress][:N]
    if not new:
        print("Tous les kanji de la liste sont déjà vus.")
        return
    for k in new:
        path = make_image(k["kanji"], "new")
        print(f"\n=== {k['kanji']}  (image : {path})")
        show(k)
        progress[k["kanji"]] = START_SCORE
    save_progress()

def pick_review():
    pool = list(progress)
    chosen = []
    while pool and len(chosen) < N:
        weights = [101 - progress[x] for x in pool]
        x = random.choices(pool, weights=weights)[0]
        chosen.append(x)
        pool.remove(x)
    return chosen

def ask_note():
    while True:
        s = input("  Note de 0 à 5 : ").strip()
        if s in {"0", "1", "2", "3", "4", "5"}:
            return int(s)

def review():
    if not progress:
        print("Aucun kanji appris pour l'instant : choisis d'abord 1.")
        return
    for x in pick_review():
        k = by_kanji[x]
        path = make_image(x, "rev")
        print(f"\n=== Image : {path}   (score actuel : {progress[x]:.0f} %)")
        input("  Entrée pour voir la réponse...")
        print(f"  Kanji : {x}")
        show(k)
        note = ask_note()
        progress[x] = min(100, progress[x] + 1 + 2.8 * note)
        print(f"  Nouveau score : {progress[x]:.0f} %")
        save_progress()

def review_readings():
    if not progress:
        print("Aucun kanji appris pour l'instant : choisis d'abord 1.")
        return
    for x in pick_review():
        k = by_kanji[x]
        print(f"\n=== Score actuel : {progress[x]:.0f} %")
        print(f"  On'yomi  : {'、'.join(k['on']) or '-'}")
        print(f"  Kun'yomi : {'、'.join(k['kun']) or '-'}")
        input("  Quel kanji ? Entrée pour voir la réponse...")
        path = make_image(x, "read")
        print(f"  Réponse : {x}  (image : {path})")
        print(f"  Sens    : {', '.join(k['meanings'])}")
        note = ask_note()
        progress[x] = min(100, progress[x] + 1 + 2.8 * note)
        print(f"  Nouveau score : {progress[x]:.0f} %")
        save_progress()

print("1 = apprendre de nouveaux kanji")
print("2 = réviser des kanji")
print("3 = réviser à partir des lectures (on / kun)")
choice = input("Choix : ").strip()
if choice == "1":
    learn()
elif choice == "2":
    review()
elif choice == "3":
    review_readings()
else:
    print("Choix invalide.")