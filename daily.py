import json, os, random, tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageDraw, ImageFont, ImageTk
from strokes import load_strokes
import tkinter.font as tkfont

BASE = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(BASE, "Klee_One", "KleeOne-Regular.ttf")
KANJI_PATH = os.path.join(BASE, "kanji.json")
PROGRESS_PATH = os.path.join(BASE, "progress.json")

N = 5
MIXED_N = 20
START_SCORE = 15
POINTS_PER_NOTE = 2.4


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.zoom = 1.0
        self.img_px = 280
        self.base_sizes = {n: tkfont.nametofont(n).cget("size")
                           for n in ("TkDefaultFont", "TkTextFont", "TkMenuFont")}
        self.title_font = tkfont.nametofont("TkDefaultFont").copy()
        self.title_font.configure(size=20, weight="bold")
        self.text_font = tkfont.nametofont("TkDefaultFont").copy()
        self.text_font.configure(size=12)
        self.title("Kanji quotidiens")
        self.geometry("580x780")
        with open(KANJI_PATH, encoding="utf-8") as f:
            self.data = json.load(f)
        self.by_kanji = {k["kanji"]: k for k in self.data}
        if os.path.exists(PROGRESS_PATH):
            with open(PROGRESS_PATH, encoding="utf-8") as f:
                self.progress = json.load(f)
        else:
            self.progress = {}
        self.photo = None
        self.anim_id = None
        self.stage = None
        self.items = []
        self.index = 0
        self.container = tk.Frame(self, padx=20, pady=15)
        self.container.pack(fill="both", expand=True)
        self.bind("<Key>", self.on_key)
        for seq in ("<Control-plus>", "<Control-equal>", "<Control-KP_Add>"):
            self.bind(seq, lambda e: self.set_zoom(1.1))
        for seq in ("<Control-minus>", "<Control-KP_Subtract>"):
            self.bind(seq, lambda e: self.set_zoom(1 / 1.1))
        self.bind("<Control-0>", lambda e: self.set_zoom(1 / self.zoom))
        self.show_menu()

    # ---------- utilitaires ----------
    def save_progress(self):
        with open(PROGRESS_PATH, "w", encoding="utf-8") as f:
            json.dump(self.progress, f, ensure_ascii=False, indent=1)

    def clear(self):
        if self.anim_id:
            self.after_cancel(self.anim_id)
            self.anim_id = None
        for w in self.container.winfo_children():
            w.destroy()

    def make_photo(self, kanji):
        size = self.img_px
        font = ImageFont.truetype(FONT_PATH, int(size * 0.78))
        img = Image.new("RGB", (size, size), "white")
        ImageDraw.Draw(img).text((size // 2, size // 2), kanji, font=font, fill="black", anchor="mm")
        self.photo = ImageTk.PhotoImage(img)
        return self.photo
    
    def play_strokes(self, frame, kanji):
        data = load_strokes(kanji)
        if not data:
            return
        if self.anim_id:
            self.after_cancel(self.anim_id)
            self.anim_id = None
        for w in frame.winfo_children():
            w.destroy()
        size = 280
        scale = size / 109
        canvas = tk.Canvas(frame, width=size, height=size, bg="white", highlightthickness=0)
        canvas.pack()

        def step(si, pi):
            if si >= len(data):
                self.anim_id = None
                return
            pts = data[si]
            if pi >= len(pts) - 1:
                self.anim_id = self.after(250, step, si + 1, 0)
                return
            a, b = pts[pi], pts[pi + 1]
            canvas.create_line(a[0] * scale, a[1] * scale, b[0] * scale, b[1] * scale,
                               width=5, capstyle=tk.ROUND, fill="black")
            self.anim_id = self.after(12, step, si, pi + 1)

        step(0, 0)

    def pick_review(self, n):
        pool = list(self.progress)
        chosen = []
        while pool and len(chosen) < n:
            weights = [101 - self.progress[x] for x in pool]
            x = random.choices(pool, weights=weights)[0]
            chosen.append(x)
            pool.remove(x)
        return chosen

    def details(self, k, with_words):
        lines = [
            f"On'yomi : {'、'.join(k['on']) or '-'}",
            f"Kun'yomi : {'、'.join(k['kun']) or '-'}",
            f"Sens : {', '.join(k['meanings'])}",
        ]
        if with_words and k.get("words"):
            lines.append("")
            lines += [f"{w['written']} ({w['reading']}) : {w['gloss']}" for w in k["words"]]
        return "\n".join(lines)

    def set_zoom(self, factor):
        self.zoom = max(0.6, min(3.0, round(self.zoom * factor, 2)))
        for name, base in self.base_sizes.items():
            tkfont.nametofont(name).configure(size=int(round(base * self.zoom)))
        self.title_font.configure(size=int(round(20 * self.zoom)))
        self.text_font.configure(size=int(round(12 * self.zoom)))
        self.img_px = int(280 * self.zoom)
        self.refresh()

    def refresh(self):
        if self.stage == "question":
            self.render(False)
        elif self.stage in ("next", "rate"):
            self.render(True)
        else:
            self.show_menu()

    # ---------- menu ----------
    def show_menu(self, message=""):
        self.stage = None
        self.clear()
        tk.Label(self.container, text="Kanji quotidiens", font=self.title_font).pack(pady=(30, 20))
        entries = [
            ("1 - Apprendre de nouveaux kanji", self.start_learn),
            ("2 - Réviser des kanji", lambda: self.start_review("review")),
            ("3 - Réviser à partir des lectures (on / kun)", lambda: self.start_review("readings")),
            ("4 - Révision mixte (20 kanji)", lambda: self.start_review("mixed")),
        ]
        for text, cmd in entries:
            tk.Button(self.container, text=text, command=cmd, width=42, pady=8).pack(pady=6)
        tk.Label(self.container, text=message, fg="firebrick", wraplength=int(500 * self.zoom), justify="center").pack(pady=20)
        learned = len(self.progress)
        tk.Label(self.container, text=f"{learned} kanji appris").pack(side="bottom")

    # ---------- démarrage des modes ----------
    def start_learn(self):
        new = [k for k in self.data if k["kanji"] not in self.progress][:N]
        if not new:
            self.show_menu("Tous les kanji de la liste sont déjà vus.")
            return
        missing = sorted({k["jlpt"] for k in new if "words" not in k}, reverse=True)
        if missing:
            cmds = "\n".join(f"python3 fetch_words.py {n}" for n in missing)
            self.show_menu("Nouveau niveau atteint : les mots ne sont pas encore récupérés.\n"
                           f"Lance dans un terminal :\n{cmds}\nPuis relance le programme.")
            return
        self.start_session([(k["kanji"], "learn", True) for k in new])

    def start_review(self, mode):
        if not self.progress:
            self.show_menu("Aucun kanji appris pour l'instant : choisis d'abord le mode 1.")
            return
        if mode == "review":
            items = [(x, "kanji", True) for x in self.pick_review(N)]
        elif mode == "readings":
            items = [(x, "lectures", True) for x in self.pick_review(N)]
        else:
            items = [(x, random.choices(["lectures", "kanji", "sens"], weights=[2, 2, 1])[0], True)
                     for x in self.pick_review(MIXED_N)]
        self.start_session(items)

    def start_session(self, items):
        self.items = items
        self.index = 0
        self.show_item()

    # ---------- affichage d'un kanji ----------
    def show_item(self):
        if self.index >= len(self.items):
            self.show_menu("Session terminée.")
            return
        x, kind, with_words = self.items[self.index]
        if kind == "learn" and x not in self.progress:
            self.progress[x] = START_SCORE
            self.save_progress()
        self.render(answered=(kind == "learn"))

    def render(self, answered):
        x, kind, with_words = self.items[self.index]
        k = self.by_kanji[x]
        self.clear()

        header = f"{self.index + 1} / {len(self.items)}"
        if kind != "learn":
            header += f"     Score : {self.progress[x]:.0f} %"
        tk.Label(self.container, text=header).pack(pady=(0, 8))

        img_frame = tk.Frame(self.container, width=self.img_px, height=self.img_px)        
        img_frame.pack_propagate(False)
        img_frame.pack()
        show_image = answered or kind in ("kanji", "learn")
        if show_image:
            tk.Label(img_frame, image=self.make_photo(x)).pack(expand=True, fill="both")
        if show_image:
            tk.Button(self.container, text="Voir le tracé",
                      command=lambda: self.play_strokes(img_frame, x)).pack(pady=(6, 0))
        if answered:
            text = self.details(k, with_words)
        elif kind == "lectures":
            text = (f"On'yomi : {'、'.join(k['on']) or '-'}\n"
                    f"Kun'yomi : {'、'.join(k['kun']) or '-'}\n\nQuel kanji ?")
        elif kind == "sens":
            text = f"Sens : {', '.join(k['meanings'])}\n\nQuel kanji et quelles lectures ?"
        else:
            text = "Quelles lectures ? Quel sens ?"
        tk.Label(self.container, text=text, justify="left", anchor="w",
                 wraplength=int(520 * self.zoom), font=self.text_font).pack(pady=12, fill="x")

        buttons = tk.Frame(self.container)
        buttons.pack(side="bottom", pady=5)
        tk.Button(self.container, text="Retour au menu", command=self.show_menu).pack(side="bottom", pady=5)
        if kind == "learn":
            self.stage = "next"
            tk.Button(buttons, text="Suivant (Entrée)", command=self.next_item, width=20, pady=6).pack()
        elif not answered:
            self.stage = "question"
            tk.Button(buttons, text="Voir la réponse (Entrée)", command=lambda: self.render(True),
                      width=24, pady=6).pack()
        else:
            self.stage = "rate"
            tk.Label(buttons, text="Ta note (0 à 5) :").pack()
            row = tk.Frame(buttons)
            row.pack(pady=4)
            for n in range(6):
                tk.Button(row, text=str(n), width=4, pady=6, command=lambda n=n: self.rate(n)).pack(side="left", padx=3)

    def rate(self, note):
        x = self.items[self.index][0]
        self.progress[x] = min(100, self.progress[x] + POINTS_PER_NOTE * note)
        self.save_progress()
        self.next_item()

    def next_item(self):
        self.index += 1
        self.show_item()

    def on_key(self, event):
        if self.stage == "question" and event.keysym in ("Return", "space"):
            self.render(True)
        elif self.stage == "next" and event.keysym in ("Return", "space"):
            self.next_item()
        elif self.stage == "rate" and event.char and event.char in "012345":
            self.rate(int(event.char))


if __name__ == "__main__":
    if not os.path.exists(KANJI_PATH):
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Données manquantes",
                             "kanji.json est introuvable.\nLance d'abord :\npython3 fetch_kanji.py\npython3 fetch_words.py 5")
    else:
        App().mainloop()