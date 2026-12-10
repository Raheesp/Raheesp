#!/usr/bin/env python3
"""Writes the fixed SVG images of the profile README (banner, proof tiles,
project cards, tools) in a dark and a light version into assets/.

Run by hand after you change the wording here:  python make_static.py
The daily Action does NOT run this file; it only runs build.py (activity card).
Standard library only.

Design: neutral greys that sit on GitHub's own page colours (#ffffff and
#0d1117), drawn in isometric projection so the robots look three-dimensional,
and one accent colour (GitHub's green) used only for things that are running:
status pulses, lit LEDs, the robot's work. Motion is CSS only and is switched
off for people who ask their system for reduced motion: they see a still
frame that is a complete picture on its own. No script, no external font, no
external image, nothing fetched.
"""
import math
import os
import sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets")

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Roboto, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', 'Cascadia Code', Consolas, Menlo, monospace"
C30 = math.cos(math.pi / 6)

# Neutral palette. `acc` is the only colour; it marks what is running.
THEMES = {
    "light": dict(
        panel="#F6F8FA", edge="#D1D9E0", ink="#1F2328", soft="#59636E", faint="#8C959F", acc="#1F883D",
        line="#C9D1D9",                                               # hairline on light objects
        w_top="#FFFFFF", w_left="#EEF1F4", w_right="#DCE2E8",         # white objects: robots, waiting jobs
        k_top="#3D444D", k_left="#2B3036", k_right="#1F2328",         # dark objects: finished jobs, screens
        m_top="#DCE2E8", m_left="#C9D1D9", m_right="#B6C0CA",         # mid grey: conveyor, rack, pedestals
        s_top="#EEF1F4", s_left="#E1E6EB", s_right="#D3DAE1",         # floor slab
        grid="#E1E6EB", stripe="#C3CCD5", shadow="#1F2328", shadow_op=".09",
        chip="#FFFFFF", chip_edge="#D1D9E0", screen="#25292E", shine="#FFFFFF", shine_op=".55",
        jw_top="#FFFFFF", jw_left="#EEF1F4", jw_right="#DCE2E8",      # a job waiting or running
        jd_top="#3D444D", jd_left="#2B3036", jd_right="#1F2328",      # a finished job
        rail_top="#FFFFFF", rail_left="#C9D1D9", rail_right="#B6C0CA", wait_dot="#C9D1D9",
    ),
    "dark": dict(
        panel="#151B23", edge="#30363D", ink="#F0F6FC", soft="#9198A1", faint="#656C76", acc="#3FB950",
        line="#0D1117",
        w_top="#E6EDF3", w_left="#B7BFC8", w_right="#8B949E",
        k_top="#4A5361", k_left="#3A4350", k_right="#2F3742",
        m_top="#343C47", m_left="#29303A", m_right="#20262E",
        s_top="#1C232C", s_left="#171C23", s_right="#11151B",
        grid="#252C36", stripe="#444D59", shadow="#000000", shadow_op=".38",
        chip="#1A2029", chip_edge="#30363D", screen="#0D1117", shine="#FFFFFF", shine_op=".06",
        jw_top="#4A5361", jw_left="#3A4350", jw_right="#2F3742",
        jd_top="#E6EDF3", jd_left="#B7BFC8", jd_right="#8B949E",
        rail_top="#58616E", rail_left="#3F4753", rail_right="#333A45", wait_dot="#656C76",
    ),
}


def n(v):
    """Short number for SVG attributes."""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Iso:
    """Isometric projection: world x runs right-down, y runs left-down, z up."""

    def __init__(self, ox, oy, k):
        self.ox, self.oy, self.k = ox, oy, k

    def p(self, x, y, z=0.0):
        return (self.ox + (x - y) * C30 * self.k, self.oy + (x + y) * 0.5 * self.k - z * self.k)

    def v(self, dx, dy=0.0, dz=0.0):
        return ((dx - dy) * C30 * self.k, (dx + dy) * 0.5 * self.k - dz * self.k)

    def pts(self, pts):
        return " ".join(f"{n(a)},{n(b)}" for a, b in (self.p(*q) for q in pts))

    def poly(self, pts, fill, attrs=""):
        return f'<polygon points="{self.pts(pts)}" fill="{fill}"{attrs}/>'

    def box(self, x, y, z, w, d, h, top, left, right, stroke=None, cls=("", "", ""), sw=.6):
        st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
        ct, cl, cr = (f' class="{c}"' if c else "" for c in cls)
        return (self.poly([(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)], left, cl + st)
                + self.poly([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], right, cr + st)
                + self.poly([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], top, ct + st))

    def line(self, a, b, stroke, width=1, attrs=""):
        (x1, y1), (x2, y2) = self.p(*a), self.p(*b)
        return f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{stroke}" stroke-width="{width}"{attrs}/>'

    def disc(self, x, y, z, r):
        """A circle lying on a horizontal plane: cx, cy, rx, ry."""
        cx, cy = self.p(x, y, z)
        return cx, cy, r * self.k * C30 * math.sqrt(2), r * self.k * 0.5 * math.sqrt(2)


def white(c, I, x, y, z, w, d, h, cls=("", "", "")):
    return I.box(x, y, z, w, d, h, c["w_top"], c["w_left"], c["w_right"], c["line"], cls)


def mid(c, I, x, y, z, w, d, h):
    return I.box(x, y, z, w, d, h, c["m_top"], c["m_left"], c["m_right"])


def slab(c, I, x, y, z, w, d, h):
    return I.box(x, y, z, w, d, h, c["s_top"], c["s_left"], c["s_right"])


def head(w, h, title, desc):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="t d" fill="none">\n'
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>\n')


def rot(cx, cy, a):
    """CSS transform that rotates by `a` degrees around (cx, cy), written so it never depends on transform-origin."""
    return f"translate({n(cx)}px,{n(cy)}px) rotate({n(a)}deg) translate({n(-cx)}px,{n(-cy)}px)"


def grow(cx, cy, s, sy=None):
    sy = s if sy is None else sy
    return f"translate({n(cx)}px,{n(cy)}px) scale({n(s)},{n(sy)}) translate({n(-cx)}px,{n(-cy)}px)"


def pulse_ring(cx, cy, r, color, cls, ry=None, width=1.4):
    """A ring that grows and fades around a status dot (`cls` names its animation)."""
    ry = r if ry is None else ry
    return (f'<ellipse class="{cls}" cx="{n(cx)}" cy="{n(cy)}" rx="{n(r)}" ry="{n(ry)}" stroke="{color}" '
            f'stroke-width="{width}" opacity="0"/>')


def ring_css(name, cx, cy, big, dur, delay=0.0):
    return (f".{name}{{animation:{name} {dur}s cubic-bezier(.2,.6,.3,1) {delay}s infinite}}"
            f"@keyframes {name}{{0%{{transform:{grow(cx, cy, 1)};opacity:.75}}"
            f"100%{{transform:{grow(cx, cy, big)};opacity:0}}}}")


def base_css(c):
    return (f".sans{{font-family:{SANS}}}.mono{{font-family:{MONO}}}"
            f".ink{{fill:{c['ink']}}}.soft{{fill:{c['soft']}}}.faint{{fill:{c['faint']}}}.acc{{fill:{c['acc']}}}")


def motion(rules):
    """Every animation lives inside this block, so reduced motion gets the still frame."""
    return "@media (prefers-reduced-motion: no-preference){" + rules + "}"


