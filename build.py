#!/usr/bin/env python3
"""Render the static panels under the sequencer: whoami, timeline, portfolio, work cards, writing.

  python3 build.py        writes assets/*.svg

Same look as render.py: dark panel, mono type, one colour per identity. Only stdlib. Logos are
embedded as data URIs because GitHub shows SVGs as images and won't fetch anything they link to.
"""
import base64
from pathlib import Path

from render import BG, INK, DIM, OFF, OFF2, MONO, SANS, TRACKS

HERE = Path(__file__).resolve().parent
OUT = HERE / "assets"
W = 900

GREEN, ORANGE, YELLOW, PURPLE, PINK, BLUE = (c for _, _, c in TRACKS)
BUILD, FOUND, INVEST, RESEARCH = GREEN, ORANGE, PURPLE, BLUE

# (name, role, start, end or None for now, kind). From LinkedIn and my repos.
CAREER = [
    ("Blockpower Capital", "project lead", 2020.33, 2021.08, RESEARCH),
    ("Apifiny", "marketing director", 2020.67, 2020.83, RESEARCH),
    ("CEDGE DAO", "co-founder", 2020.67, 2024.08, FOUND),
    ("LOONG Network", "co-founder", 2020.75, 2021.58, FOUND),
    ("Flow", "ambassador", 2020.83, 2021.08, RESEARCH),
    ("Cyberight Capital", "GP & founder", 2021.0, None, INVEST),
    ("Sundial", "co-founder", 2021.08, 2021.58, FOUND),
    ("Astropia", "co-founder", 2021.17, 2021.58, FOUND),
    ("Kaito", "research partner", 2024.0, 2024.25, RESEARCH),
    ("Claude Code tooling", "builder", 2026.0, None, BUILD),
    ("Kiki", "builder", 2026.83, None, BUILD),
]
START, NOW = 2020.0, 2026.95

# Cyberight portfolio, in the three groups the fund's site uses.
EARLY = [("001", "Algorand"), ("005", "Polymarket"), ("009", "ZED RUN"), ("013", "VeChain"),
         ("011", "Koii"), ("014", "Pocket Network"), ("006", "Litentry"), ("012", "Taraxa"),
         ("002", "Siren"), ("004", "OP Games"), ("003", "Meta Network"), ("007", "Marble Cards"),
         ("008", "Sphinx"), ("010", "FODL")]
SECONDARY = [("101", "Shiba Inu"), ("102", "Olympus"), ("103", "Gro"), ("104", "Wonderland"),
             ("105", "XI"), ("106", "Popsicle"), ("107", "Klima"), ("108", "Basis Cash"),
             ("109", "Float"), ("110", "Squid DAO"), ("111", "Swarm"), ("112", "Spell")]
APE = [("201", "Aave"), ("202", "Yearn"), ("203", "Compound"), ("204", "Uniswap"), ("205", "Sushi"),
       ("206", "Arweave"), ("207", "0x"), ("208", "Maker"), ("209", "Polygon"), ("210", "Axie"),
       ("211", "Alchemist"), ("212", "Lido")]

# (slug, title, kind label, colour, one line, stack). Shown as clickable cards.
WORK = [
    ("kiki", "kiki", "agent", GREEN, "Personal AI assistant that lives on an always-on Mac mini. One inbox, many specialist agents.", "TypeScript · macOS"),
    ("lkyx", "lkyx", "agent", GREEN, "My dev harness as a Claude Code plugin: clarify, search prior art, plan, build, take notes.", "Claude Code plugin"),
    ("SignalStudio", "SignalStudio", "data", PINK, "Local-first workspace for designing data signals: formulas, caveats, dependencies.", "Python · desktop"),
    ("open-claude-code-proxy", "open-claude-code-proxy", "tool", ORANGE, "Local proxy that sends API requests through the official Claude Code CLI.", "JavaScript"),
    ("claude-remote-keepalive", "claude-remote-keepalive", "tool", ORANGE, "Keeps Claude Code Remote Control alive on a Mac: login start, auto-restart, no sleep.", "Shell · launchd"),
    ("lumia", "lumia", "app", YELLOW, "A native screen recorder for macOS.", "Swift"),
    ("backlog", "backlog", "skill", BLUE, "Cross-session task tracking for Claude Code.", "Claude Code skill"),
    ("project-skills", "project-skills", "skill", BLUE, "Issue-driven project management skills for Claude Code.", "Claude Code skill"),
]

