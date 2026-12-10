#!/usr/bin/env python3
"""Writes the hand-designed, fixed SVG images (banner, proof tiles, project
cards, tools strip) in a dark and a light version into assets/.

Run once by hand after you edit the wording here:  python make_static.py
The daily Action does NOT run this file; it only runs build.py (activity card).
Standard library only.
"""
import os
import sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets")

SANS = "-apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, 'Cascadia Code', Consolas, 'SF Mono', Menlo, monospace"

THEMES = {
    "dark": dict(panel="#0F1A19", edge="#22403B", ink="#E6EDF3", soft="#A3B8B3",
                 teal="#3CC6A6", amber="#F0B35A", amber_ink="#F0B35A", green="#4CD27A",
                 chip="#162826", chip_edge="#2A4A44", track="#22403B"),
    "light": dict(panel="#F3F8F7", edge="#C5DCD7", ink="#12302B", soft="#44625C",
                  teal="#0B6B5B", amber="#C98A1B", amber_ink="#845600", green="#1A7F37",
                  chip="#FFFFFF", chip_edge="#BCD5D0", track="#D5E6E2"),
}


def head(w, h, title, desc):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">\n'
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>\n')


def base_css(c):
    return f""".sans{{font-family:{SANS}}}.mono{{font-family:{MONO}}}
.ink{{fill:{c['ink']}}}.soft{{fill:{c['soft']}}}.teal{{fill:{c['teal']}}}
.amberT{{fill:{c['amber_ink']}}}"""


