#!/usr/bin/env python3
"""Generate animated contribution-square SVG cards for the GitHub profile README.
Every card builds itself out of squares, holds, clears, and rebuilds (SMIL animation,
since a README cannot run JavaScript). Run daily by GitHub Actions to refresh stats.
"""
import json, os, re, sys, urllib.request

USER = "tusharsharma70880"
ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)
CYCLE = 14.0  # seconds per build-hold-clear loop

PALETTES = {
    "dark":  dict(bg="#0d1117", panel="#161b22", border="#30363d", text="#e6edf3",
                  muted="#8b949e", levels=["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
                  accent="#39d353", yellow="#e3b341"),
    "light": dict(bg="#ffffff", panel="#f6f8fa", border="#d0d7de", text="#1f2328",
                  muted="#59636e", levels=["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
                  accent="#1a7f37", yellow="#9a6700"),
}
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

def anim(begin, dur=0.5):
    """Fade/scale-in at `begin`, hold, clear near end of cycle, loop."""
    b = begin / CYCLE; e = min((begin + dur) / CYCLE, 0.72)
    return (f'<animate attributeName="opacity" dur="{CYCLE}s" repeatCount="indefinite" '
            f'keyTimes="0;{b:.3f};{e:.3f};0.86;0.94;1" values="0;0;1;1;0;0"/>')

def sq(x, y, s, fill, begin, r=2):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="{r}" fill="{fill}" opacity="0">'
            f'{anim(begin)}</rect>')

def grouped_squares(items):
    """items: (x,y,s,fill,begin,r). Groups rects by begin-bucket+fill under one <g> animation."""
    from collections import defaultdict
    groups = defaultdict(list)
    for x, y, s, fill, begin, r in items:
        groups[(round(begin, 1), fill)].append(f'M{x:.0f} {y:.0f}h{s}v{s}h-{s}z')
    out = []
    for (begin, fill), rects in sorted(groups.items()):
        out.append(f'<path fill="{fill}" opacity="0" d="{"".join(rects)}">{anim(begin)}</path>')
    return "".join(out)

def txt(x, y, s, size, fill, begin, anchor="start", weight="400", spacing="0"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'letter-spacing="{spacing}" fill="{fill}" text-anchor="{anchor}" opacity="0">{s}{anim(begin)}</text>')

def card(w, h, p, inner):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<rect width="{w}" height="{h}" rx="12" fill="{p["bg"]}" stroke="{p["border"]}"/>'
            f'{inner}</svg>')

