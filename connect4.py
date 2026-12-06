#!/usr/bin/env python3
"""Connect Four that everyone plays together, one move per issue.

  connect4.py move <col> <user>   apply a move from an issue titled "c4|drop|<col>"
  connect4.py render              redraw the board and the README block without moving

State is game.json. The board is assets/connect4.svg; the README block between the c4 markers
gets the drop links and a cache-busting ?v= so GitHub shows the new board right away.
"""
import json
import sys
from pathlib import Path
from urllib.parse import quote

from render import BG, INK, DIM, OFF, MONO, TRACKS

HERE = Path(__file__).resolve().parent
STATE, SVG, README = HERE / "game.json", HERE / "assets" / "connect4.svg", HERE / "README.md"
REPO = "lkyxuan/lkyxuan"
COLS, ROWS = 7, 6
PLAYERS = [("red", TRACKS[4][2]), ("yellow", TRACKS[2][2])]
BEGIN, END = "<!-- c4:start -->", "<!-- c4:end -->"


def fresh(prev=None):
    return {"board": [[0] * COLS for _ in range(ROWS)], "turn": 1, "moves": [], "winner": 0,
            "games": (prev or {}).get("games", 0), "players": (prev or {}).get("players", {})}


def load():
    return json.loads(STATE.read_text()) if STATE.exists() else fresh()


def won(b, p):
    for r in range(ROWS):
        for c in range(COLS):
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                if all(0 <= r + k * dr < ROWS and 0 <= c + k * dc < COLS and b[r + k * dr][c + k * dc] == p for k in range(4)):
                    return True
    return False


def move(s, col, user):
    """Return a one-line result for the issue comment. Mutates s."""
    if s["winner"]:
        s.update(fresh(s))
    if not 1 <= col <= COLS:
        return f"Column {col} doesn't exist. Pick 1 to {COLS}."
    b, p = s["board"], s["turn"]
    row = next((r for r in range(ROWS - 1, -1, -1) if b[r][col - 1] == 0), None)
    if row is None:
        return f"Column {col} is full. Try another one."
    b[row][col - 1] = p
    s["moves"].append([user, col, p])
    s["players"][user] = s["players"].get(user, 0) + 1
    name = PLAYERS[p - 1][0]
    if won(b, p):
        s["winner"], s["games"] = p, s["games"] + 1
        return f"@{user} dropped {name} in column {col} and **{name} wins!** The next move starts a new game."
    if all(b[0]):
        s["winner"], s["games"] = 3, s["games"] + 1
        return f"@{user} filled the board. It's a draw. The next move starts a new game."
    s["turn"] = 3 - p
    return f"@{user} dropped {name} in column {col}. Now it's {PLAYERS[2 - p][0]}'s turn."


def svg(s):
    cell, pad, top = 64, 36, 92
    w = pad * 2 + COLS * cell
    h = top + ROWS * cell + 56
    if s["winner"] == 3:
        status, color = "draw · next move starts a new game", DIM
    elif s["winner"]:
        name, color = PLAYERS[s["winner"] - 1]
        status = f"{name} wins · next move starts a new game"
    else:
        name, color = PLAYERS[s["turn"] - 1]
        status = f"{name} to move · move {len(s['moves']) + 1}"
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Connect Four board. {status}.">',
         f'<rect width="{w}" height="{h}" rx="14" fill="{BG}"/>',
         f'<text x="{pad}" y="44" fill="{color}" font-family="{MONO}" font-size="18" font-weight="700">{status}</text>',
         f'<text x="{pad}" y="70" fill="{DIM}" font-family="{MONO}" font-size="12">games played: {s["games"]} · players: {len(s["players"])}</text>']
    last = s["moves"][-1][1] - 1 if s["moves"] else -1
    for c in range(COLS):
        x = pad + c * cell
        o.append(f'<text x="{x + cell / 2}" y="{top - 6}" text-anchor="middle" fill="{INK if c == last else DIM}" font-family="{MONO}" font-size="12">{c + 1}</text>')
        for r in range(ROWS):
            v = s["board"][r][c]
            fill = PLAYERS[v - 1][1] if v else OFF
            o.append(f'<circle cx="{x + cell / 2}" cy="{top + r * cell + cell / 2}" r="{cell / 2 - 6}" fill="{fill}"/>')
    o.append(f'<text x="{pad}" y="{h - 22}" fill="{DIM}" font-family="{MONO}" font-size="12">click a column below to drop a piece · anyone can play</text>')
    o.append("</svg>\n")
    return "\n".join(o)


def block(s):
    v = len(s["moves"]) + 100 * s["games"]
    links = " · ".join(
        f'<a href="https://github.com/{REPO}/issues/new?title={quote(f"c4|drop|{c}")}&amp;body={quote("Just press Submit. The board updates in about a minute.")}"><b>&nbsp;{c}&nbsp;</b></a>'
        for c in range(1, COLS + 1))
    recent = ", ".join(f"@{u} → {c}" for u, c, _ in s["moves"][-5:][::-1]) or "no moves yet. Be the first."
    top = sorted(s["players"].items(), key=lambda kv: -kv[1])[:5]
    board = ", ".join(f"@{u} ({n})" for u, n in top) or "nobody yet"
    return "\n".join([BEGIN,
                      f'<p align="center"><img src="https://raw.githubusercontent.com/{REPO}/main/assets/connect4.svg?v={v}" alt="Connect Four board" width="520"></p>',
                      "", f'<p align="center">drop in column: {links}</p>', "",
                      f'<p align="center"><sub>last moves: {recent}<br>most moves: {board}</sub></p>', END])


def write(s):
    STATE.write_text(json.dumps(s, separators=(",", ":")) + "\n")
    SVG.write_text(svg(s))
    text = README.read_text()
    a, b = text.index(BEGIN), text.index(END) + len(END)
    README.write_text(text[:a] + block(s) + text[b:])


def main():
    s = load()
    if sys.argv[1] == "move":
        print(move(s, int(sys.argv[2]), sys.argv[3]))
    write(s)


if __name__ == "__main__":
    main()