# ---------------------------------------------------------------- banner
def banner(c):
    css = base_css(c) + f"""
.chip rect.b{{fill:{c['chip']};stroke:{c['chip_edge']}}}
.chip text{{font-family:{MONO};font-size:12px;fill:{c['ink']}}}
.col{{font-family:{MONO};font-size:11px;letter-spacing:1.5px;fill:{c['soft']}}}
.pulse{{fill:{c['green']}}}
@media (prefers-reduced-motion: no-preference){{
 .chip{{animation:mv 14s linear infinite both}}
 .chip .dot{{animation:dc 14s linear infinite both}}
 .bar{{transform-box:fill-box;transform-origin:left}}
 .chip .bar{{animation:pg 14s linear infinite both;transform-box:fill-box;transform-origin:left}}
 .c2,.c2 .dot,.c2 .bar{{animation-delay:-3.5s}}
 .c3,.c3 .dot,.c3 .bar{{animation-delay:-7s}}
 .c4,.c4 .dot,.c4 .bar{{animation-delay:-10.5s}}
 @keyframes mv{{0%{{transform:translateX(0);opacity:0}}4%{{transform:translateX(0);opacity:1}}
  20%{{transform:translateX(0)}}30%{{transform:translateX(124px)}}60%{{transform:translateX(124px)}}
  70%{{transform:translateX(248px)}}92%{{transform:translateX(248px);opacity:1}}
  98%{{transform:translateX(248px);opacity:0}}100%{{transform:translateX(0);opacity:0}}}}
 @keyframes dc{{0%,28%{{fill:{c['amber']}}}34%,62%{{fill:{c['teal']}}}70%,100%{{fill:{c['green']}}}}}
 @keyframes pg{{0%,30%{{transform:scaleX(0);fill:{c['teal']}}}60%,66%{{transform:scaleX(1);fill:{c['teal']}}}70%,100%{{transform:scaleX(1);fill:{c['green']}}}}}
 .lamp{{animation:lamp 3.2s ease-in-out infinite}}
 .l2{{animation-delay:-1s}}.l3{{animation-delay:-2s}}
 @keyframes lamp{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
 .sweep{{animation:sw 5s ease-in-out infinite}}
 @keyframes sw{{0%{{transform:translateX(0)}}100%{{transform:translateX(300px)}}}}
 .rise{{animation:rise .9s ease-out both}}
 @keyframes rise{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
 .caret{{animation:blink 1.4s steps(1) infinite}}
 @keyframes blink{{50%{{opacity:0}}}}
}}"""
    # chips: static (reduced motion) state is the transform attribute
    def chip(cls, label, x, y, state):
        dot = {"q": c["amber"], "r": c["teal"], "d": c["green"]}[state]
        scale = {"q": 0, "r": .55, "d": 1}[state]
        barc = c["green"] if state == "d" else c["teal"]
        bar = (f'<rect x="12" y="21" width="88" height="3" rx="1.5" fill="{c["track"]}"/>'
               f'<rect class="bar" x="12" y="21" width="88" height="3" rx="1.5" fill="{barc}" style="transform:scaleX({scale})"/>')
        return (f'<g transform="translate(14,{y})"><g class="chip {cls}" style="transform:translateX({x-14}px)">'
                f'<rect class="b" width="112" height="30" rx="7" stroke-width="1"/>'
                f'<circle class="dot" cx="14" cy="12" r="4.5" fill="{dot}"/>'
                f'<text x="26" y="16">{label}</text>'
                f'{bar}</g></g>')
    chips = (chip("c1", "data-pull", 14, 84, "q") +
             chip("c2", "report-gen", 138, 117, "r") +
             chip("c3", "mail-out", 262, 150, "d") +
             chip("c4", "file-sync", 262, 183, "d"))
    # chips live inside the board group translated to (490,30)
    s = head(880, 300, "Mohammed Rahees P, AI and Automation Engineer",
             "Banner with the name and role, and an illustrative run board where jobs move from Queue to Running to Done.")
    s += f'<style>{css}</style>\n'
    s += f'<rect x="0.5" y="0.5" width="879" height="299" rx="14" fill="{c["panel"]}" stroke="{c["edge"]}"/>\n'
    s += '<g class="rise">'
    s += f'<text class="sans ink" x="36" y="96" font-size="38" font-weight="700">Mohammed Rahees P</text>'
    s += f'<text class="sans teal" x="36" y="134" font-size="22" font-weight="600">AI &amp; Automation Engineer</text>'
    s += f'<text class="sans soft" x="36" y="172" font-size="16">I build unattended UiPath and Python bots,</text>'
    s += f'<text class="sans soft" x="36" y="194" font-size="16">and LLM tools, that run around the clock.</text>'
    s += '</g>\n'
    s += (f'<rect x="36" y="226" width="300" height="40" rx="20" fill="{c["chip"]}" stroke="{c["chip_edge"]}"/>'
          f'<circle class="lamp" cx="58" cy="246" r="5" fill="{c["green"]}"/>'
          f'<text class="sans ink" x="73" y="251" font-size="14.5" font-weight="600">AM Motors, Kerala, India</text>\n')
    # board
    s += f'<g transform="translate(466,28)">'
    s += f'<rect width="390" height="248" rx="10" fill="{c["panel"]}" stroke="{c["edge"]}"/>'
    s += (f'<rect x="1" y="1" width="388" height="30" rx="9" fill="{c["chip"]}"/>'
          f'<text class="mono soft" x="14" y="21" font-size="12">run board</text>'
          f'<text class="mono soft" x="85" y="21" font-size="11" opacity=".8">(illustration)</text>'
          f'<circle class="lamp" cx="334" cy="16" r="4.5" fill="{c["amber"]}"/>'
          f'<circle class="lamp l2" cx="352" cy="16" r="4.5" fill="{c["teal"]}"/>'
          f'<circle class="lamp l3" cx="370" cy="16" r="4.5" fill="{c["green"]}"/>')
    for i, (name, col) in enumerate((("QUEUE", c["amber"]), ("RUNNING", c["teal"]), ("DONE", c["green"]))):
        x = 14 + i * 124
        s += (f'<text class="col" x="{x}" y="64">{name}</text>'
              f'<rect x="{x}" y="72" width="112" height="2" rx="1" fill="{col}" opacity=".7"/>')
    s += f'<g transform="translate(0,0)">{chips}</g>'
    # throughput sweep
    s += (f'<rect x="14" y="224" width="362" height="4" rx="2" fill="{c["track"]}"/>'
          f'<svg x="14" y="224" width="362" height="4" viewBox="0 0 362 4"><g class="sweep">'
          f'<rect x="0" y="0" width="62" height="4" rx="2" fill="{c["teal"]}"/></g></svg>'
          f'<text class="mono soft" x="14" y="242" font-size="11">unattended runs, queue to done</text>')
    s += '</g>\n</svg>\n'
    return s


