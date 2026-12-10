#!/usr/bin/env python3
"""Builds the "GitHub activity" card (assets/activity-dark.svg and -light.svg).

Standard library only. Run daily by .github/workflows/update-profile.yml.

  python build.py                      # real numbers for GITHUB_USER (default Raheesp)
  python build.py --out DIR            # write somewhere else (for tests)
  python build.py --sample-calendar    # fake contribution days, layout test only

What it reads (all public data):
  REST   /users/{user}, /users/{user}/repos, (no token needed; language shares count each repository's main language)
  GraphQL contributionsCollection (needs a token; GITHUB_TOKEN from the environment)

Rules: never crash, never write a broken file. If the network fails, the old
numbers saved in assets/activity.json are used; if there are none, the existing
images are left untouched. A missing contribution calendar means the card is
drawn without that part. The token is never printed or written.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import urllib.request
from xml.dom import minidom
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
SANS = "-apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, 'Cascadia Code', Consolas, 'SF Mono', Menlo, monospace"

# Neutral palette shared with make_static.py; `acc` (GitHub green) is the only colour, for the live pulse.
THEMES = {
    "dark": dict(panel="#151B23", edge="#30363D", ink="#F0F6FC", soft="#9198A1", teal="#F0F6FC", bar="#9198A1",
                 track="#262D36", acc="#3FB950", heat=["#1F2630", "#353D48", "#59626E", "#8B949E", "#E6EDF3"]),
    "light": dict(panel="#F6F8FA", edge="#D1D9E0", ink="#1F2328", soft="#59636E", teal="#1F2328", bar="#59636E",
                  track="#E1E6EB", acc="#1F883D", heat=["#EBEEF1", "#D1D9E0", "#AEB7C1", "#6E7781", "#1F2328"]),
}


# ------------------------------------------------------------------ network
def http_json(url, token=None, data=None):
    if os.environ.get("JR_FORCE_FAIL"):          # test switch: simulate a dead network
        raise OSError("forced failure")
    headers = {"User-Agent": "profile-readme-card", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if data is not None:
        data = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_rest(user, token):
    info = http_json(f"https://api.github.com/users/{user}", token)
    repos, page = [], 1
    while True:
        chunk = http_json(f"https://api.github.com/users/{user}/repos?per_page=100&page={page}", token)
        repos += chunk
        if len(chunk) < 100:
            break
        page += 1
    own = [r for r in repos if not r.get("fork")]
    langs = {}                                   # main language of each non-fork repository
    for r in own:
        if r.get("language"):
            langs[r["language"]] = langs.get(r["language"], 0) + 1
    return {
        "repos": info.get("public_repos", len(repos)),
        "followers": info.get("followers"),
        "since": (info.get("created_at") or "")[:4],
        "langs": sorted(langs.items(), key=lambda kv: -kv[1])[:5],
        "langs_by_count": True,
    }


def fetch_calendar(user, token):
    if not token:
        return None
    q = ("query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{"
         "totalContributions weeks{contributionDays{contributionCount}}}}}}")
    d = http_json("https://api.github.com/graphql", token, {"query": q, "variables": {"l": user}})
    cal = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return {"total": cal["totalContributions"],
            "weeks": [[day["contributionCount"] for day in w["contributionDays"]] for w in cal["weeks"]]}


def sample_calendar():
    import random
    rnd = random.Random(7)
    weeks = [[0 if rnd.random() < .45 else rnd.randint(1, 9) for _ in range(7)] for _ in range(53)]
    return {"total": sum(map(sum, weeks)), "weeks": weeks}


# ------------------------------------------------------------------ drawing
def level(n, top):
    if n <= 0:
        return 0
    return min(4, 1 + int(3.99 * n / max(top, 1)))


def card(d, c):
    cal = d.get("calendar")
    W = 880
    H = 470 if cal else 318
    css = f""".sans{{font-family:{SANS}}}.mono{{font-family:{MONO}}}