# ================================================================= banner
def ik(S, W, L1, L2):
    """Angles (upper arm, forearm relative, gripper relative) that put the wrist on W with the elbow raised."""
    dx, dy = W[0] - S[0], W[1] - S[1]
    d = min(math.hypot(dx, dy), L1 + L2 - .01)
    th = math.atan2(dy, dx)
    al = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    a1 = th - al
    ex, ey = S[0] + L1 * math.cos(a1), S[1] + L1 * math.sin(a1)
    b = math.atan2(W[1] - ey, W[0] - ex)
    return math.degrees(a1), math.degrees(b - a1), 90 - math.degrees(b)


def banner(c):
    W, H = 880, 384
    I = Iso(588, 118, 31)
    css = [base_css(c)]
    anim = []
    out = []

    # ---- timing: one job crosses the cell in T seconds; a new job every T/3 seconds
    T, GAP = 12.0, 4.0
    X0, XS, XE, XB = .55, 4.0, 8.375, 9.075          # start, under the arm, end of belt, inside the bin
    Z0, ZB, TY = .62, .05, 1.725                      # belt top, bin floor, job's y on the belt
    P_ON, P_END, P_MID, P_DROP, P_FADE = 3.0, 75.0, 77.5, 80.0, 90.0
    speed = (XE - X0) / ((P_END - P_ON) / 100 * T)    # world units per second
    p_at = lambda x: P_ON + (x - X0) / (XE - X0) * (P_END - P_ON)
    t_station = p_at(XS) / 100 * T

    # ---- floor
    out.append(f'<g>{slab(c, I, 0, 0, -.45, 10.2, 5, .45)}')
    for i in range(1, 11):
        out.append(I.line((i, 0, 0), (i, 5, 0), c["grid"], 1))
    for j in range(1, 5):
        out.append(I.line((0, j, 0), (10.2, j, 0), c["grid"], 1))
    out.append('</g>')
    # shadows on the floor
    sh = f' opacity="{c["shadow_op"]}"'
    out.append(I.poly([(.55, 1.65, 0), (9.0, 1.65, 0), (9.0, 3.05, 0), (.55, 3.05, 0)], c["shadow"], sh))
    acx, acy, arx, ary = I.disc(4.25, 3.95, 0, .55)
    out.append(f'<ellipse cx="{n(acx)}" cy="{n(acy)}" rx="{n(arx)}" ry="{n(ary)}" fill="{c["shadow"]}"{sh}/>')

    # ---- status beacon at the back (one lamp, the accent colour)
    bx, by, bz = .7, .7, 0
    out.append(mid(c, I, bx - .22, by - .22, 0, .44, .44, .14))
    out.append(I.line((bx, by, .14), (bx, by, 1.55), c["faint"], 2.2, ' stroke-linecap="round"'))
    lx, ly = I.p(bx, by, 1.78)
    out.append(f'<rect x="{n(lx - 6)}" y="{n(ly - 8)}" width="12" height="16" rx="4" fill="{c["k_left"]}"/>')
    out.append(f'<rect class="lamp" x="{n(lx - 4.5)}" y="{n(ly - 6.5)}" width="9" height="13" rx="3" fill="{c["acc"]}"/>')
    out.append(pulse_ring(lx, ly, 9, c["acc"], "pr1"))
    anim.append(ring_css("pr1", lx, ly, 2.6, 2.4))
    anim.append(".lamp{animation:lamp 2.4s ease-in-out infinite}@keyframes lamp{0%,100%{opacity:1}50%{opacity:.55}}")

    # ---- conveyor
    out.append(mid(c, I, .4, 1.5, 0, 8.4, 1.3, .62))
    for x in (1.2, 4.6, 8.0):  # leg shadows read as feet under the belt
        out.append(I.poly([(x, 2.8, 0), (x + .25, 2.8, 0), (x + .25, 2.8, .12), (x, 2.8, .12)], c["k_left"], ' opacity=".35"'))
    belt_top = [(.4, 1.5, Z0), (8.8, 1.5, Z0), (8.8, 2.8, Z0), (.4, 2.8, Z0)]
    out.append(f'<clipPath id="belt"><polygon points="{I.pts(belt_top)}"/></clipPath>')
    stripes = "".join(I.line((x, 1.5, Z0), (x, 2.8, Z0), c["stripe"], 1.6) for x in [.4 + i * .5 - .5 for i in range(19)])
    sdx, sdy = I.v(.5)
    out.append(f'<g clip-path="url(#belt)"><g class="belt">{stripes}</g></g>')
    anim.append(f".belt{{animation:belt {n(.5 / speed)}s linear infinite}}"
                f"@keyframes belt{{from{{transform:translate(0,0)}}to{{transform:translate({n(sdx)}px,{n(sdy)}px)}}}}")
    out.append(I.box(.4, 1.42, Z0, 8.4, .08, .1, c["rail_top"], c["rail_left"], c["rail_right"]))      # back rail

    # ---- bin, back walls and floor
    b0x, b1x, b0y, b1y, bh = 8.95, 10.05, 1.35, 2.95, .5
    out.append(I.poly([(b0x, b0y, 0), (b1x, b0y, 0), (b1x, b0y, bh), (b0x, b0y, bh)], c["m_left"]))   # back wall, inside
    out.append(I.poly([(b0x, b0y, 0), (b0x, b1y, 0), (b0x, b1y, bh), (b0x, b0y, bh)], c["m_right"]))  # left wall, inside
    out.append(I.poly([(b0x, b0y, .02), (b1x, b0y, .02), (b1x, b1y, .02), (b0x, b1y, .02)], c["k_right"], ' opacity=".55"'))

    # ---- jobs on the belt
    def tr(x, z):
        dx, dy = I.v(x - X0, 0, z - Z0)
        return f"translate({n(dx)}px,{n(dy)}px)"

    kf = (f"0%{{transform:{tr(X0, Z0 + .9)};opacity:0;animation-timing-function:cubic-bezier(.5,0,1,1)}}"
          f"{n(P_ON)}%{{transform:{tr(X0, Z0)};opacity:1;animation-timing-function:linear}}"
          f"{n(P_END)}%{{transform:{tr(XE, Z0)};opacity:1;animation-timing-function:ease-in}}"
          f"{n(P_MID)}%{{transform:{tr(8.85, Z0 - .05)};opacity:1;animation-timing-function:ease-in}}"
          f"{n(P_DROP)}%{{transform:{tr(XB, ZB)};opacity:1}}"
          f"{n(P_FADE)}%{{transform:{tr(XB, ZB)};opacity:0}}"
          f"100%{{transform:{tr(X0, Z0 + .9)};opacity:0}}")
    anim.append(f".job{{animation:job {T}s infinite}}@keyframes job{{{kf}}}")
    ps = p_at(XS)
    done_at = ps + 3
    for face, q, d in (("jt", "jw_top", "jd_top"), ("jl", "jw_left", "jd_left"), ("jr", "jw_right", "jd_right")):
        anim.append(f".{face}{{animation:{face} {T}s infinite}}"
                    f"@keyframes {face}{{0%,{n(ps)}%{{fill:{c[q]}}}{n(done_at)}%,100%{{fill:{c[d]}}}}}")
    anim.append(f".jled{{animation:jled {T}s infinite}}"
                f"@keyframes jled{{0%,{n(ps - 6)}%{{fill:{c['faint']}}}{n(ps - 3)}%,{n(done_at)}%{{fill:{c['acc']}}}"
                f"{n(done_at + 3)}%,100%{{fill:{c['jw_left']}}}}}")
    still = [(1.75, False), (XS, False), (7.05, True)]          # the picture without motion
    for i, (sx, done) in enumerate(still):
        delay = -i * GAP
        q = ("jd_top", "jd_left", "jd_right") if done else ("jw_top", "jw_left", "jw_right")
        job = I.box(X0, TY, Z0, .85, .85, .32, c[q[0]], c[q[1]], c[q[2]],
                    c["line"] if (c is THEMES["light"] and not done) else None, ("jt", "jl", "jr"))
        lx, ly = I.p(X0 + .425, TY + .425, Z0 + .32)
        led = (f'<ellipse class="jled" cx="{n(lx)}" cy="{n(ly)}" rx="3.4" ry="2" '
               f'fill="{c["jw_left"] if done else (c["acc"] if sx == XS else c["faint"])}"/>')
        out.append(f'<g class="job" style="transform:{tr(sx, Z0)};animation-delay:{delay}s">'
                   f'<g style="animation-delay:{delay}s">{job.replace("/>", f" style=\"animation-delay:{delay}s\"/>")}'
                   f'{led.replace("/>", f" style=\"animation-delay:{delay}s\"/>")}</g></g>')

    out.append(I.box(.4, 2.8, Z0, 8.4, .08, .1, c["rail_top"], c["rail_left"], c["rail_right"]))       # front rail

    # ---- bin, front walls
    out.append(I.poly([(b0x, b1y, 0), (b1x, b1y, 0), (b1x, b1y, bh), (b0x, b1y, bh)], c["m_left"]))
    out.append(I.poly([(b1x, b0y, 0), (b1x, b1y, 0), (b1x, b1y, bh), (b1x, b0y, bh)], c["m_right"]))
    out.append(I.poly([(b0x, b0y, bh), (b1x, b0y, bh), (b1x, b1y, bh), (b0x, b1y, bh)], "none",
                      f' stroke="{c["rail_top"]}" stroke-width="1.2" stroke-linejoin="round"'))
    blx, bly = I.p((b0x + b1x) / 2, b1y, bh * .55)
    out.append(f'<circle class="binled" cx="{n(blx)}" cy="{n(bly)}" r="2.6" fill="{c["faint"]}"/>')
    land = (P_DROP / 100 * T) % GAP
    anim.append(f".binled{{animation:binled {GAP}s {n(land - GAP)}s infinite}}"
                f"@keyframes binled{{0%,30%{{fill:{c['acc']}}}45%,100%{{fill:{c['faint']}}}}}")

    # ---- robot arm in front of the belt
    ax, ay = 4.15, 3.85
    cx_, cy_, rx_, ry_ = I.disc(ax, ay, 0, .4)
    top_y = cy_ - .45 * I.k
    out.append(f'<path d="M{n(cx_ - rx_)},{n(cy_)} L{n(cx_ - rx_)},{n(top_y)} A{n(rx_)},{n(ry_)} 0 0 1 {n(cx_ + rx_)},{n(top_y)} '
               f'L{n(cx_ + rx_)},{n(cy_)} A{n(rx_)},{n(ry_)} 0 0 1 {n(cx_ - rx_)},{n(cy_)} Z" fill="{c["w_left"]}" '
               f'stroke="{c["line"]}" stroke-width=".6"/>')
    out.append(f'<ellipse cx="{n(cx_)}" cy="{n(top_y)}" rx="{n(rx_)}" ry="{n(ry_)}" fill="{c["w_top"]}" stroke="{c["line"]}" stroke-width=".6"/>')
    tx, ty, trx, try_ = I.disc(ax, ay, .45, .26)
    tt = ty - .3 * I.k
    out.append(f'<path d="M{n(tx - trx)},{n(ty)} L{n(tx - trx)},{n(tt)} A{n(trx)},{n(try_)} 0 0 1 {n(tx + trx)},{n(tt)} '
               f'L{n(tx + trx)},{n(ty)} A{n(trx)},{n(try_)} 0 0 1 {n(tx - trx)},{n(ty)} Z" fill="{c["k_left"]}"/>')
    out.append(f'<ellipse cx="{n(tx)}" cy="{n(tt)}" rx="{n(trx)}" ry="{n(try_)}" fill="{c["k_top"]}"/>')
    S = (tx, tt - 4)
    L1, L2, G = 44.0, 44.0, 13.0

    def tip(x):                                   # top centre of a job at belt position x
        return I.p(x + .425, TY + .425, Z0 + .32)

    A = tip(XS)
    B = tip(XS + speed * .4)
    WA, WB = (A[0], A[1] - G), (B[0], B[1] - G)
    poses = {"rest": ik(S, (S[0] + 2, S[1] - 76), L1, L2), "hoverA": ik(S, (WA[0], WA[1] - 16), L1, L2),
             "A": ik(S, WA, L1, L2), "B": ik(S, WB, L1, L2), "hoverB": ik(S, (WB[0], WB[1] - 16), L1, L2)}
    E0 = (S[0] + L1, S[1])
    W0 = (S[0] + L1 + L2, S[1])
    plan = [(0, "rest"), (18, "hoverA"), (30, "A"), (40, "B"), (52, "hoverB"), (72, "rest"), (100, "rest")]
    arm_delay = (t_station % GAP) - .30 * GAP
    for k, (cx0, cy0) in enumerate((S, E0, W0)):
        frames = "".join(f"{p}%{{transform:{rot(cx0, cy0, poses[name][k])}}}" for p, name in plan)
        anim.append(f".seg{k}{{animation:seg{k} {GAP}s cubic-bezier(.45,0,.25,1) {n(arm_delay)}s infinite}}"
                    f"@keyframes seg{k}{{{frames}}}")
    still_pose = poses["A"]
    w = c["w_top"]
    gr = (f'<g class="seg2" style="transform:{rot(*W0, still_pose[2])}">'
          f'<rect x="{n(W0[0] - 2)}" y="{n(W0[1] - 5)}" width="9" height="10" rx="2" fill="{c["k_left"]}"/>'
          f'<rect x="{n(W0[0] + 6)}" y="{n(W0[1] - 6)}" width="7" height="2.6" rx="1.2" fill="{c["k_top"]}"/>'
          f'<rect x="{n(W0[0] + 6)}" y="{n(W0[1] + 3.4)}" width="7" height="2.6" rx="1.2" fill="{c["k_top"]}"/>'
          f'<circle cx="{n(W0[0])}" cy="{n(W0[1])}" r="4.6" fill="{c["k_top"]}"/></g>')
    fore = (f'<g class="seg1" style="transform:{rot(*E0, still_pose[1])}">'
            f'<rect x="{n(E0[0] - 5)}" y="{n(E0[1] - 6)}" width="{n(L2 + 10)}" height="12" rx="6" fill="{w}" stroke="{c["line"]}" stroke-width=".6"/>'
            f'<rect x="{n(E0[0] + 4)}" y="{n(E0[1] + 2)}" width="{n(L2 - 8)}" height="3" rx="1.5" fill="{c["w_right"]}"/>'
            f'{gr}<circle cx="{n(E0[0])}" cy="{n(E0[1])}" r="6.4" fill="{c["k_top"]}"/>'
            f'<circle cx="{n(E0[0])}" cy="{n(E0[1])}" r="2.4" fill="{c["acc"]}"/></g>')
    out.append(f'<g class="seg0" style="transform:{rot(*S, still_pose[0])}">'
               f'<rect x="{n(S[0] - 7)}" y="{n(S[1] - 7.5)}" width="{n(L1 + 14)}" height="15" rx="7.5" fill="{w}" stroke="{c["line"]}" stroke-width=".6"/>'
               f'<rect x="{n(S[0] + 6)}" y="{n(S[1] + 2.5)}" width="{n(L1 - 12)}" height="3.4" rx="1.7" fill="{c["w_right"]}"/>'
               f'{fore}<circle cx="{n(S[0])}" cy="{n(S[1])}" r="7.6" fill="{c["k_top"]}"/>'
               f'<circle cx="{n(S[0])}" cy="{n(S[1])}" r="3" fill="{c["faint"]}"/></g>')
    # the moment of work: a soft flash where the gripper meets the job
    fx, fy = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2 + 1
    out.append(f'<g class="flash" opacity="0"><ellipse cx="{n(fx)}" cy="{n(fy)}" rx="13" ry="7" fill="{c["acc"]}" opacity=".22"/>'
               f'<ellipse cx="{n(fx)}" cy="{n(fy)}" rx="5" ry="2.8" fill="{c["acc"]}"/></g>')
    anim.append(f".flash{{animation:flash {GAP}s ease-out {n(arm_delay)}s infinite}}"
                f"@keyframes flash{{0%,29%{{opacity:0}}33%{{opacity:1}}41%{{opacity:.85}}48%,100%{{opacity:0}}}}")

    # ---- the dispatcher bot at the start of the belt
    bx0, by0 = .2, 3.2
    bob = []
    bob.append(f'<ellipse cx="{n(I.p(bx0 + .35, by0 + .3)[0])}" cy="{n(I.p(bx0 + .35, by0 + .3)[1])}" rx="17" ry="8" fill="{c["shadow"]}"{sh}/>')
    bot = white(c, I, bx0, by0, .08, .7, .6, .62)
    head_ = white(c, I, bx0 + .05, by0 + .03, .74, .6, .54, .42)
    face = I.poly([(bx0 + .12, by0 + .57, .8), (bx0 + .58, by0 + .57, .8), (bx0 + .58, by0 + .57, 1.1), (bx0 + .12, by0 + .57, 1.1)],
                  c["screen"])
    eyes = ""
    for ex in (.24, .46):
        ecx, ecy = I.p(bx0 + ex, by0 + .57, .95)
        eyes += f'<ellipse class="eye" cx="{n(ecx)}" cy="{n(ecy)}" rx="2" ry="2.8" fill="{c["acc"]}" style="transform-box:fill-box;transform-origin:center"/>'
    ant_b = I.p(bx0 + .35, by0 + .3, 1.16)
    ant_t = I.p(bx0 + .35, by0 + .3, 1.5)
    ant = (f'<line x1="{n(ant_b[0])}" y1="{n(ant_b[1])}" x2="{n(ant_t[0])}" y2="{n(ant_t[1])}" stroke="{c["faint"]}" stroke-width="1.6"/>'
           f'<circle cx="{n(ant_t[0])}" cy="{n(ant_t[1])}" r="2.6" fill="{c["acc"]}"/>'
           + pulse_ring(ant_t[0], ant_t[1], 3.5, c["acc"], "pr2"))
    anim.append(ring_css("pr2", ant_t[0], ant_t[1], 3, GAP, 0))
    anim.append(f".eye{{animation:eye 4.6s infinite}}@keyframes eye{{0%,90%,100%{{transform:scaleY(1)}}94%{{transform:scaleY(.12)}}}}")
    anim.append(".bob{animation:bob 4s cubic-bezier(.3,.7,.4,1) infinite}"
                "@keyframes bob{0%{transform:translate(0,0)}5%{transform:translate(0,-3px)}12%,100%{transform:translate(0,0)}}")
    out.append("".join(bob) + f'<g class="bob">{bot}{head_}{face}{eyes}{ant}</g>')

    # ---- run monitor (a flat display above the cell)
    hx, hy, hw, hh = 646, 22, 212, 92
    out.append(f'<rect x="{hx + .5}" y="{hy + .5}" width="{hw}" height="{hh}" rx="10" fill="{c["chip"]}" stroke="{c["chip_edge"]}"/>')
    out.append(f'<text class="mono soft" x="{hx + 14}" y="{hy + 22}" font-size="11.5">run monitor</text>')
    out.append(f'<text class="sans faint" x="{hx + hw - 12}" y="{hy + 22}" font-size="11" text-anchor="end">illustration</text>')
    xs = list(range(hx + 14, hx + hw - 12, 6))
    ys = []
    for i, x in enumerate(xs):
        base = hy + 62 - 10 * math.sin(i / 3.1) * .5 - 6 * math.sin(i / 1.7 + 1) * .4 - i * .32
        ys.append(base)
    pts = " ".join(f"{x},{n(y)}" for x, y in zip(xs, ys))
    plen = sum(math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) for i in range(len(xs) - 1))
    out.append(f'<line x1="{hx + 14}" y1="{hy + 70}" x2="{hx + hw - 14}" y2="{hy + 70}" stroke="{c["chip_edge"]}" stroke-dasharray="2 3"/>')
    out.append(f'<polyline class="trace" points="{pts}" stroke="{c["soft"]}" stroke-width="1.6" stroke-linejoin="round" '
               f'stroke-linecap="round" stroke-dasharray="{n(plen)}" stroke-dashoffset="0"/>')
    ex_, ey_ = xs[-1], ys[-1]
    out.append(f'<circle cx="{ex_}" cy="{n(ey_)}" r="3" fill="{c["acc"]}"/>' + pulse_ring(ex_, ey_, 4, c["acc"], "pr3"))
    anim.append(ring_css("pr3", ex_, ey_, 2.6, 2))
    anim.append(f".trace{{animation:trace 7s cubic-bezier(.4,0,.2,1) infinite}}"
                f"@keyframes trace{{0%{{stroke-dashoffset:{n(plen)};opacity:1}}55%{{stroke-dashoffset:0;opacity:1}}"
                f"88%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}")
    lg = [("waiting", c["wait_dot"]), ("running", c["acc"]), ("done", c["jd_top"])]
    lx0 = hx + 14
    for i, (lab, col) in enumerate(lg):
        out.append(f'<circle cx="{lx0 + 4}" cy="{hy + 82}" r="3.6" fill="{col}"/>'
                   f'<text class="mono soft" x="{lx0 + 12}" y="{hy + 86}" font-size="11">{lab}</text>')
        lx0 += 12 + len(lab) * 6.7 + 12

    # ---- words
    words = (f'<text class="sans ink" x="36" y="150" font-size="37" font-weight="700" letter-spacing="-.4">Mohammed Rahees P</text>'
             f'<text class="sans ink" x="37" y="186" font-size="20" font-weight="600">AI &amp; Automation Engineer</text>'
             f'<text class="sans soft" x="37" y="222" font-size="15.5">I build unattended UiPath and Python bots,</text>'
             f'<text class="sans soft" x="37" y="244" font-size="15.5">and LLM tools, that run around the clock.</text>'
             f'<rect x="36.5" y="272.5" width="236" height="36" rx="18" fill="{c["chip"]}" stroke="{c["chip_edge"]}"/>'
             f'<circle cx="57" cy="290.5" r="4.4" fill="{c["acc"]}"/>' + pulse_ring(57, 290.5, 5, c["acc"], "pr4") +
             f'<text class="sans ink" x="71" y="295.5" font-size="14" font-weight="600">AM Motors, Kerala, India</text>')
    anim.append(ring_css("pr4", 57, 290.5, 2.6, 2.4, -.8))
    anim.append(".rise{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}"
                "@keyframes rise{from{opacity:0;transform:translate(0,8px)}to{opacity:1;transform:translate(0,0)}}")

    s = head(W, H, "Mohammed Rahees P, AI and Automation Engineer",
             "Banner with the name and role. Illustration: a small robot puts jobs on a conveyor, a robot arm works on each "
             "job as it passes, and finished jobs drop into a bin. A run monitor and a status lamp show the work running.")
    s += f'<style>{"".join(css)}{motion("".join(anim))}</style>\n'
    s += f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{c["panel"]}" stroke="{c["edge"]}"/>\n'
    s += "\n".join(out) + "\n"
    s += f'<g class="rise">{words}</g>\n</svg>\n'
    return s


