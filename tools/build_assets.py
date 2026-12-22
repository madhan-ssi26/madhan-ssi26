"""Generates the static cyberpunk SVG assets of the profile README.

    python tools/build_assets.py

Everything is plain SVG with SMIL animation (no scripts, no external fonts or images), so the files
animate when GitHub serves them through an <img> tag. Rotating 3D objects are real geometry:
vertices are rotated and perspective-projected here, and the projected coordinates are written out
as animation keyframes.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
W = 1200

BG, BG2 = "#07020f", "#12052b"
MAGENTA, CYAN, YELLOW, PURPLE = "#ff2a6d", "#05d9e8", "#f9f002", "#9d4edd"
TEXT, DIM = "#d1f7ff", "#7f8fb5"
MONO = "ui-monospace,'Cascadia Code','SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
DISPLAY = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
CHAR = 0.6  # advance width of a monospace glyph, in em


def esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def chamfer(w: float, h: float, c: float, x: float = 0, y: float = 0) -> str:
    pts = [(c, 0), (w, 0), (w, h - c), (w - c, h), (0, h), (0, c)]
    return " ".join(f"{x + px:.1f},{y + py:.1f}" for px, py in pts)


def defs(extra: str = "") -> str:
    return f"""<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG}"/></linearGradient>
  <linearGradient id="neon" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>
  <filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="softglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity="0.28"/></pattern>
  {extra}
</defs>"""


def svg(h: int, body: str, label: str, extra_defs: str = "") -> str:
    """Wraps a body in the shared frame: chamfered panel, scanlines and an animated border."""
    frame = chamfer(W - 4, h - 4, 26, 2, 2)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{esc(label)}">
{defs(extra_defs + f'<clipPath id="frame"><polygon points="{frame}"/></clipPath>')}
<g clip-path="url(#frame)">
<rect width="{W}" height="{h}" fill="url(#bg)"/>
{body}
<rect width="{W}" height="{h}" fill="url(#scan)"/>
</g>
<polygon points="{frame}" fill="none" stroke="url(#neon)" stroke-width="2.5" stroke-dasharray="340 60" stroke-linejoin="round">
  <animate attributeName="stroke-dashoffset" from="0" to="-400" dur="6s" repeatCount="indefinite"/>
</polygon>
</svg>
"""


def glitch(x: float, y: float, text: str, size: int, anchor: str = "start", dur: float = 5.0, spacing: float = 3) -> str:
    """White text over cyan and magenta copies that jump sideways now and then."""
    common = (
        f'y="{y}" font-family="{DISPLAY}" font-size="{size}" font-weight="800" font-style="italic" '
        f'letter-spacing="{spacing}" text-anchor="{anchor}"'
    )
    times = "0;0.86;0.88;0.90;0.92;0.94;1"

    def layer(colour: str, base: float, kicks: tuple[float, ...]) -> str:
        values = ";".join(f"{x + v:.1f}" for v in (base, base, *kicks, base, base))
        return (
            f'<text x="{x + base}" {common} fill="{colour}" opacity="0.85">{esc(text)}'
            f'<animate attributeName="x" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" values="{values}" keyTimes="{times}"/></text>'
        )

    return (
        layer(CYAN, -3, (-11, 5, -7))
        + layer(MAGENTA, 3, (10, -6, 8))
        + f'<text x="{x}" {common} fill="#ffffff">{esc(text)}</text>'
    )


def mono(x: float, y: float, text: str, size: int = 18, fill: str = TEXT, anchor: str = "start", weight: int = 400, extra: str = "") -> str:
    return (
        f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
        f'font-weight="{weight}" xml:space="preserve" {extra}>{esc(text)}</text>'
    )


# ---- 3D helpers ------------------------------------------------------------------------------
def rotate(p, yaw: float, pitch: float):
    x, y, z = p
    x, z = x * math.cos(yaw) + z * math.sin(yaw), -x * math.sin(yaw) + z * math.cos(yaw)
    y, z = y * math.cos(pitch) - z * math.sin(pitch), y * math.sin(pitch) + z * math.cos(pitch)
    return x, y, z


def project(p, cx: float, cy: float, scale: float, distance: float = 4.0):
    x, y, z = p
    f = distance / (distance - z)
    return cx + scale * x * f, cy - scale * y * f, z


def icosahedron():
    phi = (1 + 5**0.5) / 2
    verts = []
    for a, b in ((1, phi), (-1, phi), (1, -phi), (-1, -phi)):
        verts += [(0, a, b), (a, b, 0), (b, 0, a)]
    norm = math.sqrt(1 + phi * phi)
    verts = [tuple(c / norm for c in v) for v in verts]
    edges = [
        (i, j) for i in range(12) for j in range(i + 1, 12)
        if abs(math.dist(verts[i], verts[j]) - 2 / norm) < 1e-6
    ]  # fmt: skip
    return verts, edges