WRITING = [
    ("https://medium.com/cyberight-capital/economic-model-design-of-optimism-based-service-network-for-decentralized-services-157120f174d5",
     "essay", "Economic model design of an optimism-based service network", "Cyberight research on Medium"),
    ("https://medium.com/cyberight-capital/a-new-branding-paradigm-7e7998e27250",
     "essay", "A new branding paradigm", "Cyberight on Medium"),
    ("https://www.youtube.com/watch?v=ANYfx4-jyqY", "talk", "Cyberight Capital on YouTube", "video"),
    ("https://x.com/0xmiracle", "feed", "@0xmiracle on X", "crypto, agents, building in public"),
]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def panel(h, label, body):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{esc(label)}">',
        f'<rect width="{W}" height="{h}" rx="14" fill="{BG}"/>', *body, "</svg>\n"])


def text(x, y, s, size=15, fill=INK, font=MONO, weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{extra}>{esc(s)}</text>')


def prompt(y, cmd):
    return [text(36, y, "$", 15, GREEN, weight=700), text(54, y, cmd, 15, DIM)]


def whoami():
    cols = [("BUILDER", "开发者", GREEN, "60+", "repos", ["local-first AI agents", "Claude Code plugins & skills", "macOS apps, data tools"]),
            ("FOUNDER", "创业者", ORANGE, "5", "companies co-founded", ["CEDGE DAO · LOONG Network", "Sundial · Astropia", "Cyberight Capital"]),
            ("INVESTOR", "投资人", PURPLE, "38", "bets since 2021", ["GP @ Cyberight Capital", "early: Polymarket, Algorand,", "ZED RUN, VeChain, Koii"])]
    o = prompt(48, "whoami")
    o.append(text(36, 92, "Miracle Lee", 30, INK, weight=700))
    o.append(text(250, 92, "builder · founder · GP — shipping since 2020", 15, DIM))
    cw = (W - 72) / 3
    for i, (name, zh, color, big, unit, lines) in enumerate(cols):
        x = 36 + i * cw
        o.append(f'<rect x="{x:.0f}" y="120" width="{cw - 14:.0f}" height="190" rx="10" fill="{OFF}"/>')
        o.append(text(x + 20, 152, name, 15, color, weight=700, extra=' letter-spacing="1"'))
        o.append(text(x + 20 + len(name) * 10 + 8, 152, zh, 13, DIM, SANS))
        o.append(text(x + 20, 210, big, 46, color, weight=700))
        o.append(text(x + 20 + len(big) * 28 + 10, 210, unit, 13, DIM))
        for j, line in enumerate(lines):
            o.append(text(x + 20, 246 + j * 20, line, 13, INK))
    return panel(340, "whoami: Miracle Lee, builder, founder and GP at Cyberight Capital.", o)


def timeline():
    left, right, top, row = 320, W - 36, 104, 30
    span = right - left
    xs = lambda t: left + (t - START) / (NOW - START) * span
    h = top + len(CAREER) * row + 70
    o = prompt(48, "git log --since=2020 --career")
    o.append(text(36, 78, "orange = co-founded · purple = investing · blue = research & ops · green = building", 12, DIM))
    for yr in range(2020, 2027):
        x = xs(yr)
        o.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top - 8}" y2="{h - 48}" stroke="{OFF2}"/>')
        o.append(text(x + 4, h - 30, str(yr), 12, DIM))
    for i, (name, role, a, b, color) in enumerate(CAREER):
        y = top + i * row
        x0, x1 = xs(a), xs(b if b else NOW)
        o.append(text(36, y + 15, name, 14, INK, weight=700))
        o.append(text(36 + len(name) * 8.6 + 8, y + 15, role, 12, DIM))
        o.append(f'<rect x="{x0:.1f}" y="{y + 3}" width="{max(6, x1 - x0):.1f}" height="16" rx="4" fill="{color}" opacity=".9"/>')
        if not b:
            o.append(f'<circle cx="{x1:.1f}" cy="{y + 11}" r="4" fill="{color}"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>')
    o.append(text(right, h - 30, "now", 12, GREEN, anchor="end"))
    return panel(h, "Career timeline from 2020: co-founded CEDGE DAO, LOONG Network, Sundial and Astropia; GP at Cyberight Capital since 2021; research partner at Kaito in 2024; building AI agent tools since 2026.", o)


