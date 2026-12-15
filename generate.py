#!/usr/bin/env python3
"""Animated contribution-square SVG cards for the GitHub profile README.
Every card builds itself out of squares, holds, clears, and rebuilds (SMIL
animation, since a README cannot run JavaScript). Run daily by GitHub Actions.
"""
import json, os, re, urllib.request
from collections import defaultdict
from xml.sax.saxutils import escape

USER = "tusharsharma70880"
ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)
CYCLE = 14.0

PALETTES = {
    "dark":  dict(bg="#14090a", panel="#1f1013", border="#3a1d21", text="#f3e9e7",
                  muted="#a98f8c", levels=["#2a1418", "#5c161c", "#8f1d24", "#d92b36", "#ff4d4d"],
                  accent="#ff4d4d", yellow="#e3b341"),
    "light": dict(bg="#fff7f5", panel="#fdecea", border="#f0d4d0", text="#2b1416",
                  muted="#7a5a58", levels=["#f6e3e0", "#f3b8b3", "#e87a72", "#d92b36", "#a31621"],
                  accent="#c81e2b", yellow="#9a6700"),
}
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

def anim(begin, dur=0.5):
    b = begin / CYCLE; e = min((begin + dur) / CYCLE, 0.72)
    return (f'<animate attributeName="opacity" dur="{CYCLE}s" repeatCount="indefinite" '
            f'keyTimes="0;{b:.3f};{e:.3f};0.86;0.94;1" values="0;0;1;1;0;0"/>')

def sq(x, y, s, fill, begin, r=2):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="{r}" fill="{fill}" opacity="0">'
            f'{anim(begin)}</rect>')

def grouped_squares(items):
    groups = defaultdict(list)
    for x, y, s, fill, begin, r in items:
        groups[(round(begin, 1), fill)].append(f'M{x:.0f} {y:.0f}h{s}v{s}h-{s}z')
    return "".join(f'<path fill="{fill}" opacity="0" d="{"".join(rects)}">{anim(begin)}</path>'
                   for (begin, fill), rects in sorted(groups.items()))

def txt(x, y, s, size, fill, begin, anchor="start", weight="400"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" opacity="0">{escape(s)}{anim(begin)}</text>')

def card(w, h, p, inner):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<rect width="{w}" height="{h}" rx="10" fill="{p["bg"]}" stroke="{p["border"]}"/>'
            f'{inner}</svg>')

def heading(p, label, cmd, begin=0.15):
    return (sq(28, 26, 11, p["levels"][4], begin, r=2)
            + txt(48, 37, label, 15, p["text"], begin + 0.05, weight="700")
            + txt(48 + len(label) * 9.5 + 12, 37, cmd, 13, p["muted"], begin + 0.1))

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

def header(p):
    with open(os.path.join(ROOT, "photo-grid.json")) as f:
        grid = json.load(f)
    n = len(grid); cell, gap = 6.4, 1.7; x0, y0 = 30, 30
    items = [(x0 + i*(cell+gap), y0 + j*(cell+gap), cell, p["levels"][grid[j][i]],
              0.1 + (i + j) * 0.014, 1.2) for j in range(n) for i in range(n)]
    inner = [grouped_squares(items)]
    # name: TUSHAR huge, SHARMA below it
    for li, (name, yy, lvl, base) in enumerate([("TUSHAR", 58, 4, 0.5), ("SHARMA", 178, 3, 1.0)]):
        c, g = 15, 4; nx = 420
        cells = []
        for ci, ch in enumerate(name):
            for j, row in enumerate(PIX[ch]):
                for i, bit in enumerate(row):
                    x = nx + (ci*6 + i) * (c+g); y = yy + j * (c+g)
                    fill = p["levels"][lvl] if bit == "1" else p["levels"][0]
                    cells.append((x, y, c, fill, base + (ci*6+i)*0.022 + j*0.04, 2.5))
        inner.append(grouped_squares(cells))
    inner.append(txt(422, 332, "Full-stack developer building real-time apps and creator tools", 14.5, p["text"], 2.0, weight="600"))
    inner.append(sq(422, 346, 9, p["levels"][4], 2.2, r=2))
    inner.append(txt(440, 355, "Noida, India", 13, p["muted"], 2.2))
    return card(900, 386, p, "".join(inner))

def about(p):
    lines = [
        ("8c7c2b47", "(HEAD -> main)", "shipping daily — 1 long + 2 Shorts, 9 channels", "today"),
        ("5d0c3c6", "", "building Lulu Live: WebRTC rooms, gifting, beauty filters", "this week"),
        ("d9c646b", "", "64+ demo websites shipped for local businesses", "last week"),
        ("abc6942", "", "real-time backends — .NET, Node.js, Socket.io, LiveKit", "Nov 2026"),
        ("0b0c796", "", "started filming every build for YouTube", "Nov 2026"),
        ("529a5e8", "", "init: full-stack developer, Noida", "2024"),
    ]
    inner = [heading(p, "about", "git log --graph")]
    y = 84
    for i, (h, tag, msg, when) in enumerate(lines):
        begin = 0.4 + i * 0.4
        inner.append(f'<circle cx="44" cy="{y-4}" r="5.5" fill="{p["levels"][4]}" opacity="0">{anim(begin)}</circle>')
        if i < len(lines) - 1:
            inner.append(f'<rect x="42.8" y="{y+4}" width="2.4" height="30" fill="{p["levels"][2]}" opacity="0">{anim(begin+0.15)}</rect>')
        inner.append(txt(66, y, h, 13.5, p["yellow"], begin))
        x = 140
        if tag:
            inner.append(txt(x, y, tag, 13.5, p["accent"], begin, weight="700")); x += 128
        inner.append(txt(x, y, msg, 13.5, p["text"], begin + 0.08))
        inner.append(txt(868, y, when, 12.5, p["muted"], begin + 0.12, anchor="end"))
        y += 38
    return card(900, y + 6, p, "".join(inner))