def wireframe(cx: float, cy: float, scale: float, dur: float = 14.0, frames: int = 56, pitch: float = 0.45, colour: str = CYAN) -> str:
    """A rotating wireframe icosahedron with depth-shaded vertices."""
    verts, edges = icosahedron()
    track = [[project(rotate(v, 2 * math.pi * f / frames, pitch), cx, cy, scale) for v in verts] for f in range(frames + 1)]
    out = [f'<g stroke="{colour}" stroke-width="1.6" stroke-linecap="round" filter="url(#glow)">']
    for i, j in edges:
        attrs = {
            "x1": [fr[i][0] for fr in track], "y1": [fr[i][1] for fr in track],
            "x2": [fr[j][0] for fr in track], "y2": [fr[j][1] for fr in track],
        }  # fmt: skip
        anim = "".join(
            f'<animate attributeName="{k}" dur="{dur}s" repeatCount="indefinite" values="{";".join(f"{v:.1f}" for v in vals)}"/>'
            for k, vals in attrs.items()
        )
        depth = ";".join(f"{0.25 + 0.75 * (fr[i][2] + fr[j][2] + 2) / 4:.2f}" for fr in track)
        anim += f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" values="{depth}"/>'
        out.append(f'<line x1="{attrs["x1"][0]:.1f}" y1="{attrs["y1"][0]:.1f}" x2="{attrs["x2"][0]:.1f}" y2="{attrs["y2"][0]:.1f}">{anim}</line>')
    out.append("</g>")
    for i in range(12):
        xs = ";".join(f"{fr[i][0]:.1f}" for fr in track)
        ys = ";".join(f"{fr[i][1]:.1f}" for fr in track)
        rs = ";".join(f"{2 + 2.2 * (fr[i][2] + 1) / 2:.1f}" for fr in track)
        out.append(
            f'<circle r="3" fill="{YELLOW}"><animate attributeName="cx" dur="{dur}s" repeatCount="indefinite" values="{xs}"/>'
            f'<animate attributeName="cy" dur="{dur}s" repeatCount="indefinite" values="{ys}"/>'
            f'<animate attributeName="r" dur="{dur}s" repeatCount="indefinite" values="{rs}"/></circle>'
        )
    return "\n".join(out)