# ================================================================= proof tiles
def proof(c):
    W, H, TW = 880, 206, 280
    css = [base_css(c)]
    anim = []
    out = [f'<defs><linearGradient id="sh" x1="0" x2="1" y1="0" y2="0">'
           f'<stop offset="0" stop-color="{c["shine"]}" stop-opacity="0"/>'
           f'<stop offset=".5" stop-color="{c["shine"]}" stop-opacity="{c["shine_op"]}"/>'
           f'<stop offset="1" stop-color="{c["shine"]}" stop-opacity="0"/></linearGradient></defs>']
    tiles = [("50+", "bots in production", "UiPath and Python, unattended"),
             ("15+", "staff-equivalent of work", "an estimate, done by automation"),
             ("60%+", "faster on some processes", "others are fully automated")]
    for i, (num, lab, sub) in enumerate(tiles):
        x0 = i * 300
        out.append(f'<clipPath id="c{i}"><rect x="{x0 + 1}" y="1" width="{TW - 2}" height="{H - 2}" rx="12"/></clipPath>')
        out.append(f'<rect x="{x0 + .5}" y=".5" width="{TW - 1}" height="{H - 1}" rx="12" fill="{c["panel"]}" stroke="{c["edge"]}"/>')
        g = []
        if i == 0:                                   # a fleet of small bots, their lamps lighting in a wave
            I = Iso(x0 + 200, 16, 14)
            cubes = sorted([(gx, gy) for gx in range(3) for gy in range(3)], key=lambda q: q[0] + q[1])
            for gx, gy in cubes:
                X, Y = gx * 1.32, gy * 1.32
                g.append(white(c, I, X, Y, 0, .9, .9, .82))
                g.append(I.poly([(X + .16, Y + .9, .3), (X + .74, Y + .9, .3), (X + .74, Y + .9, .62), (X + .16, Y + .9, .62)],
                                c["screen"]))
                for ex in (.32, .58):
                    ecx, ecy = I.p(X + ex, Y + .9, .46)
                    g.append(f'<circle cx="{n(ecx)}" cy="{n(ecy)}" r="1.15" fill="{c["w_top"]}"/>')
                lx, ly = I.p(X + .45, Y + .45, .82)
                g.append(f'<ellipse class="wv" cx="{n(lx)}" cy="{n(ly)}" rx="2.6" ry="1.5" fill="{c["acc"] if (gx + gy) == 2 else c["faint"]}" '
                         f'style="animation-delay:{n((gx + gy) * .28)}s"/>')
            anim.append(f".wv{{animation:wv 4.8s ease-in-out infinite}}"
                        f"@keyframes wv{{0%,100%{{fill:{c['faint']}}}12%,26%{{fill:{c['acc']}}}40%{{fill:{c['faint']}}}}}")
        elif i == 1:                                 # fifteen plates of work stacking up
            I = Iso(x0 + 190, 40, 15.5)
            k = 0
            for sx in range(3):
                for j in range(5):
                    k += 1
                    plate = I.box(sx * 1.25, 0, j * .3, 1.0, 1.0, .2,
                                  c["k_top"] if (sx, j) == (2, 4) else c["w_top"],
                                  c["k_left"] if (sx, j) == (2, 4) else c["w_left"],
                                  c["k_right"] if (sx, j) == (2, 4) else c["w_right"],
                                  None if (sx, j) == (2, 4) else c["line"])
                    g.append(f'<g class="pl" style="animation-delay:{n(k * .14)}s">{plate}</g>')
            anim.append(".pl{animation:pl 9s cubic-bezier(.2,.7,.2,1) infinite}"
                        "@keyframes pl{0%{opacity:0;transform:translate(0,-9px)}6%{opacity:1;transform:translate(0,0)}"
                        "80%{opacity:1;transform:translate(0,0)}88%,100%{opacity:0;transform:translate(0,0)}}")
            lx, ly = I.p(2 * 1.25 + .5, .5, 4 * .3 + .2)
            g.append(f'<ellipse cx="{n(lx)}" cy="{n(ly)}" rx="3" ry="1.7" fill="{c["acc"]}"/>')
        else:                                        # a dial, past the 60 mark
            cx, cy, r = x0 + 214, 82, 44
            def arcp(f, rr=r):
                a = math.pi + f * math.pi
                return cx + rr * math.cos(a), cy + rr * math.sin(a)
            (sx_, sy_), (ex_, ey_) = arcp(0), arcp(1)
            g.append(f'<path d="M{n(sx_)},{n(sy_)} A{r},{r} 0 0 1 {n(ex_)},{n(ey_)}" stroke="{c["chip_edge"]}" stroke-width="7" stroke-linecap="round"/>')
            for t in range(11):
                (a1, b1), (a2, b2) = arcp(t / 10, r - 11), arcp(t / 10, r - (16 if t % 5 == 0 else 14))
                g.append(f'<line x1="{n(a1)}" y1="{n(b1)}" x2="{n(a2)}" y2="{n(b2)}" stroke="{c["faint"]}" stroke-width="{1.4 if t % 5 == 0 else 1}"/>')
            fval = .68
            mx, my = arcp(fval)
            alen = math.pi * r * fval
            g.append(f'<path class="arc" d="M{n(sx_)},{n(sy_)} A{r},{r} 0 0 1 {n(mx)},{n(my)}" stroke="{c["ink"]}" stroke-width="7" '
                     f'stroke-linecap="round" stroke-dasharray="{n(alen + 1)}" stroke-dashoffset="0"/>')
            ang = 180 + fval * 180
            g.append(f'<g class="ndl" style="transform:{rot(cx, cy, ang)}">'
                     f'<line x1="{cx}" y1="{cy}" x2="{cx + r - 20}" y2="{cy}" stroke="{c["ink"]}" stroke-width="2.4" stroke-linecap="round"/></g>'
                     f'<circle cx="{cx}" cy="{cy}" r="5" fill="{c["ink"]}"/><circle cx="{cx}" cy="{cy}" r="2" fill="{c["panel"]}"/>'
                     f'<circle cx="{n(mx)}" cy="{n(my)}" r="3.4" fill="{c["acc"]}"/>')
            g.append(pulse_ring(mx, my, 4.5, c["acc"], "pr5"))
            anim.append(ring_css("pr5", mx, my, 2.6, 2.4))
            anim.append(f".arc{{animation:arc 8s cubic-bezier(.3,.7,.2,1) infinite}}"
                        f"@keyframes arc{{0%{{stroke-dashoffset:{n(alen + 1)}}}22%,86%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:{n(alen + 1)}}}}}")
            anim.append(f".ndl{{animation:ndl 8s cubic-bezier(.3,.7,.2,1) infinite}}"
                        f"@keyframes ndl{{0%{{transform:{rot(cx, cy, 180)}}}22%{{transform:{rot(cx, cy, ang + 4)}}}"
                        f"28%,86%{{transform:{rot(cx, cy, ang)}}}100%{{transform:{rot(cx, cy, 180)}}}}}")
        out.append("".join(g))
        out.append(f'<g clip-path="url(#c{i})"><g transform="skewX(-18)"><rect class="shn" x="{x0 - 160}" y="-20" width="110" height="{H + 40}" '
                   f'fill="url(#sh)" style="animation-delay:{n(i * 1.1)}s"/></g></g>')
        out.append(f'<text class="sans ink" x="{x0 + 24}" y="138" font-size="50" font-weight="700" letter-spacing="-1">{escape(num)}</text>'
                   f'<text class="sans ink" x="{x0 + 24}" y="168" font-size="16.5" font-weight="600">{escape(lab)}</text>'
                   f'<text class="sans soft" x="{x0 + 24}" y="190" font-size="13.5">{escape(sub)}</text>')
    anim.append(".shn{animation:shn 9s ease-in-out infinite}"
                "@keyframes shn{0%{transform:translate(0,0)}22%,100%{transform:translate(520px,0)}}")
    s = head(W, H, "Three proof points",
             "50+ bots in production. Automations equal to the manual work of an estimated 15+ staff. Some processes 60% or more faster.")
    s += f'<style>{"".join(css)}{motion("".join(anim))}</style>\n'
    return s + "\n".join(out) + "\n</svg>\n"