def logo(code):
    data = base64.b64encode((OUT / "logos" / f"{code}.png").read_bytes()).decode()
    return f"data:image/png;base64,{data}"


def wall(items, cmd, title, note, per_row):
    tile, gap = (W - 72 - (per_row - 1) * 10) / per_row, 10
    rows = (len(items) + per_row - 1) // per_row
    top = 104
    h = top + rows * (tile + gap) + 24
    o = prompt(48, cmd)
    o.append(text(36, 80, title, 15, PURPLE, weight=700))
    o.append(text(36 + len(title) * 9.2 + 12, 80, note, 13, DIM))
    for i, (code, name) in enumerate(items):
        x = 36 + (i % per_row) * (tile + gap)
        y = top + (i // per_row) * (tile + gap)
        o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{tile:.1f}" height="{tile:.1f}" rx="10" fill="#F4F4EF"/>')
        o.append(f'<image x="{x + 6:.1f}" y="{y + 6:.1f}" width="{tile - 12:.1f}" height="{tile - 12:.1f}" href="{logo(code)}"><title>{esc(name)}</title></image>')
    names = ", ".join(n for _, n in items)
    return panel(int(h), f"{title}: {names}.", o)


def card(slug, title, kind, color, line, stack):
    w, h = 440, 150
    words, lines, cur = line.split(), [], ""
    for wd in words:
        if len(cur) + len(wd) + 1 > 52:
            lines.append(cur)
            cur = wd
        else:
            cur = f"{cur} {wd}".strip()
    lines.append(cur)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}: {esc(line)}">',
         f'<rect width="{w}" height="{h}" rx="12" fill="{BG}"/>',
         f'<rect x="0" y="0" width="5" height="{h}" rx="2" fill="{color}"/>',
         text(24, 36, title, 18, INK, weight=700),
         text(w - 20, 36, kind.upper(), 11, color, weight=700, anchor="end", extra=' letter-spacing="1"')]
    for j, ln in enumerate(lines[:3]):
        o.append(text(24, 68 + j * 19, ln, 13, DIM))
    o.append(text(24, h - 18, stack, 12, color))
    o.append("</svg>\n")
    return "\n".join(o)


def link_card(kind, title, sub):
    w, h = 440, 96
    t = title if len(title) <= 44 else title[:42] + "…"
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">',
        f'<rect width="{w}" height="{h}" rx="12" fill="{BG}"/>',
        text(24, 32, kind.upper(), 11, YELLOW, weight=700, extra=' letter-spacing="1"'),
        text(24, 58, t, 15, INK, weight=700),
        text(24, 80, sub, 12, DIM), "</svg>\n"])


def header(cmd, title, color):
    return panel(70, title, prompt(30, cmd) + [text(36, 56, title, 15, color, weight=700)])


def main():
    OUT.mkdir(exist_ok=True)
    files = {
        "whoami.svg": whoami(),
        "timeline.svg": timeline(),
        "portfolio.svg": wall(EARLY, "ls ~/cyberight/portfolio --stage=early", "EARLY-STAGE BETS", "Cyberight Capital, since 2021", 7),
        "portfolio-secondary.svg": wall(SECONDARY, "ls ~/cyberight/portfolio --stage=secondary", "SECONDARY", "bought on the market", 6),
        "portfolio-ape.svg": wall(APE, "ls ~/cyberight/portfolio --stage=ape", "APED IN", "conviction buys", 6),
        "work-header.svg": header("ls ~/work", "THINGS I BUILT — click a card", GREEN),
        "writing-header.svg": header("cat ~/writing", "ESSAYS, TALKS, FEED", YELLOW),
        "game-header.svg": header("./connect4 --players=everyone", "PLAY ME: CONNECT FOUR", BLUE),
    }
    for item in WORK:
        files[f"work-{item[0]}.svg"] = card(*item)
    for i, (_, kind, title, sub) in enumerate(WRITING):
        files[f"writing-{i}.svg"] = link_card(kind, title, sub)
    for name, svg in files.items():
        (OUT / name).write_text(svg)
    print(f"wrote {len(files)} files to {OUT}")


if __name__ == "__main__":
    main()