def stack(p):
    tools = [(".NET", "512BD4", ".N"), ("C#", "239120", "C#"), ("Node.js", "339933", "No"),
             ("TypeScript", "3178C6", "TS"), ("React Native", "61DAFB", "Re"), ("Flutter", "02569B", "Fl"),
             ("Dart", "0175C2", "Da"), ("SQL Server", "CC2927", "SQ"), ("PostgreSQL", "4169E1", "Pg"),
             ("MySQL", "4479A1", "My"), ("Socket.io", "010101", "So"), ("WebRTC", "333333", "Wr"),
             ("LiveKit", "FF4D4D", "Lk"), ("Git", "F05032", "Gi")]
    inner = [heading(p, "stack", "ls ~/stack | wc -l  ->  14")]
    cols, tw, th, gap = 7, 114, 92, 10
    for i, (name, color, mono) in enumerate(tools):
        x = 28 + (i % cols) * (tw + gap); y = 58 + (i // cols) * (th + gap)
        begin = 0.35 + i * 0.13
        inner.append(
            f'<g opacity="0">{anim(begin)}'
            f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="9" fill="{p["panel"]}" stroke="{p["border"]}"/>'
            f'<rect x="{x+37}" y="{y+14}" width="40" height="40" rx="8" fill="#{color}"/>'
            f'<text x="{x+57}" y="{y+40}" font-family="{FONT}" font-size="16" font-weight="700" fill="#ffffff" text-anchor="middle">{escape(mono)}</text>'
            f'<text x="{x+57}" y="{y+76}" font-family="{FONT}" font-size="12.5" fill="{p["text"]}" text-anchor="middle">{escape(name)}</text></g>')
    return card(900, 58 + 2 * (th + gap) + 18, p, "".join(inner))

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
    inner = [heading(p, "stats", "by the numbers")]
    maxv = max(v for _, v in items); base = 262
    for i, (label, v) in enumerate(items):
        x = 96 + i * 168
        blocks = max(1, round(9 * (v / maxv) ** 0.5))
        for b in range(blocks):
            inner.append(sq(x, base - (b+1)*20, 17, p["levels"][2 + b % 3], 0.5 + i*0.25 + b*0.12, r=3))
        inner.append(txt(x+8, base - blocks*20 - 14, str(v) + ("+" if v >= 64 else ""), 21,
                         p["text"], 0.8 + i*0.25, anchor="middle", weight="700"))
        inner.append(txt(x+8, base + 30, label, 12.5, p["muted"], 0.9 + i*0.25, anchor="middle"))
    return card(900, 322, p, "".join(inner))

def languages(p):
    langs = [("Dart", 34, 4), ("C#", 27, 3), ("JavaScript", 22, 2), ("HTML", 17, 1)]
    inner = [heading(p, "languages", "100 squares, 1 square = 1%")]
    cells = []
    for name, pct, lvl in langs: cells += [(name, lvl)] * pct
    items = [(150 + (idx % 25)*25, 66 + (idx // 25)*25, 20, p["levels"][lvl], 0.4 + idx*0.02, 4)
             for idx, (name, lvl) in enumerate(cells[:100])]
    inner.append(grouped_squares(items))
    x = 150
    for i, (name, pct, lvl) in enumerate(langs):
        inner.append(sq(x, 184, 15, p["levels"][lvl], 2.4 + i*0.15, r=3))
        inner.append(txt(x+22, 197, f"{name} {pct}%", 14, p["text"], 2.5 + i*0.15))
        x += 30 + len(name)*9 + 70
    return card(900, 226, p, "".join(inner))

def streak(p, s):
    days = s.get("days", [])
    inner = [heading(p, "streak", f"{s['contributions']} contributions in the last year")]
    if days:
        cols = [days[i:i+7] for i in range(0, len(days), 7)]
        items = [(48 + ci*15.4, 64 + ri*15.4, 12, p["levels"][int(lvl)], 0.4 + ci*0.035, 2.5)
                 for ci, col in enumerate(cols[:53]) for ri, (date, lvl) in enumerate(col)]
        inner.append(grouped_squares(items))
    return card(900, 204, p, "".join(inner))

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
    inner.append(txt(36, 128, "Everything up-to-date - thanks for visiting, let's build something", 15, p["accent"], 3.6))
    return card(900, 156, p, "".join(inner))

PROJECTS = [
    ("1mxtushar.online", "Portfolio + 64 live demo websites", "web / demos / freelance"),
    ("deals.1mxtushar.online", "Marketplace store with WhatsApp checkout", "e-commerce / store"),
    ("1MxTushar on YouTube", "Coding tutorials, AI tools, daily uploads", "creator / 9 channels"),
    ("Lulu Live", "Live-streaming app - WebRTC, gifting, filters", "flutter / livekit / socket.io"),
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