# ================================================================= projects
PROJECTS = [
    ("rvm", "RVM: Robot VM Control Center", "Jul 2026 to now", "ongoing", "",
     ["Gives each UiPath, Python or batch robot its own Windows VM on one PC,", "with a live view of every robot. Runs fully on-premises."],
     "UiPath · Python · Batch · Windows VMs"),
    ("rchat", "RChat Studio: WhatsApp automation", "Aug 2026 to now", "ongoing", "",
     ["One command or one UiPath activity sends text, screenshots, PDFs or", "folders to a WhatsApp person or group. Has a chatbot for spreadsheet reports."],
     "WhatsApp automation · UiPath integration · Chatbot"),
    ("invoryx", "Invoryx: store and inventory system", "Aug 2026 to now", "ongoing", "",
     ["In-house system for AM Motors: desktop inventory app, web dashboard,", "WhatsApp approvals and a locally hosted AI assistant."],
     "Desktop app · Web dashboard · Local LLM assistant"),
    ("nexusai", "NexusAI: enterprise AI platform", "Jun 2026 to now", "in development", "",
     ["Internal AI platform for document insights, incentive lookups,", "auto-generated dashboards and voice AI campaigns."],
     "FastAPI · React · Python · Claude API · Docling"),
    ("citytracks", "City Tracks Dubai: lead management", "Oct 2026 to now", "ongoing", "for a Dubai business",
     ["Lead management and sales tracking: captures enquiries, auto-assigns leads", "and follows each customer from first enquiry to billed invoice."],
     "Lead management · Sales tracking"),
    ("autostream", "AutoStream: AI data science assistant", "Mar 2025 to Jun 2025", "completed", "",
     ["Upload a CSV for automatic EDA, AutoML model comparison and LLM-written", "insights. No-code, runs fully offline with a local LLM."],
     "Python · Streamlit · PyCaret · Mistral via Ollama · SHAP"),
]