# ---------------------------------------------------------------- proof
def proof(c):
    css = base_css(c) + f"""
@media (prefers-reduced-motion: no-preference){{
 .tile{{animation:rise .8s ease-out both}}.t2{{animation-delay:.15s}}.t3{{animation-delay:.3s}}
 @keyframes rise{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
 .ln{{stroke-dasharray:240;animation:draw 1.4s ease-out .4s both}}
 @keyframes draw{{from{{stroke-dashoffset:240}}to{{stroke-dashoffset:0}}}}
 .lamp{{animation:lamp 3.2s ease-in-out infinite}}
 @keyframes lamp{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
}}"""
    tiles = [("50+", "bots in production", "UiPath and Python, unattended"),
             ("15+", "staff-equivalent of work", "an estimate, done by automation"),
             ("60%+", "faster on some processes", "others are fully automated")]
    s = head(880, 170, "Three proof points",
             "50+ bots in production. Automations equal to the manual work of an estimated 15+ staff. Some processes 60% or more faster.")
    s += f'<style>{css}</style>\n'
    for i, (num, lab, sub) in enumerate(tiles):
        x = i * 300
        s += (f'<g class="tile t{i+1}" transform="translate({x},0)">'
              f'<rect x="0.5" y="0.5" width="279" height="169" rx="12" fill="{c["panel"]}" stroke="{c["edge"]}"/>'
              f'<line class="ln" x1="24" y1="22" x2="84" y2="22" stroke="{c["teal"]}" stroke-width="3" stroke-linecap="round"/>'
              f'<circle class="lamp" cx="256" cy="22" r="4.5" fill="{c["green"]}"/>'
              f'<text class="sans teal" x="24" y="88" font-size="56" font-weight="700">{num}</text>'
              f'<text class="sans ink" x="24" y="122" font-size="17" font-weight="600">{lab}</text>'
              f'<text class="sans soft" x="24" y="146" font-size="14">{sub}</text></g>\n')
    return s + '</svg>\n'


# ---------------------------------------------------------------- projects
PROJECTS = [
    ("rvm", "RVM: Robot VM Control Center", "Jul 2026 to now", "",
     ["Gives each UiPath, Python or batch robot its own Windows VM on one PC,", "with a live view of every robot. Runs fully on-premises."],
     "UiPath · Python · Batch · Windows VMs"),
    ("rchat", "RChat Studio: WhatsApp automation", "Aug 2026 to now", "",
     ["One command or one UiPath activity sends text, screenshots, PDFs or folders", "to a WhatsApp person or group. Includes a chatbot for spreadsheet reports."],
     "WhatsApp automation · UiPath integration · Chatbot"),
    ("invoryx", "Invoryx: store and inventory system", "Aug 2026 to now", "",
     ["In-house system for AM Motors: desktop inventory app, web dashboard,", "WhatsApp approvals and a locally hosted AI assistant."],
     "Desktop app · Web dashboard · Local LLM assistant"),
    ("nexusai", "NexusAI: enterprise AI platform", "Jun 2026 to now", "in development",
     ["Internal AI platform for document insights, incentive lookups,", "auto-generated dashboards and voice AI campaigns."],
     "FastAPI · React · Python · Claude API · Docling"),
    ("citytracks", "City Tracks Dubai: lead management", "Oct 2026 to now", "for a Dubai business",
     ["Lead management and sales tracking: captures enquiries, auto-assigns leads", "and follows each customer from first enquiry to billed invoice."],
     "Lead management · Sales tracking"),
    ("autostream", "AutoStream: AI data science assistant", "Mar 2025 to Jun 2025", "",
     ["Upload a CSV for automatic EDA, AutoML model comparison and LLM-written", "insights. No-code, runs fully offline with a local LLM."],
     "Python · Streamlit · PyCaret · Mistral via Ollama · SHAP"),
]


