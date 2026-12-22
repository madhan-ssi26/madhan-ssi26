"""Renders the contribution calendar as an animated isometric skyline (SVG, standard library only).

    GITHUB_TOKEN=... python tools/contrib3d.py <login> <output.svg>

One block per day: 53 weeks by 7 days, height by the number of contributions, colour by GitHub's
own activity level. The daily workflow runs this and publishes the result to the `output` branch.
"""

from __future__ import annotations

import json
import math
import os
import sys
import urllib.request
from pathlib import Path

from build_assets import BG, CYAN, DIM, MAGENTA, PURPLE, YELLOW, W, glitch, mono, svg

QUERY = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  totalContributions weeks { contributionDays { date contributionCount contributionLevel weekday } } } } } }"""
LEVELS = {"NONE": None, "FIRST_QUARTILE": CYAN, "SECOND_QUARTILE": PURPLE, "THIRD_QUARTILE": MAGENTA, "FOURTH_QUARTILE": YELLOW}
TW, TH = 17.0, 6.0  # half-width and half-height of a tile on screen
OX, OY, MAX_H = 200.0, 168.0, 124.0
MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")


def fetch(login: str, token: str) -> dict:
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"Bearer {token}", "User-Agent": "contrib3d"},
    )  # fmt: skip
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if "errors" in payload:
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def shade(colour: str, factor: float) -> str:
    r, g, b = (int(colour[i : i + 2], 16) for i in (1, 3, 5))
    return f"#{int(r * factor):02x}{int(g * factor):02x}{int(b * factor):02x}"


def corner(w: float, d: float, z: float = 0.0) -> tuple[float, float]:
    """Screen position of grid point (week, weekday) at height z."""
    return OX + (w - d) * TW, OY + (w + d) * TH - z


def pts(points) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def block(w: int, d: int, height: float, colour: str | None, delay: float) -> str:
    def faces(z: float):
        a, b, c, e = corner(w, d, z), corner(w + 1, d, z), corner(w + 1, d + 1, z), corner(w, d + 1, z)
        b0, c0, e0 = corner(w + 1, d), corner(w + 1, d + 1), corner(w, d + 1)
        return [a, b, c, e], [e, c, c0, e0], [b, c, c0, b0]

    if colour is None:
        top, _, _ = faces(2.0)
        return f'<polygon points="{pts(top)}" fill="#160a30" stroke="{PURPLE}" stroke-opacity="0.35" stroke-width="0.6"/>'
    start, end = faces(2.0), faces(height)
    out = []
    for face_start, face_end, fill in zip(start, end, (colour, shade(colour, 0.62), shade(colour, 0.36))):
        out.append(
            f'<polygon points="{pts(face_start)}" fill="{fill}" stroke="{BG}" stroke-width="0.5">'
            f'<animate attributeName="points" begin="{delay:.2f}s" dur="0.9s" fill="freeze" calcMode="spline" keySplines="0.2 0.8 0.2 1" '
            f'values="{pts(face_start)};{pts(face_end)}"/></polygon>'
        )
    return "".join(out)


def render(calendar: dict, login: str) -> str:
    weeks = calendar["weeks"][-53:]
    days = [day for week in weeks for day in week["contributionDays"]]
    top = max(max(day["contributionCount"] for day in days), 1)

    blocks, labels, last_month = [], [], None
    for w, week in enumerate(weeks):
        first = week["contributionDays"][0]["date"]
        month = int(first[5:7])
        if month != last_month and w < len(weeks) - 2:
            x, y = corner(w, 7.6)
            labels.append(mono(x, y + 14, MONTHS[month - 1], 13, DIM, "middle"))
            last_month = month
        for day in week["contributionDays"]:
            count = day["contributionCount"]
            height = 12 + (MAX_H - 12) * math.sqrt(count / top) if count else 0
            blocks.append(block(w, day["weekday"], height, LEVELS[day["contributionLevel"]], 0.4 + 0.025 * w))

    n = len(weeks)
    sweep_from, sweep_to = corner(-1, 0), corner(n, 0)
    sweep_tile = pts([(0, 0), (TW, TH), (TW - 7 * TW, TH + 7 * TH), (-7 * TW, 7 * TH)])
    sweep = (
        f'<polygon points="{sweep_tile}" fill="{CYAN}" opacity="0.16">'
        f'<animateTransform attributeName="transform" type="translate" dur="7s" repeatCount="indefinite" '
        f'values="{sweep_from[0]:.0f} {sweep_from[1]:.0f};{sweep_to[0]:.0f} {sweep_to[1]:.0f}"/></polygon>'
    )
    base = pts([corner(0, 0), corner(n, 0), corner(n, 7), corner(0, 7)])
    h = 590
    total = str(calendar["totalContributions"])
    hud = [
        glitch(W - 40, 70, "ACTIVITY GRID", 40, "end", 7, 5),
        mono(W - 40, 100, f"GITHUB://{login.upper()}  //  3D CONTRIBUTION SKYLINE", 15, DIM, "end"),
        f'<rect x="40" y="{h - 76}" width="4" height="40" fill="{YELLOW}"/>',
        f'<text x="58" y="{h - 44}" font-family="ui-monospace,Consolas,monospace" font-size="36" font-weight="700" fill="{YELLOW}" filter="url(#glow)">{total}</text>',
        mono(58 + 22 * len(total) + 16, h - 48, "CONTRIBUTIONS, LAST 12 MONTHS", 15, DIM),
    ]
    legend_x = W - 300
    hud.append(mono(legend_x - 12, h - 34, "LESS", 13, DIM, "end"))
    for i, colour in enumerate(("#160a30", CYAN, PURPLE, MAGENTA, YELLOW)):
        hud.append(f'<rect x="{legend_x + i * 26}" y="{h - 47}" width="18" height="18" fill="{colour}" stroke="{PURPLE}" stroke-opacity="0.5"/>')
    hud.append(mono(legend_x + 5 * 26 + 6, h - 34, "MORE", 13, DIM))
    body = "\n".join(
        [f'<polygon points="{base}" fill="{PURPLE}" opacity="0.10" filter="url(#softglow)"/>', *blocks, sweep, *labels, *hud]
    )
    return svg(h, body, f"{calendar['totalContributions']} contributions in the last year, shown as a 3D skyline")


def main() -> None:
    login, out = sys.argv[1], Path(sys.argv[2])
    calendar = fetch(login, os.environ["GITHUB_TOKEN"])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(calendar, login), encoding="utf-8", newline="\n")
    print(f"{out}: {calendar['totalContributions']} contributions, {out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