def pedestal(c, I, w=4.2, d=3.2):
    return slab(c, I, 0, 0, 0, w, d, .32)


def glyph(c, key):
    """The small isometric scene on the left of a project card, and its animation rules."""
    g, anim = [], []
    if key == "rvm":                                 # one host, three VM screens, each with a robot face
        I = Iso(78, 44, 13)
        g.append(pedestal(c, I))
        g.append(white(c, I, .3, .4, .32, 1.3, 1.6, 1.9))
        for k in range(3):
            hx, hy = I.p(.3 + 1.3, .4 + .35 + k * .42, .32 + 1.45)
            g.append(f'<circle class="hl" cx="{n(hx - 1)}" cy="{n(hy)}" r="1.6" fill="{c["faint"]}" style="animation-delay:{k * .5}s"/>')
        anim.append(f".hl{{animation:hl 1.5s steps(1) infinite}}@keyframes hl{{0%{{fill:{c['acc']}}}34%,100%{{fill:{c['faint']}}}}}")
        for k in range(3):
            X = 2.0 + k * .78
            Y = .3 + k * .95
            g.append(I.box(X, Y, .32 + .9 - k * .15, .78, .1, .82, c["k_top"], c["screen"], c["k_right"]))
            fz = .32 + .9 - k * .15 + .41
            for ex in (.24, .54):
                ecx, ecy = I.p(X + ex, Y + .1, fz)
                g.append(f'<ellipse class="vmeye" cx="{n(ecx)}" cy="{n(ecy)}" rx="1.7" ry="2.3" fill="{c["acc"]}" '
                         f'style="transform-box:fill-box;transform-origin:center;animation-delay:{n(k * .9)}s"/>')
        anim.append(".vmeye{animation:vmeye 3.6s infinite}@keyframes vmeye{0%,88%,100%{transform:scaleY(1)}93%{transform:scaleY(.15)}}")
    elif key == "rchat":                             # a phone and chat bubbles that arrive one by one
        I = Iso(80, 48, 13)
        g.append(pedestal(c, I))
        g.append(white(c, I, 1.0, 1.4, .32, 1.6, .16, 2.6))
        sc = [(1.12, 1.56, .5), (2.48, 1.56, .5), (2.48, 1.56, 2.8), (1.12, 1.56, 2.8)]
        g.append(I.poly(sc, c["screen"]))
        bubbles = [(100, 14, 44, True, 0), (113, 34, 36, False, 1), (100, 54, 30, True, 2)]
        for bx, by, bw, out_, k in bubbles:
            col = c["ink"] if out_ else c["chip"]
            stroke = "" if out_ else f' stroke="{c["chip_edge"]}"'
            dots = "".join(f'<circle class="ty" cx="{bx + 9 + d * 6}" cy="{by + 7}" r="1.6" fill="{c["panel"] if out_ else c["soft"]}" '
                           f'style="animation-delay:{n(k * .9 + d * .15)}s"/>' for d in range(3)) if k == 2 else \
                f'<rect x="{bx + 7}" y="{by + 5.5}" width="{bw - 14}" height="3" rx="1.5" fill="{c["panel"] if out_ else c["line"]}"/>'
            g.append(f'<g class="bub" style="animation-delay:{n(k * .9)}s"><rect x="{bx}" y="{by}" width="{bw}" height="14" rx="7" fill="{col}"{stroke}/>{dots}</g>')
        anim.append(".bub{animation:bub 6s cubic-bezier(.2,.7,.2,1) infinite}"
                    "@keyframes bub{0%{opacity:0;transform:translate(0,6px)}8%,82%{opacity:1;transform:translate(0,0)}92%,100%{opacity:0;transform:translate(0,0)}}")
        anim.append(".ty{animation:ty 1s ease-in-out infinite}@keyframes ty{0%,100%{transform:translate(0,0)}40%{transform:translate(0,-2px)}}")
        cx, cy = I.p(1.8, 1.56, 2.95)
        g.append(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="2.2" fill="{c["acc"]}"/>')
    elif key == "invoryx":                           # a rack; a box slides onto the lower shelf
        I = Iso(80, 40, 13)
        g.append(pedestal(c, I))
        for (px, py) in ((.4, .5), (3.2, .5), (.4, 2.2), (3.2, 2.2)):
            if py == .5:
                g.append(mid(c, I, px, py, .32, .14, .14, 2.3))
        for z in (.75, 1.6, 2.45):
            g.append(mid(c, I, .4, .5, .32 + z - .1, 2.94, 1.84, .08))
        boxes = [(.6, .9, 1.05, .8, "w"), (1.55, .9, 1.05, .7, "k"), (.7, .9, 1.9, .9, "k"), (1.8, .9, 1.9, .7, "w"), (2.6, .9, 1.9, .5, "w")]
        for bx, by, bz, s_, kind in boxes:
            g.append(I.box(bx, by, bz, s_, s_, s_ * .75, c[kind + "_top"], c[kind + "_left"], c[kind + "_right"],
                           c["line"] if kind == "w" else None))
        for (px, py) in ((.4, 2.2), (3.2, 2.2)):
            g.append(mid(c, I, px, py, .32, .14, .14, 2.3))
        mv = I.box(2.45, .9, 1.05, .62, .62, .46, c["w_top"], c["w_left"], c["w_right"], c["line"])
        dx, dy = I.v(1.6)
        g.append(f'<g class="slide">{mv}</g>')
        anim.append(f".slide{{animation:slide 6s cubic-bezier(.3,.7,.2,1) infinite}}"
                    f"@keyframes slide{{0%{{opacity:0;transform:translate({n(dx)}px,{n(dy)}px)}}10%{{opacity:1}}"
                    f"30%,85%{{opacity:1;transform:translate(0,0)}}95%,100%{{opacity:0;transform:translate(0,0)}}}}")
        lx, ly = I.p(3.34, 2.2, 2.4)
        g.append(f'<circle cx="{n(lx)}" cy="{n(ly)}" r="2.2" fill="{c["acc"]}"/>' + pulse_ring(lx, ly, 3, c["acc"], "pri"))
        anim.append(ring_css("pri", lx, ly, 2.6, 2.2))
    elif key == "nexusai":                           # a core with nodes in orbit
        I = Iso(80, 46, 13)
        g.append(pedestal(c, I))
        ocx, ocy = I.p(2.1, 1.6, 1.55)
        orbit = f'<ellipse cx="{n(ocx)}" cy="{n(ocy)}" rx="44" ry="25" stroke="{c["line"] if c is THEMES["light"] else c["k_top"]}" stroke-width="1.2" stroke-dasharray="3 4"/>'
        nodes = "".join(f'<circle cx="{n(44 * math.cos(a))}" cy="{n(44 * math.sin(a))}" r="{r}" fill="{col}"/>'
                        for a, r, col in ((0, 4.6, c["ink"]), (2.1, 3.6, c["soft"]), (4.2, 4, c["acc"])))
        ring = f'<g transform="translate({n(ocx)},{n(ocy)}) scale(1,.57)"><g class="orb">{nodes}</g></g>'
        g.append(f'<clipPath id="behind"><rect x="0" y="0" width="172" height="{n(ocy)}"/></clipPath>'
                 f'<clipPath id="infront"><rect x="0" y="{n(ocy)}" width="172" height="168"/></clipPath>')
        g.append(orbit)
        g.append(f'<g clip-path="url(#behind)">{ring}</g>')
        g.append(f'<g class="core">{I.box(1.55, 1.05, .9, 1.1, 1.1, 1.1, c["k_top"], c["k_left"], c["k_right"])}'
                 f'{I.box(1.82, 1.32, 2.0, .56, .56, .22, c["w_top"], c["w_left"], c["w_right"], c["line"])}</g>')
        g.append(f'<g clip-path="url(#infront)">{ring}</g>')
        tcx, tcy = I.p(2.1, 1.6, 2.22)
        g.append(f'<circle cx="{n(tcx)}" cy="{n(tcy)}" r="2.4" fill="{c["acc"]}"/>' + pulse_ring(tcx, tcy, 3.4, c["acc"], "prn"))
        anim.append(ring_css("prn", tcx, tcy, 2.8, 2.6))
        anim.append(".orb{animation:orb 12s linear infinite}@keyframes orb{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}")
        anim.append(".core{animation:core 5s ease-in-out infinite}@keyframes core{0%,100%{transform:translate(0,0)}50%{transform:translate(0,-3px)}}")
    elif key == "citytracks":                        # a map tile with a route and a pin
        I = Iso(80, 42, 13)
        g.append(slab(c, I, 0, 0, 0, 4.4, 3.4, .3))
        road = [(.3, 2.6, .3), (1.6, 2.6, .3), (1.6, 1.1, .3), (3.4, 1.1, .3), (3.4, .4, .3)]
        rp = I.pts(road)
        g.append(f'<polyline points="{rp}" stroke="{c["line"] if c is THEMES["light"] else c["k_top"]}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')
        rlen = sum(math.dist(I.p(*road[i]), I.p(*road[i + 1])) for i in range(len(road) - 1))
        g.append(f'<polyline class="route" points="{rp}" stroke="{c["ink"]}" stroke-width="1.8" stroke-linejoin="round" '
                 f'stroke-linecap="round" stroke-dasharray="{n(rlen)}" stroke-dashoffset="0"/>')
        anim.append(f".route{{animation:route 6s cubic-bezier(.4,0,.2,1) infinite}}"
                    f"@keyframes route{{0%{{stroke-dashoffset:{n(rlen)}}}50%,85%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:{n(-rlen)}}}}}")
        for bx, by, h in ((2.2, 1.6, .9), (2.9, 1.6, .6), (.5, .4, .7), (2.3, 2.3, .5)):
            g.append(white(c, I, bx, by, .3, .55, .55, h))
        px, py = I.p(3.4, .4, .3)
        cx, cy, rx, ry = I.disc(3.4, .4, .3, .32)
        g.append(f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(rx)}" ry="{n(ry)}" fill="{c["acc"]}" opacity=".35"/>')
        g.append(pulse_ring(cx, cy, rx, c["acc"], "prc", ry))
        anim.append(ring_css("prc", cx, cy, 2.4, 2.2))
        pin = (f'<path d="M{n(px)},{n(py - 2)} C{n(px - 3)},{n(py - 10)} {n(px - 9)},{n(py - 14)} {n(px - 9)},{n(py - 21)} '
               f'A9,9 0 1 1 {n(px + 9)},{n(py - 21)} C{n(px + 9)},{n(py - 14)} {n(px + 3)},{n(py - 10)} {n(px)},{n(py - 2)} Z" fill="{c["ink"]}"/>'
               f'<circle cx="{n(px)}" cy="{n(py - 21)}" r="3.4" fill="{c["panel"]}"/>')
        g.append(f'<g class="pin">{pin}</g>')
        anim.append(".pin{animation:pin 2.2s cubic-bezier(.3,.7,.4,1) infinite}"
                    "@keyframes pin{0%,100%{transform:translate(0,0)}45%{transform:translate(0,-4px)}}")
    elif key == "autostream":                        # bars of a model comparison and a trend line
        I = Iso(80, 42, 13)
        g.append(pedestal(c, I))
        hs = [.8, 1.35, 1.1, 1.95]
        tops = []
        for k, h in enumerate(hs):
            X = .45 + k * .9
            dark = k == 3
            g.append(f'<g class="bar" style="animation-delay:{n(k * .18)}s">'
                     + I.box(X, 1.2, .32, .62, .62, h, c["k_top" if dark else "w_top"], c["k_left" if dark else "w_left"],
                             c["k_right" if dark else "w_right"], None if dark else c["line"]) + '</g>')
            tops.append(I.p(X + .31, 1.51, .32 + h + .25))
        tp = " ".join(f"{n(a)},{n(b)}" for a, b in tops)
        tl = sum(math.dist(tops[i], tops[i + 1]) for i in range(len(tops) - 1))
        g.append(f'<polyline class="trend" points="{tp}" stroke="{c["soft"]}" stroke-width="1.4" stroke-dasharray="{n(tl)}" stroke-dashoffset="0"/>')
        ex, ey = tops[-1]
        g.append(f'<circle cx="{n(ex)}" cy="{n(ey)}" r="2.6" fill="{c["ink"]}"/>')
        anim.append(".bar{animation:bar 7s cubic-bezier(.2,.7,.2,1) infinite}"
                    "@keyframes bar{0%{opacity:0;transform:translate(0,6px)}10%,88%{opacity:1;transform:translate(0,0)}96%,100%{opacity:0;transform:translate(0,0)}}")
        anim.append(f".trend{{animation:trend 7s ease-out infinite}}"
                    f"@keyframes trend{{0%,14%{{stroke-dashoffset:{n(tl)}}}40%,88%{{stroke-dashoffset:0}}96%,100%{{stroke-dashoffset:{n(tl)}}}}}")
    return "".join(g), "".join(anim)


def status_chip(c, x_right, y, label, live):
    w = len(label) * 7.3 + (34 if live or label == "completed" else 22)
    x = x_right - w
    s = f'<rect x="{n(x + .5)}" y="{y + .5}" width="{n(w - 1)}" height="23" rx="11.5" fill="{c["chip"]}" stroke="{c["chip_edge"]}"/>'
    if live:
        s += (f'<circle cx="{n(x + 13)}" cy="{y + 12}" r="3.6" fill="{c["acc"]}"/>'
              + pulse_ring(x + 13, y + 12, 4, c["acc"], "prs"))
        tx = x + 23
    elif label == "completed":
        s += f'<path d="M{n(x + 9)},{y + 12} l3,3 l6,-6.5" stroke="{c["soft"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        tx = x + 23
    else:
        tx = x + 11
    s += f'<text class="sans soft" x="{n(tx)}" y="{y + 16}" font-size="12.5" font-weight="600">{escape(label)}</text>'
    return s, x


def project(c, p):
    key, name, dates, status, tag, desc, tech = p
    W, H = 880, 168
    art, anim = glyph(c, key)
    live = status in ("ongoing", "in development")
    chips, x = status_chip(c, 852, 50, status, live)
    if tag:
        t2, _ = status_chip(c, x - 8, 50, tag, False)
        chips += t2
    css = base_css(c)
    rules = anim
    if live:
        w = len(status) * 7.3 + 34
        cx, cy = 852 - w + 13, 62
        rules += ring_css("prs", cx, cy, 2.1, 2.4)
    rules += ".card{animation:rise .7s cubic-bezier(.2,.7,.2,1) both}@keyframes rise{from{opacity:0;transform:translate(-6px,0)}to{opacity:1;transform:translate(0,0)}}"
    s = head(W, H, name, " ".join(desc) + " " + tech + ". Status: " + status + (". " + tag if tag else "") + ".")
    s += f'<style>{css}{motion(rules)}</style>\n<g class="card">'
    s += f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{c["panel"]}" stroke="{c["edge"]}"/>'
    s += f'<g transform="translate(88 86) scale(1.55) translate(-85 -60)">{art}</g>'
    s += f'<line x1="172" y1="24" x2="172" y2="{H - 24}" stroke="{c["edge"]}"/>'
    s += f'<text class="sans ink" x="194" y="42" font-size="21" font-weight="700">{escape(name)}</text>'
    s += f'<text class="mono faint" x="852" y="38" font-size="12.5" text-anchor="end">{escape(dates)}</text>'
    s += chips
    s += (f'<text class="sans soft" x="194" y="94" font-size="15.5">{escape(desc[0])}</text>'
          f'<text class="sans soft" x="194" y="116" font-size="15.5">{escape(desc[1])}</text>'
          f'<text class="mono ink" x="194" y="146" font-size="13">{escape(tech)}</text>')
    return s + '</g></svg>\n'


# ================================================================= tools
TOOLS = [
    ("Automation", ["UiPath Studio", "REFramework", "Orchestrator", "Power Automate", "n8n", "Selenium", "Playwright", "VBA"]),
    ("AI and LLMs", ["Claude API", "Gemini API", "OpenAI", "OpenRouter", "Mistral", "Ollama", "LangChain", "RAG", "Docling"]),
    ("Code", ["Python", "FastAPI", "SQL", "JavaScript", "React", "Flask", "Streamlit", "REST APIs"]),
    ("Data and cloud", ["Docker", "AWS", "Snowflake", "Render", "MySQL", "Power BI", "Tableau", "Git"]),
]


def tools(c):
    W = 880
    anim = [f".led{{animation:led 7s ease-in-out infinite}}"
            f"@keyframes led{{0%,100%{{fill:{c['line'] if c is THEMES['light'] else c['k_top']}}}5%,11%{{fill:{c['acc']}}}20%{{fill:{c['line'] if c is THEMES['light'] else c['k_top']}}}}}",
            f".pill{{animation:pill 7s ease-in-out infinite}}"
            f"@keyframes pill{{0%,100%{{stroke:{c['chip_edge']}}}5%,11%{{stroke:{c['soft']}}}20%{{stroke:{c['chip_edge']}}}}}"]
    body, y, k = [], 22, 0
    off = c["line"] if c is THEMES["light"] else c["k_top"]
    for i, (grp, items) in enumerate(TOOLS):
        body.append(f'<text class="sans ink" x="28" y="{y + 20.5}" font-size="15.5" font-weight="700">{escape(grp)}</text>')
        x0, x, yy = 214, 214, y
        for it in items:
            w = round(len(it) * 8.3 + 40)
            if x + w > W - 24:
                x, yy = x0, yy + 40
            d = n(k * .1)
            body.append(f'<rect class="pill" x="{x + .5}" y="{yy + .5}" width="{w - 1}" height="30" rx="15" fill="{c["chip"]}" '
                        f'stroke="{c["chip_edge"]}" style="animation-delay:{d}s"/>'
                        f'<circle class="led" cx="{x + 15}" cy="{yy + 15.5}" r="3.4" fill="{off}" style="animation-delay:{d}s"/>'
                        f'<text class="sans ink" x="{x + 26}" y="{yy + 20.5}" font-size="14.5">{escape(it)}</text>')
            x += w + 8
            k += 1
        y = yy + 30 + 22
    H = y + 2
    s = head(W, H, "Tools", "Tools: " + "; ".join(f"{g}: {', '.join(i)}" for g, i in TOOLS))
    s += f'<style>{base_css(c)}{motion("".join(anim))}</style>\n'
    s += f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{c["panel"]}" stroke="{c["edge"]}"/>\n'
    return s + "\n".join(body) + "\n</svg>\n"


def main():
    os.makedirs(OUT, exist_ok=True)
    written = 0
    for mode, c in THEMES.items():
        files = {f"banner-{mode}.svg": banner(c), f"proof-{mode}.svg": proof(c), f"tools-{mode}.svg": tools(c)}
        for p in PROJECTS:
            files[f"project-{p[0]}-{mode}.svg"] = project(c, p)
        for name, text in files.items():
            with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            written += 1
    print("wrote", written, "images")
    import build                     # same folder: give the README's image addresses the new versions
    if build.stamp_readme():
        print("image addresses in README.md updated")


if __name__ == "__main__":
    sys.exit(main())