.ink{{fill:{c['ink']}}}.soft{{fill:{c['soft']}}}.teal{{fill:{c['teal']}}}
.bar{{transform-box:fill-box;transform-origin:left}}
@media (prefers-reduced-motion: no-preference){{
 .pr{{animation:pr 2.4s cubic-bezier(.2,.6,.3,1) infinite}}
 @keyframes pr{{0%{{transform:scale(1);opacity:.75}}100%{{transform:scale(3);opacity:0}}}}
 .bar{{animation:grow 1.1s cubic-bezier(.2,.7,.2,1) both}}
 @keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
 .cell{{animation:pop .5s ease-out both}}
 @keyframes pop{{from{{opacity:0}}to{{opacity:1}}}}
 .num{{animation:rise .8s ease-out both}}
 @keyframes rise{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
}}"""
    desc = f"{d['repos']} public repositories"
    if cal:
        desc += f", {cal['total']} contributions in the last year"
    if d.get("langs"):
        desc += ". Top languages: " + ", ".join(k for k, _ in d["langs"])
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">',
           f'<title id="t">GitHub activity</title><desc id="d">{escape(desc)}</desc><style>{css}</style>',
           f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="{c["panel"]}" stroke="{c["edge"]}"/>',
           f'<text class="sans ink" x="28" y="42" font-size="20" font-weight="700">GitHub activity</text>',
           f'<text class="mono soft" x="852" y="42" font-size="12.5" text-anchor="end">updated {escape(d["updated"])}</text>',
           f'<circle cx="{W - 196}" cy="38" r="3.8" fill="{c["acc"]}"/>'
           f'<circle class="pr" cx="{W - 196}" cy="38" r="3.8" fill="none" stroke="{c["acc"]}" stroke-width="1.2" opacity="0" '
           f'style="transform-box:fill-box;transform-origin:center"/>']
    stats = [(str(d["repos"]), "public repositories")]
    if cal:
        stats.append((f'{cal["total"]:,}', "contributions, last year"))
    if d.get("since"):
        stats.append((d["since"], "on GitHub since"))
    for i, (n, lab) in enumerate(stats):
        x = 28 + i * 280
        out.append(f'<g class="num" style="animation-delay:{i*.12:.2f}s"><text class="sans teal" x="{x}" y="96" font-size="38" font-weight="700">{escape(n)}</text>'
                   f'<text class="sans soft" x="{x}" y="120" font-size="15">{escape(lab)}</text></g>')
    y = 146
    if cal:
        top = max([n for w in cal["weeks"] for n in w] + [1])
        weeks = cal["weeks"][-53:]
        for wi, w in enumerate(weeks):
            cells = "".join(f'<rect x="{28 + wi*15}" y="{y + di*15}" width="12" height="12" rx="2.5" fill="{c["heat"][level(n, top)]}"/>'
                            for di, n in enumerate(w))
            out.append(f'<g class="cell" style="animation-delay:{wi*0.02:.2f}s">{cells}</g>')
        y += 7 * 15 + 22
        out.append(f'<text class="sans soft" x="28" y="{y}" font-size="13.5">Each square is one day over the last 12 months. A stronger square means more contributions.</text>')
        y += 38
    else:
        y += 14
    out.append(f'<text class="sans ink" x="28" y="{y}" font-size="16" font-weight="700">Languages in public repositories</text>')
    unit = "by number of repositories" if d.get("langs_by_count") else "by code size"
    out.append(f'<text class="sans soft" x="852" y="{y}" font-size="13.5" text-anchor="end">{unit}, forks not counted</text>')
    y += 16
    langs = d.get("langs") or []
    total = sum(v for _, v in langs) or 1
    for i, (name, v) in enumerate(langs):
        yy = y + i * 30
        pct = 100.0 * v / total
        w = max(4, round(pct / 100 * 560))
        ptxt = '&lt;1' if pct < 0.5 else format(pct, '.0f')
        out.append(f'<text class="sans ink" x="28" y="{yy+16}" font-size="14.5">{escape(name)}</text>'
                   f'<rect x="190" y="{yy+4}" width="560" height="14" rx="7" fill="{c["track"]}"/>'
                   f'<rect class="bar" x="190" y="{yy+4}" width="{w}" height="14" rx="7" fill="{c["bar"]}" style="animation-delay:{i*.12:.2f}s"/>'
                   f'<text class="mono soft" x="852" y="{yy+16}" font-size="13.5" text-anchor="end">{ptxt}%</text>')
    if not langs:
        out.append(f'<text class="sans soft" x="28" y="{y+18}" font-size="14.5">No language data available yet.</text>')
    out.append("</svg>\n")
    return "\n".join(out)


def valid_svg(text):
    try:
        minidom.parseString(text.encode("utf-8"))
    except Exception:
        return False
    low = text.lower()
    return "<script" not in low and "http://" not in low.replace("http://www.w3.org/2000/svg", "") and "url(http" not in low


# ------------------------------------------------------------------ image addresses
IMG_REF = re.compile(r'((?:src|srcset)=")(assets/[\w.-]+\.svg)(?:\?v=[0-9a-f]+)?"')


def stamp_readme(root=HERE):
    """Give every image in README.md an address that changes when the image changes
    (assets/x.svg?v=<hash of the file>). The file names stay the same, so without this a browser,
    the GitHub app or GitHub's image proxy can keep showing an old copy. Line endings are ignored
    in the hash, so a Windows checkout and the GitHub Action agree. Returns True if README changed."""
    path = os.path.join(root, "README.md")
    try:
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
    except OSError:
        return False

    def repl(m):
        target = os.path.join(root, m.group(2))
        if not os.path.isfile(target):
            return m.group(0)
        with open(target, "rb") as f:
            digest = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()[:8]
        return '%s%s?v=%s"' % (m.group(1), m.group(2), digest)

    new = IMG_REF.sub(repl, text)
    if new == text:
        return False
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(new)
    os.replace(tmp, path)
    return True


# ------------------------------------------------------------------ main
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "assets"))
    ap.add_argument("--user", default=os.environ.get("GITHUB_USER", "Raheesp"))
    ap.add_argument("--sample-calendar", action="store_true")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    data_file = os.path.join(a.out, "activity.json")
    try:
        with open(data_file, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = {}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

    try:
        data.update(fetch_rest(a.user, token))
        print("REST numbers: ok")
    except Exception as e:
        print("REST numbers failed (%s); using saved numbers" % type(e).__name__)
    try:
        cal = sample_calendar() if a.sample_calendar else fetch_calendar(a.user, token)
        if cal:
            data["calendar"] = cal
            print("contribution calendar: ok")
        else:
            print("contribution calendar: skipped (no token)")
    except Exception as e:
        print("contribution calendar failed (%s); using saved calendar if any" % type(e).__name__)
    if "repos" not in data:
        print("nothing to draw yet; existing images left untouched")
        return 0
    data["updated"] = datetime.date.today().isoformat()

    outputs = {}
    for mode, c in THEMES.items():
        svg = card(data, c)
        if not valid_svg(svg):
            print("generated SVG failed validation; nothing written")
            return 0
        outputs[f"activity-{mode}.svg"] = svg
    changed = False
    for name, svg in outputs.items():
        path = os.path.join(a.out, name)
        old = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                old = f.read()
        # the date alone must not cause a commit every day
        strip = lambda t: re.sub(r'updated \d{4}-\d{2}-\d{2}', '', t) if t else t
        if strip(old) != strip(svg):
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8", newline="\n") as f:
                f.write(svg)
            os.replace(tmp, path)
            changed = True
    if changed:
        with open(data_file, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=1)
    if stamp_readme():
        changed = True
        print("image addresses in README.md updated")
    print("changed" if changed else "no change")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:                      # last line of defence: never fail the workflow
        print("build.py stopped without writing: %s" % type(e).__name__)
        sys.exit(0)