# 5x7 pixel font for the name
PIX = {
 'T':["11111","00100","00100","00100","00100","00100","00100"],
 'U':["10001","10001","10001","10001","10001","10001","01110"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'H':["10001","10001","10001","11111","10001","10001","10001"],
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 'R':["11110","10001","10001","11110","10100","10010","10001"],
 'M':["10001","11011","10101","10101","10001","10001","10001"],
 ' ':["00000"]*7,
}

def photo_grid(p, x0, y0, cell=5, gap=1.6, n=40):
    with open(os.path.join(ROOT, "photo-grid.json")) as f:
        grid = json.load(f)
    items = []
    for j in range(n):
        for i in range(n):
            items.append((x0 + i*(cell+gap), y0 + j*(cell+gap), cell,
                          p["levels"][grid[j][i]], 0.15 + (i + j) * 0.018, 1.2))
    return grouped_squares(items)

def header(p):
    inner = [photo_grid(p, 28, 28)]
    name = "TUSHAR"
    cell, gap = 11, 3; x0, y0 = 330, 52
    for ci, ch in enumerate(name):
        for j, row in enumerate(PIX[ch]):
            for i, bit in enumerate(row):
                x = x0 + (ci*6 + i) * (cell+gap); y = y0 + j * (cell+gap)
                if bit == "1":
                    inner.append(sq(x, y, cell, p["levels"][4], 0.5 + (ci*6+i)*0.03 + j*0.05, r=2.5))
                else:
                    inner.append(sq(x, y, cell, p["levels"][0], 0.3 + (ci*6+i)*0.02, r=2.5))
    name2 = "SHARMA"; y1 = y0 + 8*(cell+gap)
    for ci, ch in enumerate(name2):
        for j, row in enumerate(PIX[ch]):
            for i, bit in enumerate(row):
                x = x0 + (ci*6 + i) * (cell+gap); y = y1 + j * (cell+gap)
                if bit == "1":
                    inner.append(sq(x, y, cell, p["levels"][3], 1.1 + (ci*6+i)*0.03 + j*0.05, r=2.5))
                else:
                    inner.append(sq(x, y, cell, p["levels"][0], 0.9 + (ci*6+i)*0.02, r=2.5))
    inner.append(txt(x0+2, 312, "Full-Stack Developer · Noida, India", 19, p["text"], 2.2, weight="600"))
    inner.append(txt(x0+2, 340, "Building real-time apps, APIs & creator tools — in public.", 15, p["muted"], 2.5))
    return card(900, 368, p, "".join(inner))

def about(p):
    lines = [
        ("a1b2c3d", "feat: full-stack dev — .NET, Node.js, Flutter, React Native"),
        ("e4f5g6h", "feat: real-time systems — WebRTC, LiveKit, Socket.io"),
        ("i7j8k9l", "feat: live-streaming apps with beauty filters & gifting"),
        ("m0n1o2p", "feat: 9 YouTube channels, coding tutorials daily"),
        ("q3r4s5t", "feat: 64+ demo websites shipped for local businesses"),
        ("u6v7w8x", "chore: always learning — AI tools, system design"),
    ]
    inner = [txt(36, 48, "$ git log --oneline tushar", 17, p["accent"], 0.2, weight="700")]
    y = 92
    for i, (h, msg) in enumerate(lines):
        begin = 0.5 + i * 0.45
        inner.append(f'<circle cx="52" cy="{y-5}" r="6" fill="{p["levels"][4]}" opacity="0">{anim(begin)}</circle>')
        if i < len(lines)-1:
            inner.append(f'<rect x="50.5" y="{y+3}" width="3" height="34" fill="{p["levels"][2]}" opacity="0">{anim(begin+0.2)}</rect>')
        inner.append(txt(78, y, h, 15, p["yellow"], begin))
        inner.append(txt(168, y, msg, 15.5, p["text"], begin+0.1))
        y += 42
    return card(900, y + 8, p, "".join(inner))

def stack(p):
    tools = [".NET", "C#", "Node.js", "TypeScript", "React Native", "Flutter", "Dart",
             "SQL Server", "PostgreSQL", "MySQL", "Socket.io", "WebRTC", "LiveKit", "Git"]
    inner = [txt(36, 48, "// stack", 17, p["accent"], 0.2, weight="700")]
    x, y = 36, 74
    for i, t in enumerate(tools):
        w = 26 + len(t) * 10.5
        if x + w > 864: x = 36; y += 58
        begin = 0.4 + i * 0.16
        lvl = p["levels"][2 + (i % 3)]
        inner.append(f'<g opacity="0">{anim(begin)}<rect x="{x}" y="{y}" width="{w:.0f}" height="42" rx="8" '
                     f'fill="{p["panel"]}" stroke="{p["border"]}"/>'
                     f'<rect x="{x+12}" y="{y+13}" width="16" height="16" rx="3" fill="{lvl}"/>'
                     f'<text x="{x+38}" y="{y+27}" font-family="{FONT}" font-size="15" fill="{p["text"]}">{t}</text></g>')
        x += w + 14
    return card(900, y + 72, p, "".join(inner))

def fetch_stats():
    stats = dict(contributions=8, public_repos=1, followers=0, following=0)
    try:
        req = urllib.request.Request(f"https://api.github.com/users/{USER}",
                                     headers={"User-Agent": "profile-readme"})
        d = json.load(urllib.request.urlopen(req, timeout=15))
        for k in stats:
            if k in d: stats[k] = d[k]
    except Exception as e:
        print("stats fetch failed:", e)
    try:
        req = urllib.request.Request(f"https://github.com/users/{USER}/contributions",
                                     headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "ignore")
        m = re.search(r"([\d,]+)\s*\n?\s*contributions", html)
        if m: stats["contributions"] = int(m.group(1).replace(",", ""))
        days = re.findall(r'data-date="([\d-]+)"[^>]*data-level="(\d)"', html)
        if days: stats["days"] = sorted(days)
    except Exception as e:
        print("contributions fetch failed:", e)
    return stats

def stats_card(p, s):
    items = [("Contributions", s["contributions"]), ("Public repos", s["public_repos"]),
             ("YouTube channels", 9), ("Demo sites shipped", 64), ("Videos published", 230)]
    inner = [txt(36, 48, "// by the numbers", 17, p["accent"], 0.2, weight="700")]
    maxv = max(v for _, v in items); base = 268
    for i, (label, v) in enumerate(items):
        x = 90 + i * 168
        blocks = max(1, round(9 * (v / maxv) ** 0.5))
        for b in range(blocks):
            inner.append(sq(x, base - (b+1)*20, 17, p["levels"][2 + b % 3], 0.5 + i*0.25 + b*0.12, r=3))
        inner.append(txt(x+8, base - blocks*20 - 14, str(v) + ("+" if v >= 64 else ""), 21,
                         p["text"], 0.8 + i*0.25, anchor="middle", weight="700"))
        inner.append(txt(x+8, base + 30, label, 12.5, p["muted"], 0.9 + i*0.25, anchor="middle"))
    return card(900, 330, p, "".join(inner))

def languages(p):
    langs = [("Dart", 34, 4), ("C#", 27, 3), ("JavaScript", 22, 2), ("HTML", 17, 1)]
    inner = [txt(36, 48, "// languages — 100 squares, 1 square = 1%", 17, p["accent"], 0.2, weight="700")]
    cells = []
    for name, pct, lvl in langs: cells += [(name, lvl)] * pct
    items = []
    for idx, (name, lvl) in enumerate(cells[:100]):
        i, j = idx % 25, idx // 25
        items.append((150 + i*25, 78 + j*25, 20, p["levels"][lvl], 0.4 + idx*0.02, 4))
    inner.append(grouped_squares(items))
    x = 150
    for i, (name, pct, lvl) in enumerate(langs):
        inner.append(sq(x, 196, 15, p["levels"][lvl], 2.4 + i*0.15, r=3))
        inner.append(txt(x+22, 209, f"{name} {pct}%", 14, p["text"], 2.5 + i*0.15))
        x += 30 + len(name)*9 + 70
    return card(900, 238, p, "".join(inner))

def streak(p, s):
    days = s.get("days", [])
    inner = [txt(36, 48, f"// contributions — {s['contributions']} in the last year", 17, p["accent"], 0.2, weight="700")]
    if days:
        # arrange into 53 week columns x 7 rows, column-major like GitHub
        cols = [days[i:i+7] for i in range(0, len(days), 7)]
        items = []
        for ci, col in enumerate(cols[:53]):
            for ri, (date, lvl) in enumerate(col):
                items.append((48 + ci*15.4, 76 + ri*15.4, 12, p["levels"][int(lvl)], 0.4 + ci*0.035, 2.5))
        inner.append(grouped_squares(items))
    return card(900, 216, p, "".join(inner))

def project(p, title, desc, tag, idx):
    inner = [sq(24, 24, 18, p["levels"][4], 0.3 + idx*0.1, r=4),
             txt(56, 40, title, 17, p["text"], 0.4 + idx*0.1, weight="700"),
             txt(24, 76, desc, 13.5, p["muted"], 0.6 + idx*0.1),
             txt(24, 112, tag, 12.5, p["accent"], 0.8 + idx*0.1)]
    return card(438, 136, p, "".join(inner))

def link_btn(p, label, idx):
    inner = [sq(18, 16, 16, p["levels"][3 + idx % 2], 0.3 + idx*0.12, r=4),
             txt(46, 30, label, 15, p["text"], 0.4 + idx*0.12, weight="600")]
    return card(210, 48, p, "".join(inner))

def footer(p):
    inner = [txt(36, 52, "$ git push origin main", 16, p["text"], 0.3)]
    for i in range(38):
        inner.append(sq(36 + i*21, 72, 16, p["levels"][2 + i % 3], 0.8 + i*0.07, r=3))
    inner.append(txt(36, 128, "Everything up-to-date ✓  ·  thanks for visiting — let's build something", 15, p["accent"], 3.6))
    return card(900, 156, p, "".join(inner))

PROJECTS = [
    ("1mxtushar.online", "Portfolio + 64 live demo websites", "web · demos · freelance"),
    ("deals.1mxtushar.online", "Marketplace store with WhatsApp checkout", "e-commerce · store"),
    ("1MxTushar on YouTube", "Coding tutorials, AI tools, daily uploads", "creator · 9 channels"),
    ("Lulu Live", "Live-streaming app — WebRTC, gifting, filters", "flutter · livekit · socket.io"),
]
LINKS = ["Instagram", "YouTube", "Website", "Email"]

def main():
    stats = fetch_stats()
    print("stats:", {k: v for k, v in stats.items() if k != "days"})
    for theme, p in PALETTES.items():
        files = {
            f"header-{theme}.svg": header(p), f"about-{theme}.svg": about(p),
            f"stack-{theme}.svg": stack(p), f"stats-{theme}.svg": stats_card(p, stats),
            f"languages-{theme}.svg": languages(p), f"streak-{theme}.svg": streak(p, stats),
            f"footer-{theme}.svg": footer(p),
        }
        for i, (t, d, tag) in enumerate(PROJECTS):
            files[f"project{i}-{theme}.svg"] = project(p, t, d, tag, i)
        for i, label in enumerate(LINKS):
            files[f"link{i}-{theme}.svg"] = link_btn(p, label, i)
        for name, svg in files.items():
            with open(os.path.join(ASSETS, name), "w") as f: f.write(svg)
    print("wrote", len(os.listdir(ASSETS)), "svgs")

if __name__ == "__main__":
    main()