def static_wireframe(cx: float, cy: float, scale: float, yaw: float = 0.5, pitch: float = 0.45, colour: str = CYAN, width: float = 3) -> str:
    verts, edges = icosahedron()
    pts = [project(rotate(v, yaw, pitch), cx, cy, scale) for v in verts]
    lines = "".join(
        f'<line x1="{pts[i][0]:.1f}" y1="{pts[i][1]:.1f}" x2="{pts[j][0]:.1f}" y2="{pts[j][1]:.1f}" opacity="{0.3 + 0.7 * (pts[i][2] + pts[j][2] + 2) / 4:.2f}"/>'
        for i, j in edges
    )
    dots = "".join(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{4 + 4 * (p[2] + 1) / 2:.1f}" fill="{YELLOW}"/>' for p in pts)
    return f'<g stroke="{colour}" stroke-width="{width}" stroke-linecap="round" filter="url(#glow)">{lines}</g>{dots}'


# ---- header ----------------------------------------------------------------------------------
def typed_lines(x: float, y: float, lines: list[str], size: int, colour: str, hold: float = 2.6) -> str:
    """Lines that type themselves one after another in the same place, with a block cursor."""
    advance = size * CHAR
    type_t, erase_t = 1.5, 0.45
    slot = type_t + hold + erase_t + 0.35
    total = slot * len(lines)
    out, cursor_vals, cursor_keys = [], [], []
    for i, line in enumerate(lines):
        width = len(line) * advance
        t0 = i * slot
        keys = [0, t0, t0 + type_t, t0 + type_t + hold, t0 + type_t + hold + erase_t, total]
        vals = [0, 0, width, width, 0, 0]
        if i == 0:
            keys, vals = keys[1:], vals[1:]
        key_s = ";".join(f"{k / total:.4f}" for k in keys)
        out.append(
            f'<clipPath id="ty{i}"><rect x="{x}" y="{y - size}" height="{size * 1.5}" width="0">'
            f'<animate attributeName="width" dur="{total}s" repeatCount="indefinite" values="{";".join(f"{v:.0f}" for v in vals)}" keyTimes="{key_s}"/></rect></clipPath>'
            f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{colour}" textLength="{width:.0f}" lengthAdjust="spacingAndGlyphs" clip-path="url(#ty{i})" xml:space="preserve">{esc(line)}</text>'
        )
        cursor_vals += [x, x + width, x + width, x]
        cursor_keys += [t0, t0 + type_t, t0 + type_t + hold, t0 + type_t + hold + erase_t]
    cursor_vals.append(x)
    cursor_keys.append(total)
    out.append(
        f'<rect y="{y - size * 0.85}" width="{advance:.1f}" height="{size * 1.05}" fill="{colour}" x="{x}">'
        f'<animate attributeName="x" dur="{total}s" repeatCount="indefinite" values="{";".join(f"{v + 3:.0f}" for v in cursor_vals)}" keyTimes="{";".join(f"{k / total:.4f}" for k in cursor_keys)}"/>'
        f'<animate attributeName="opacity" dur="0.9s" repeatCount="indefinite" values="1;1;0;0" keyTimes="0;0.5;0.5;1"/></rect>'
    )
    return "\n".join(out)


def skyline(rng: random.Random, horizon: float) -> str:
    out = []
    for layer, (colour, scale, alpha) in enumerate(((("#1c0b3a"), 1.0, 1.0), ("#0b031c", 0.72, 1.0))):
        x = -10.0
        while x < W:
            bw = rng.uniform(26, 74)
            # tall towers only on the right, so the name on the left stays readable
            limit = 150 if x > 720 else 34
            bh = rng.uniform(14, limit) * scale + 6
            out.append(f'<rect x="{x:.0f}" y="{horizon - bh:.0f}" width="{bw:.0f}" height="{bh + 2:.0f}" fill="{colour}"/>')
            if layer == 1 and bh > 26:
                for wx in range(int(x) + 5, int(x + bw) - 6, 9):
                    for wy in range(int(horizon - bh) + 6, int(horizon) - 6, 10):
                        if rng.random() < 0.38:
                            c = rng.choice((CYAN, MAGENTA, YELLOW, CYAN))
                            flicker = ""
                            if rng.random() < 0.12:
                                d, b = rng.uniform(2.5, 7), rng.uniform(0, 5)
                                flicker = f'<animate attributeName="opacity" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite" values="0.9;0.9;0.1;0.9" keyTimes="0;0.7;0.8;1" calcMode="discrete"/>'
                            out.append(f'<rect x="{wx}" y="{wy}" width="4" height="5" fill="{c}" opacity="0.85">{flicker}</rect>')
            if layer == 1 and bh > 95 and rng.random() < 0.7:  # antenna with a blinking light
                ax = x + bw / 2
                out.append(f'<line x1="{ax:.0f}" y1="{horizon - bh:.0f}" x2="{ax:.0f}" y2="{horizon - bh - 22:.0f}" stroke="{colour}" stroke-width="2"/>')
                out.append(
                    f'<circle cx="{ax:.0f}" cy="{horizon - bh - 23:.0f}" r="2.5" fill="{MAGENTA}">'
                    f'<animate attributeName="opacity" dur="{rng.uniform(1.2, 2.4):.1f}s" repeatCount="indefinite" values="1;0.1;1"/></circle>'
                )
            x += bw + rng.uniform(0, 6)
    return "\n".join(out)


def perspective_floor(horizon: float, bottom: float, cx: float = 600) -> str:
    """A synthwave grid: lines converge on a vanishing point and the cross lines roll towards the viewer."""
    span = bottom - horizon
    out = [f'<g stroke="{MAGENTA}" stroke-width="1.4" opacity="0.75">']
    for k in range(-16, 17):
        out.append(f'<line x1="{cx + k * 9:.0f}" y1="{horizon}" x2="{cx + k * 150:.0f}" y2="{bottom}"/>')
    step, samples = 0.5, 8
    for i in range(16):
        z0 = 1 + i * step
        ys = [horizon + span / max(z0 - step * s / samples, 0.2) for s in range(samples + 1)]
        vals = ";".join(f"{y:.1f}" for y in ys)
        anims = "".join(f'<animate attributeName="{a}" dur="1.6s" repeatCount="indefinite" values="{vals}"/>' for a in ("y1", "y2"))
        out.append(f'<line x1="0" x2="{W}" y1="{ys[0]:.1f}" y2="{ys[0]:.1f}">{anims}</line>')
    out.append("</g>")
    out.append(
        f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity="1"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
        f'<rect x="0" y="{horizon}" width="{W}" height="46" fill="url(#fade)"/>'
        f'<line x1="0" x2="{W}" y1="{horizon}" y2="{horizon}" stroke="{CYAN}" stroke-width="2" filter="url(#glow)"/>'
    )
    return "\n".join(out)


def header() -> str:
    h, horizon = 460, 318
    rng = random.Random(7)
    stars = "".join(
        f'<circle cx="{rng.uniform(0, W):.0f}" cy="{rng.uniform(8, horizon - 90):.0f}" r="{rng.choice((0.8, 1, 1.4))}" fill="#fff" opacity="{rng.uniform(0.25, 0.9):.2f}">'
        + (f'<animate attributeName="opacity" dur="{rng.uniform(2, 5):.1f}s" repeatCount="indefinite" values="0.9;0.15;0.9"/>' if rng.random() < 0.3 else "")
        + "</circle>"
        for _ in range(90)
    )
    sun_x, sun_r = 930, 128
    slits = "".join(
        f'<rect x="{sun_x - sun_r}" width="{2 * sun_r}" y="{horizon - 96 + i * 19}" height="{3 + i * 1.6:.1f}" fill="{BG2}"/>' for i in range(6)
    )
    sun = f"""<circle cx="{sun_x}" cy="{horizon - 40}" r="{sun_r + 40}" fill="{MAGENTA}" opacity="0.28" filter="url(#softglow)">
  <animate attributeName="opacity" dur="5s" repeatCount="indefinite" values="0.2;0.36;0.2"/></circle>
<g clip-path="url(#sky)"><circle cx="{sun_x}" cy="{horizon - 40}" r="{sun_r}" fill="url(#sun)"/>{slits}</g>"""
    cars = "".join(
        f'<g><rect width="{w}" height="2.5" rx="1" fill="{c}" filter="url(#glow)"/><animateTransform attributeName="transform" type="translate" dur="{d}s" begin="{b}s" repeatCount="indefinite" values="{x0} {y};{x1} {y - 14}"/></g>'
        for w, c, d, b, x0, x1, y in ((46, CYAN, 9, 0, -80, 1260, 96), (30, YELLOW, 13, 4, 1260, -80, 152), (38, MAGENTA, 11, 7, -80, 1260, 206))
    )
    hud = (
        mono(40, 46, "SYS://PROFILE.BOOT", 16, CYAN)
        + mono(232, 46, "[ OK ]", 16, YELLOW, extra='opacity="0.9"')
        + mono(W - 40, 46, "STUTTGART_DE  //  48.78N 9.18E", 16, DIM, "end")
        + f'<circle cx="{W - 352}" cy="41" r="5" fill="{MAGENTA}"><animate attributeName="opacity" dur="1.4s" repeatCount="indefinite" values="1;0.15;1"/></circle>'
    )
    name = glitch(40, 138, "MADHAN RAJ", 86) + glitch(40, 222, "GOPI AKILA", 86, dur=6.5)
    typed = typed_lines(
        42, 268,
        ["> machine learning // computer vision // robot learning",
         "> M.Sc. Computer Science @ University of Stuttgart",
         "> I measure where models break, then fix them"],
        21, YELLOW,
    )  # fmt: skip
    chips = "".join(
        f'<g transform="translate({x} 392)"><polygon points="{chamfer(w, 34, 9)}" fill="{BG}" fill-opacity="0.82" stroke="{c}" stroke-width="1.5"/>'
        + mono(w / 2, 23, label, 16, c, "middle", 600)
        + "</g>"
        for x, w, label, c in (
            (40, 200, "FOUNDATION MODELS", CYAN), (254, 162, "3D PERCEPTION", MAGENTA),
            (430, 174, "POLICY LEARNING", YELLOW), (618, 132, "LLM AGENTS", CYAN),
        )  # fmt: skip
    )
    body = "\n".join([stars, sun, skyline(rng, horizon), cars, perspective_floor(horizon, h), hud, name, typed, chips])
    extra = (
        f'<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{YELLOW}"/><stop offset="0.55" stop-color="#ff6b35"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>'
        f'<clipPath id="sky"><rect width="{W}" height="{horizon}"/></clipPath>'
    )
    return svg(h, body, "Madhan Raj Gopi Akila: machine learning, computer vision and robot learning", extra)


# ---- terminal --------------------------------------------------------------------------------
def terminal() -> str:
    h = 400
    rows = [
        ("prompt", "whoami --verbose"),
        ("kv", "name", "Madhan Raj Gopi Akila"),
        ("kv", "role", "ML / computer vision / robot learning"),
        ("kv", "study", "M.Sc. Computer Science (Autonomous Systems), Uni Stuttgart"),
        ("kv", "prev", "ML + CV intern, Mercedes-Benz AG (2026)"),
        ("kv", "focus", "foundation models, 3D perception, policy learning, agents"),
        ("kv", "status", "open to ML, CV and robotics roles"),
        ("prompt", "./run_benchmark --seeds 3 --held-out --report-failures"),
        ("ok", "[ok] seeds fixed   [ok] held-out set   [ok] failure cases logged"),
        ("prompt", ""),
    ]
    size, x0, y0, lead = 18, 44, 96, 30
    advance = size * CHAR
    out = [
        f'<rect x="0" y="0" width="{W}" height="52" fill="#000" opacity="0.35"/>',
        "".join(f'<circle cx="{40 + i * 26}" cy="26" r="8" fill="{c}"/>' for i, c in enumerate((MAGENTA, YELLOW, CYAN))),
        mono(W / 2, 32, "madhan@stuttgart: ~/profile", 17, DIM, "middle"),
    ]
    t = 0.4
    for i, row in enumerate(rows):
        y = y0 + i * lead
        if row[0] == "prompt":
            text, dur = "madhan@stuttgart:~$ " + row[1], 0.25 + 0.035 * len(row[1])
            spans = f'<tspan fill="{MAGENTA}">madhan@stuttgart</tspan><tspan fill="{DIM}">:~$ </tspan><tspan fill="{TEXT}">{esc(row[1])}</tspan>'
        elif row[0] == "kv":
            text, dur = f"  {row[1]:<8}{row[2]}", 0.3
            spans = f'<tspan fill="{CYAN}">  {row[1]:<8}</tspan><tspan fill="{TEXT}">{esc(row[2])}</tspan>'
        else:
            text, dur = "  " + row[1], 0.5
            spans = f'<tspan fill="{YELLOW}">  {esc(row[1])}</tspan>'
        width = len(text) * advance
        out.append(
            f'<clipPath id="row{i}"><rect x="{x0}" y="{y - size}" height="{size * 1.5}" width="0">'
            f'<animate attributeName="width" begin="{t:.2f}s" dur="{dur:.2f}s" fill="freeze" from="0" to="{width + 4:.0f}"/></rect></clipPath>'
            f'<text x="{x0}" y="{y}" font-family="{MONO}" font-size="{size}" textLength="{width:.0f}" lengthAdjust="spacingAndGlyphs" clip-path="url(#row{i})" xml:space="preserve">{spans}</text>'
        )
        t += dur + (0.35 if row[0] == "prompt" else 0.06)
    cursor_x = x0 + len("madhan@stuttgart:~$ ") * advance
    out.append(
        f'<rect x="{cursor_x:.0f}" y="{y0 + (len(rows) - 1) * lead - size * 0.85:.0f}" width="{advance:.1f}" height="{size * 1.05:.1f}" fill="{YELLOW}" opacity="0">'
        f'<animate attributeName="opacity" begin="{t:.2f}s" dur="0.9s" repeatCount="indefinite" values="1;1;0;0" keyTimes="0;0.5;0.5;1"/></rect>'
    )
    cx, cy = 990, 226
    rings = "".join(
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{c}" stroke-width="1.2" opacity="0.55" stroke-dasharray="{dash}">'
        f'<animateTransform attributeName="transform" type="rotate" dur="{d}s" repeatCount="indefinite" from="{a} {cx} {cy}" to="{a + s * 360} {cx} {cy}"/></ellipse>'
        for rx, ry, c, dash, d, a, s in ((168, 52, MAGENTA, "10 8", 30, -18, 1), (150, 150, PURPLE, "2 10", 60, 0, -1), (176, 40, YELLOW, "40 14", 22, 24, -1))
    )
    out += [
        f'<circle cx="{cx}" cy="{cy}" r="120" fill="{CYAN}" opacity="0.12" filter="url(#softglow)"/>',
        rings,
        wireframe(cx, cy, 108),
        mono(cx, 386, "MESH://ICOSA_12V_30E   ROT.Y 25.7 DEG/S", 13, DIM, "middle"),
    ]
    return svg(h, "\n".join(out), "Terminal: who I am and how I work")


# ---- section dividers ------------------------------------------------------------------------
def divider(index: str, title: str, note: str) -> str:
    h = 86
    body = (
        mono(40, 55, index, 30, YELLOW, weight=700)
        + glitch(108, 56, title, 34, dur=7, spacing=5)
        + mono(W - 40, 54, note, 16, DIM, "end")
        + f'<rect x="40" y="70" width="120" height="3" fill="url(#neon)"><animate attributeName="width" dur="5s" repeatCount="indefinite" values="120;{W - 80};120" calcMode="spline" keySplines="0.4 0 0.2 1;0.4 0 0.2 1" keyTimes="0;0.5;1"/></rect>'
    )
    return svg(h, body, title)


# ---- project cards ---------------------------------------------------------------------------
PROJECTS = [
    dict(
        slug="robo-shiftbench", index="01", name="ROBO-SHIFTBENCH", colour=CYAN,
        lines=["Does the training objective change how a robot policy fails?",
               "ACT vs diffusion vs flow matching under 16 distribution shifts."],
        metrics=[("18", "policies trained"), ("15,300", "evaluation episodes"), ("2 vs 5", "sampler steps, flow vs diffusion")],
        tags=["PYTORCH", "MUJOCO", "IMITATION LEARNING", "FLOW MATCHING"],
    ),
    dict(
        slug="scene-query-3d", index="02", name="SCENE-QUERY-3D", colour=MAGENTA,
        lines=["Ask where something is, get a 3D position.",
               "SAM 3 + Depth Anything 3 object maps, served to LLM agents over MCP."],
        metrics=[("144/144", "objects within 5 cm, known poses"), ("~1 cm", "median error"), ("24", "scenes with ground truth")],
        tags=["SAM 3", "DEPTH ANYTHING 3", "MCP", "3D VISION"],
    ),
    dict(
        slug="fewshot-anomaly", index="03", name="FEWSHOT-ANOMALY", colour=YELLOW,
        lines=["Industrial anomaly detection from one normal image, no training.",
               "Frozen DINOv3 features, exported to ONNX behind FastAPI + Docker."],
        metrics=[("91.4", "AUPRO from 1 reference image"), ("76.2", "same pipeline, CNN features"), ("780", "benchmark runs on MVTec AD")],
        tags=["DINOV3", "ONNX RUNTIME", "FASTAPI", "DOCKER"],
    ),
    dict(
        slug="dr-transfer-bench", index="04", name="DR-TRANSFER-BENCH", colour=CYAN,
        lines=["How much domain randomisation does a policy need, and at what cost?",
               "PPO on GPU-parallel MuJoCo Warp worlds, tested on held-out dynamics."],
        metrics=[("99 > 29%", "falls on held-out dynamics"), ("2,048", "parallel worlds on one GPU"), ("20", "training runs")],
        tags=["MUJOCO WARP", "PPO", "SIM-TO-SIM TRANSFER", "PYTORCH"],
    ),
    dict(
        slug="dreamcheck", index="05", name="DREAMCHECK", colour=MAGENTA,
        lines=["Hackathon workbench for debugging robot policy failures.",
               "Stage-by-stage judge, action traces, LeRobot import, A/B checkpoints."],
        metrics=[("0/20 > 8/10", "held-out relay passes, simulator-assisted"), ("3", "fine-tuned checkpoints"), ("2-arm", "manipulation tasks in MuJoCo")],
        tags=["MUJOCO", "LEROBOT", "POLICY FINE-TUNING"],
    ),
]  # fmt: skip


def card(p: dict) -> str:
    h, c = 330, p["colour"]
    out = [
        # faux depth: the index block is extruded towards the viewer
        f'<polygon points="{chamfer(118, 118, 20, 52, 50)}" fill="{MAGENTA}" opacity="0.55"/>',
        f'<polygon points="{chamfer(118, 118, 20, 46, 44)}" fill="{CYAN}" opacity="0.55"/>',
        f'<polygon points="{chamfer(118, 118, 20, 40, 38)}" fill="{BG}" stroke="{c}" stroke-width="2"/>',
        mono(99, 118, p["index"], 62, c, "middle", 700),
        glitch(188, 92, p["name"], 54, dur=6 + int(p["index"]) * 0.7, spacing=4),
        f'<text x="190" y="128" font-family="{DISPLAY}" font-size="21" fill="{TEXT}">{esc(p["lines"][0])}</text>',
        f'<text x="190" y="156" font-family="{DISPLAY}" font-size="21" fill="{DIM}">{esc(p["lines"][1])}</text>',
    ]
    tile_w, gap, y = 360, 20, 186
    for i, (value, label) in enumerate(p["metrics"]):
        x = 40 + i * (tile_w + gap)
        out += [
            f'<polygon points="{chamfer(tile_w, 86, 14, x, y)}" fill="#000" fill-opacity="0.38" stroke="{c}" stroke-opacity="0.55" stroke-width="1.2"/>',
            f'<rect x="{x}" y="{y + 14}" width="4" height="58" fill="{c}"><animate attributeName="opacity" dur="2.4s" begin="{i * 0.5}s" repeatCount="indefinite" values="1;0.25;1"/></rect>',
            f'<text x="{x + 22}" y="{y + 44}" font-family="{MONO}" font-size="34" font-weight="700" fill="{YELLOW}" filter="url(#glow)">{esc(value)}</text>',
            mono(x + 22, y + 70, label.upper(), 14, DIM),
        ]
    x = 40
    for tag in p["tags"]:
        w = len(tag) * 14 * CHAR + 22
        out.append(f'<rect x="{x}" y="288" width="{w:.0f}" height="26" rx="3" fill="none" stroke="{DIM}" stroke-opacity="0.7"/>')
        out.append(mono(x + w / 2, 306, tag, 14, TEXT, "middle"))
        x += w + 10
    out.append(
        mono(W - 40, 307, "OPEN REPOSITORY >>", 16, c, "end", 700, extra='filter="url(#glow)"')
        + f'<rect x="-200" y="0" width="160" height="{h}" fill="{c}" opacity="0.06"><animate attributeName="x" dur="5.5s" begin="{int(p["index"]) * 0.8}s" repeatCount="indefinite" values="-200;{W + 40}"/></rect>'
    )
    return svg(h, "\n".join(out), f'{p["name"]}: {p["lines"][0]}')


# ---- tech sphere -----------------------------------------------------------------------------
SPHERE_WORDS = [
    "PyTorch", "MuJoCo", "DINOv3", "SAM 3", "ONNX", "Docker", "FastAPI", "LeRobot", "Open3D", "OpenCV",
    "CUDA", "Python", "C++", "MCP", "PPO", "Warp", "COLMAP", "timm", "uv", "pytest",
    "Isaac Sim", "Transformers", "Depth Anything", "Linux", "GitHub Actions", "UR3e",
]  # fmt: skip
TOOLBOX = [
    ("LEARNING", "PyTorch / Transformers / timm / scikit-learn / ONNX Runtime"),
    ("VISION + 3D", "DINOv2-v3 / SAM / Depth Anything / FoundationPose / Open3D"),
    ("ROBOTICS", "MuJoCo + Warp / Isaac Sim / LeRobot / UR3e / BlenderProc"),
    ("AGENTS", "LLM tool calling / MCP servers / Google ADK"),
    ("ENGINEERING", "Docker / FastAPI / GitHub Actions / uv / pytest / CUDA"),
    ("LANGUAGES", "Python / C and C++ / SQL / Bash"),
]


def techsphere() -> str:
    h, cx, cy, radius = 470, 262, 240, 168
    frames, dur, tilt = 60, 26.0, 0.32
    n = len(SPHERE_WORDS)
    golden = math.pi * (3 - 5**0.5)
    base = []
    for i in range(n):  # Fibonacci lattice: evenly spread points on a sphere
        y = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - y * y)
        base.append((r * math.cos(golden * i), y, r * math.sin(golden * i)))
    out = [
        f'<circle cx="{cx}" cy="{cy}" r="{radius + 10}" fill="{PURPLE}" opacity="0.2" filter="url(#softglow)"/>',
        "".join(
            f'<ellipse cx="{cx}" cy="{cy}" rx="{radius * math.cos(a):.0f}" ry="{radius}" fill="none" stroke="{CYAN}" stroke-opacity="0.16"/>'
            f'<ellipse cx="{cx}" cy="{cy + radius * math.sin(a) * 0.9:.0f}" rx="{radius * math.cos(a):.0f}" ry="{radius * math.cos(a) * math.sin(tilt):.0f}" fill="none" stroke="{MAGENTA}" stroke-opacity="0.2"/>'
            f'<ellipse cx="{cx}" cy="{cy - radius * math.sin(a) * 0.9:.0f}" rx="{radius * math.cos(a):.0f}" ry="{radius * math.cos(a) * math.sin(tilt):.0f}" fill="none" stroke="{MAGENTA}" stroke-opacity="0.2"/>'
            for a in (0.0, 0.5, 1.0)
        ),
    ]
    for word, p in zip(SPHERE_WORDS, base):
        track = [project(rotate(p, 2 * math.pi * f / frames, tilt), cx, cy, radius, 5.0) for f in range(frames + 1)]
        depth = [(t[2] + 1) / 2 for t in track]
        colour = (CYAN, MAGENTA, YELLOW, TEXT)[SPHERE_WORDS.index(word) % 4]
        anims = "".join(
            f'<animate attributeName="{a}" dur="{dur}s" repeatCount="indefinite" values="{";".join(vals)}"/>'
            for a, vals in (
                ("x", [f"{t[0]:.1f}" for t in track]),
                ("y", [f"{t[1]:.1f}" for t in track]),
                ("opacity", [f"{0.12 + 0.88 * d:.2f}" for d in depth]),
                ("font-size", [f"{11 + 11 * d:.1f}" for d in depth]),
            )
        )
        out.append(f'<text text-anchor="middle" font-family="{MONO}" font-weight="700" fill="{colour}" x="{track[0][0]:.1f}" y="{track[0][1]:.1f}" font-size="16">{esc(word)}{anims}</text>')
    x0 = 520
    out.append(mono(x0, 62, "STACK://LOADED_MODULES", 17, DIM))
    for i, (key, value) in enumerate(TOOLBOX):
        y = 112 + i * 58
        out += [
            f'<rect x="{x0}" y="{y - 22}" width="4" height="40" fill="{(CYAN, MAGENTA, YELLOW)[i % 3]}"><animate attributeName="opacity" dur="3s" begin="{i * 0.4}s" repeatCount="indefinite" values="1;0.3;1"/></rect>',
            mono(x0 + 18, y - 4, key, 15, (CYAN, MAGENTA, YELLOW)[i % 3], weight=700),
            mono(x0 + 18, y + 18, value, 17, TEXT),
        ]
    out.append(mono(cx, 448, "ROTATING 3D TAG CLOUD  //  26 NODES", 13, DIM, "middle"))
    return svg(h, "\n".join(out), "Tech stack: " + ", ".join(SPHERE_WORDS))


# ---- footer and avatar -----------------------------------------------------------------------
def footer() -> str:
    h = 150
    rng = random.Random(3)
    bars = []
    for i in range(96):
        x = 40 + i * 11.7
        a, b, c = (rng.uniform(8, 70) for _ in range(3))
        colour = CYAN if i % 3 else MAGENTA
        bars.append(
            f'<rect x="{x:.1f}" width="6" fill="{colour}" opacity="0.8" y="{104 - a:.0f}" height="{a:.0f}">'
            f'<animate attributeName="height" dur="{rng.uniform(0.9, 1.9):.2f}s" repeatCount="indefinite" values="{a:.0f};{b:.0f};{c:.0f};{a:.0f}"/>'
            f'<animate attributeName="y" dur="{rng.uniform(0.9, 1.9):.2f}s" repeatCount="indefinite" values="{104 - a:.0f};{104 - b:.0f};{104 - c:.0f};{104 - a:.0f}"/></rect>'
        )
    # keep height and y in phase: reuse one duration per bar
    fixed = []
    for bar in bars:
        first = bar.split('dur="')[1].split('"')[0]
        parts = bar.split('dur="')
        fixed.append(parts[0] + f'dur="{first}' + parts[1][len(first):] + f'dur="{first}' + parts[2][parts[2].index('"'):])
    body = (
        "".join(fixed)
        + f'<line x1="40" x2="{W - 40}" y1="106" y2="106" stroke="{CYAN}" stroke-width="1.5"/>'
        + mono(40, 134, "END OF LINE.", 17, YELLOW, weight=700)
        + mono(W - 40, 134, "SVG + SMIL, NO SCRIPTS  //  GENERATED BY tools/build_assets.py", 15, DIM, "end")
    )
    return svg(h, body, "End of profile")


def avatar() -> str:
    s = 800
    hexagon = " ".join(f"{400 + 330 * math.cos(math.pi / 3 * i + math.pi / 6):.1f},{400 + 330 * math.sin(math.pi / 3 * i + math.pi / 6):.1f}" for i in range(6))
    rng = random.Random(11)
    grid = "".join(f'<line x1="0" x2="{s}" y1="{y}" y2="{y}" stroke="{PURPLE}" stroke-opacity="0.14"/><line y1="0" y2="{s}" x1="{y}" x2="{y}" stroke="{PURPLE}" stroke-opacity="0.14"/>' for y in range(0, s, 40))
    stars = "".join(f'<circle cx="{rng.uniform(0, s):.0f}" cy="{rng.uniform(0, s):.0f}" r="{rng.choice((1.5, 2, 3))}" fill="#fff" opacity="{rng.uniform(0.2, 0.8):.2f}"/>' for _ in range(60))
    m = "M 268 560 L 268 250 L 400 430 L 532 250 L 532 560"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}" width="{s}" height="{s}">
{defs()}
<rect width="{s}" height="{s}" fill="url(#bg)"/>
{grid}{stars}
<circle cx="400" cy="400" r="300" fill="{MAGENTA}" opacity="0.22" filter="url(#softglow)"/>
{static_wireframe(400, 400, 285, yaw=0.62, pitch=0.5, colour=CYAN, width=2.5)}
<polygon points="{hexagon}" fill="none" stroke="url(#neon)" stroke-width="12" filter="url(#glow)"/>
<g fill="none" stroke-width="54" stroke-linejoin="miter" stroke-linecap="square">
  <path d="{m}" stroke="{CYAN}" transform="translate(-12 0)" opacity="0.9"/>
  <path d="{m}" stroke="{MAGENTA}" transform="translate(12 0)" opacity="0.9"/>
  <path d="{m}" stroke="#ffffff"/>
</g>
<rect width="{s}" height="{s}" fill="url(#scan)"/>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    files = {
        "header.svg": header(),
        "terminal.svg": terminal(),
        "techsphere.svg": techsphere(),
        "footer.svg": footer(),
        "avatar.svg": avatar(),
        "section-builds.svg": divider("01", "SELECTED BUILDS", "5 REPOSITORIES  //  EVERY NUMBER MEASURED"),
        "section-stack.svg": divider("02", "LOADED MODULES", "TOOLS I USE"),
        "section-activity.svg": divider("03", "ACTIVITY GRID", "CONTRIBUTIONS, LAST 12 MONTHS"),
    }
    for p in PROJECTS:
        files[f'card-{p["slug"]}.svg'] = card(p)
    for name, content in files.items():
        (ASSETS / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"{name:28s} {len(content) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