def project(c, p):
    key, name, dates, tag, desc, tech = p
    css = base_css(c) + f"""
@media (prefers-reduced-motion: no-preference){{
 .card{{animation:rise .7s ease-out both}}
 @keyframes rise{{from{{opacity:0;transform:translateX(-8px)}}to{{opacity:1;transform:none}}}}
 .lamp{{animation:lamp 3.2s ease-in-out infinite}}
 @keyframes lamp{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
}}"""
    s = head(880, 154, name, " ".join(desc) + " " + tech + (". " + tag if tag else ""))
    s += f'<style>{css}</style>\n<g class="card">'
    s += (f'<rect x="0.5" y="0.5" width="879" height="153" rx="12" fill="{c["panel"]}" stroke="{c["edge"]}"/>'
          f'<rect x="0" y="20" width="5" height="114" rx="2.5" fill="{c["amber"] if tag == "in development" else c["teal"]}"/>'
          f'<text class="sans ink" x="28" y="40" font-size="22" font-weight="700">{escape(name)}</text>')
    right = dates + (" · " + tag if tag else "")
    s += f'<text class="mono soft" x="852" y="38" font-size="14" text-anchor="end">{escape(dates)}</text>'
    if tag:
        # tag chip under the date, right aligned
        w = len(tag) * 8.6 + 28
        col = c["amber_ink"] if tag == "in development" else c["soft"]
        stroke = c["amber"] if tag == "in development" else c["chip_edge"]
        s += (f'<rect x="{852-w}" y="48" width="{w}" height="24" rx="12" fill="{c["chip"]}" stroke="{stroke}"/>'
              + (f'<circle class="lamp" cx="{852-w+13}" cy="60" r="3.5" fill="{c["amber"]}"/>' if tag == "in development" else "")
              + f'<text class="sans" x="{852-w/2+ (5 if tag == "in development" else 0)}" y="64.5" font-size="13.5" font-weight="600" text-anchor="middle" fill="{col}">{escape(tag)}</text>')
    s += (f'<text class="sans soft" x="28" y="82" font-size="17">{escape(desc[0])}</text>'
          f'<text class="sans soft" x="28" y="106" font-size="17">{escape(desc[1])}</text>'
          f'<text class="mono teal" x="28" y="136" font-size="14.5">{escape(tech)}</text>')
    return s + '</g></svg>\n'


# ---------------------------------------------------------------- tools
TOOLS = [
    ("Automation", ["UiPath Studio", "REFramework", "Orchestrator", "Power Automate", "n8n", "Selenium", "Playwright", "VBA"]),
    ("AI and LLMs", ["Claude API", "Gemini API", "OpenAI", "OpenRouter", "Mistral", "Ollama", "LangChain", "RAG", "Docling"]),
    ("Code", ["Python", "FastAPI", "SQL", "JavaScript", "React", "Flask", "Streamlit", "REST APIs"]),
    ("Data and cloud", ["Docker", "AWS", "Snowflake", "Render", "MySQL", "Power BI", "Tableau", "Git"]),
]


def tools(c):
    css = base_css(c) + f"""
.pill{{fill:{c['chip']};stroke:{c['chip_edge']}}}
@media (prefers-reduced-motion: no-preference){{
 .row{{animation:rise .7s ease-out both}}
 .r2{{animation-delay:.12s}}.r3{{animation-delay:.24s}}.r4{{animation-delay:.36s}}
 @keyframes rise{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
}}"""
    body, y = "", 18
    for i, (grp, items) in enumerate(TOOLS):
        x0, x, yy, rows = 200, 200, y, 1
        pills = ""
        for it in items:
            w = round(len(it) * 9.2 + 30)
            if x + w > 856:
                x, yy, rows = x0, yy + 40, rows + 1
            pills += (f'<rect class="pill" x="{x}" y="{yy}" width="{w}" height="32" rx="16"/>'
                      f'<text class="sans ink" x="{x+w/2}" y="{yy+21}" font-size="16" text-anchor="middle">{escape(it)}</text>')
            x += w + 8
        body += (f'<g class="row r{i+1}"><text class="sans teal" x="28" y="{y+22}" font-size="17" font-weight="700">{grp}</text>{pills}</g>\n')
        y = yy + 32 + 18
    h = y
    s = head(880, h, "Tools", "Tools: " + "; ".join(f"{g}: {', '.join(i)}" for g, i in TOOLS))
    s += f'<style>{css}</style>\n<rect x="0.5" y="0.5" width="879" height="{h-1}" rx="12" fill="{c["panel"]}" stroke="{c["edge"]}"/>\n'
    return s + body + '</svg>\n'


def main():
    os.makedirs(OUT, exist_ok=True)
    for mode, c in THEMES.items():
        files = {f"banner-{mode}.svg": banner(c), f"proof-{mode}.svg": proof(c), f"tools-{mode}.svg": tools(c)}
        for p in PROJECTS:
            files[f"project-{p[0]}-{mode}.svg"] = project(c, p)
        for name, text in files.items():
            with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
    print("wrote", len(os.listdir(OUT)), "files")


if __name__ == "__main__":
    sys.exit(main())
