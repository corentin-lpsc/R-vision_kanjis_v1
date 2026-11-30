import os, re

SVG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kanjivg", "kanji")
TOKEN = re.compile(r"([MmCcSsLlHhVvZz])|(-?\d*\.?\d+(?:e-?\d+)?)")
ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Z": 0}


def cubic(p0, p1, p2, p3, steps):
    out = []
    for i in range(1, steps + 1):
        t = i / steps
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def parse_path(d, steps=10):
    cmds = []
    for c, n in TOKEN.findall(d):
        if c:
            cmds.append([c, []])
        else:
            cmds[-1][1].append(float(n))

    points, cur, last_c2 = [], (0.0, 0.0), None
    for c, a in cmds:
        kind, rel = c.upper(), c.islower()
        if kind == "Z":
            continue
        n = ARGS[kind]
        for i in range(0, len(a), n):
            v = a[i:i + n]
            if len(v) < n:
                break
            ox, oy = cur if rel else (0.0, 0.0)
            if kind == "M":
                cur = (v[0] + ox, v[1] + oy)
                points.append(cur)
                last_c2 = None
                kind = "L"  # les paires suivantes d'un M sont des L
            elif kind == "L":
                cur = (v[0] + ox, v[1] + oy)
                points.append(cur)
                last_c2 = None
            elif kind == "H":
                cur = (v[0] + ox, cur[1])
                points.append(cur)
                last_c2 = None
            elif kind == "V":
                cur = (cur[0], v[0] + oy)
                points.append(cur)
                last_c2 = None
            elif kind == "C":
                p1, p2, p3 = (v[0] + ox, v[1] + oy), (v[2] + ox, v[3] + oy), (v[4] + ox, v[5] + oy)
                points.extend(cubic(cur, p1, p2, p3, steps))
                cur, last_c2 = p3, p2
            elif kind == "S":
                p1 = (2 * cur[0] - last_c2[0], 2 * cur[1] - last_c2[1]) if last_c2 else cur
                p2, p3 = (v[0] + ox, v[1] + oy), (v[2] + ox, v[3] + oy)
                points.extend(cubic(cur, p1, p2, p3, steps))
                cur, last_c2 = p3, p2
    return points


def load_strokes(kanji):
    """Liste de traits, chaque trait étant une liste de points (x, y) sur 109 x 109."""
    path = os.path.join(SVG_DIR, f"{ord(kanji):05x}.svg")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        text = f.read()
    ds = re.findall(r'<path id="kvg:[0-9a-f]+-s\d+"[^>]*? d="([^"]+)"', text)
    return [parse_path(d) for d in ds] or None


if __name__ == "__main__":
    s = load_strokes("日")
    print(len(s), "traits")
    print([len(t) for t in s], "points par trait")
    print(s[0][:3])