"""Build WSN-Deployment-Report.pdf from report_draft.md (layout only, no content edits)."""

import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
MD = HERE.parent / "report_draft.md"
OUT = Path("/downloads/WSN-Deployment-Report.pdf")

TITLE = "Wireless Sensor Network Deployment Optimisation"
SHORT = "WSN Deployment Optimisation: GA and MA"


FIGCAP = {
    1: (
        "gui_window.png",
        "The window after a run on terrain A with the memetic algorithm at the default settings, 40,000 evaluations: the inputs column on the left, the metrics, deployment map and fitness curve on the right.",
    ),
    2: (
        "diagram_usecase.png",
        "Use cases: the user as the actor, and the two run use cases including the results view.",
    ),
    3: (
        "diagram_system.png",
        "How the pieces fit: terrain and coverage precomputation feed the encoding, the encoding feeds the fitness, the fitness drives the search loop, and the memetic repair phase hangs off the loop.",
    ),
    4: (
        "diagram_encoding.png",
        "One individual as a strip of 80 slots, with the three moves (add, remove, move) drawn underneath.",
    ),
    5: (
        "diagram_ga_flow.png",
        "The genetic algorithm: initialisation, evaluation, the budget check, elitism, tournament selection, crossover, mutation, obstacle repair, the memetic hook (dashed), the survivor box that builds the next generation, and the loop back to the evaluation.",
    ),
    6: (
        "diagram_ma_flow.png",
        "The local search: up to eight repair attempts per call, an even choice between coverage repair and connectivity repair, the change test, acceptance and write-back.",
    ),
    7: (
        "diagram_classes.png",
        "The classes as they exist in the code: composition where one object owns another, the MA mixin overriding the GA's local-search hook, and the module functions that drive a run.",
    ),
    8: (
        "backtracking_nodes.png",
        "Nodes explored by the exact relay search against instance size, on a logarithmic axis, with the runs that stopped without a proof marked separately.",
    ),
    9: (
        "convergence_generations_A.png",
        "Terrain A, best fitness so far against generation: the GA plotted alone, the MA plotted alone, each on its own axes with its own generation axis, and the two together for comparison with a zoom on the first 150 generations. Mean over 5 runs, one standard deviation band.",
    ),
    10: (
        "convergence_generations_B.png",
        "Terrain B (corridors): the same three panels, GA alone, MA alone, and the two together.",
    ),
    11: (
        "convergence_generations_C.png",
        "Terrain C (scattered): the same three panels, GA alone, MA alone, and the two together.",
    ),
    12: (
        "sensitivity_ga.png",
        "Parameter sensitivity of the genetic algorithm on terrain A, one factor at a time, 5 seeds per arm, 6,000 evaluations per run. Each dot is an arm mean with a one-standard-deviation bar, the dotted line is the baseline mean, and the number beside a dot is its fitness difference from the baseline. The fitness and coverage axes are zoomed to the range of the arms so that the differences are visible; the sensor axis starts at zero.",
    ),
    14: (
        "timing_by_algorithm.png",
        "Wall time per run by algorithm on the three terrains, from the runs behind Table 2. The memetic algorithm costs 1.8 times the GA per run on terrain A and 1.04 and 1.21 times on B and C; the tuned GA is the fastest of the three searches on B and C; both greedy placements finish in about two and a half seconds. Random search, which ran on terrain A only at 75.5 seconds a run, is not drawn.",
    ),
    13: (
        "sensitivity_ma.png",
        "Parameter sensitivity of the memetic algorithm on terrain A, one factor at a time, 5 seeds per arm, 6,000 evaluations per run. Each dot is an arm mean with a one-standard-deviation bar, the dotted line is the baseline mean, and the number beside a dot is its fitness difference from the baseline. The fitness and coverage axes are zoomed to the range of the arms so that the differences are visible; the sensor axis starts at zero.",
    ),
}

FIG_AFTER = {
    1: "Figure 1",
    2: "Figure 2",
    3: "Figure 3",
    4: "Figure 4",
    5: "Figure 5",
    6: "Figure 6",
    7: "Figure 7",
    8: "Figure 8",
    12: "Figure 12",
    13: "Figure 13",
    14: "Figure 14",
}
EXTRA_FIGS = [("4.4", [9, 10, 11])]


def _sup(seg):
    return re.sub(r"(?<![\w.])(\d[\d,]*(?:\.\d+)?)\^(-?\d+)", r"\1<sup>\2</sup>", seg)


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    parts = re.split(r"(<code>.*?</code>)", t)
    t = "".join(x if x.startswith("<code>") else _sup(x) for x in parts)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)

    return t


def is_table(block):
    return all(l.strip().startswith("|") for l in block.split("\n") if l.strip())


def parse_table(block, caption):
    rows = [l.strip() for l in block.strip().split("\n") if l.strip()]
    cells = []

    for r in rows:
        parts = [c.strip() for c in r.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in parts if c):
            continue
        cells.append(parts)
    head, body = cells[0], cells[1:]
    out = ['<table>']

    if caption:
        out.append(f"<caption>{caption}</caption>")
    out.append("<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead>")
    out.append("<tbody>")

    for row in body:
        tds = []
        for c in row:
            cls = (
                ' class="n"'
                if re.fullmatch(r"[\d\s,./%+\-\[\]±]+", c) and re.search(r"\d", c)
                else ""
            )
            tds.append(f"<td{cls}>{inline(c)}</td>")
        out.append("<tr>" + "".join(tds) + "</tr>")
    out.append("</tbody></table>")

    return "\n".join(out)


TALL = {"diagram_ga_flow.png", "diagram_ma_flow.png"}


def figure_html(n):
    f, cap = FIGCAP[n]
    cls = "tall" if f in TALL else ("gui" if n == 1 else "")

    return (
        f'<figure id="fig{n}" class="{cls}"><img src="../../images/{f}" alt="Figure {n}">'
        f'<figcaption><span class="capnum">Figure {n}.</span> {inline(cap)}</figcaption></figure>'
    )


def main():
    md = MD.read_text()
    lines = md.split("\n")

    body_start = next(i for i, l in enumerate(lines) if l.startswith("## 1."))
    lines = lines[body_start:]

    blocks, cur, fence = [], [], False

    for line in lines:
        if line.strip().startswith("```"):
            if fence:
                blocks.append("\n".join(cur))
                cur = []
                fence = False
            else:
                if cur:
                    blocks.append("\n".join(cur))
                    cur = []
                cur = [line]
                fence = True
            continue
        if fence:
            cur.append(line)
        elif line.strip() == "":
            if cur:
                blocks.append("\n".join(cur))
                cur = []
        else:
            cur.append(line)

    if cur:
        blocks.append("\n".join(cur))

    body, pending_caption, fig_seen = [], None, set()
    pending_extra = dict(EXTRA_FIGS)
    toc, lof, lot = [], [], []
    fig_n = tab_n = 0
    sec = None
    i = 0

    while i < len(blocks):
        b = blocks[i]
        st = b.strip()

        m = re.fullmatch(r"\*Table (\d+)\. (.+)\*", st)
        if m:
            pending_caption = (int(m.group(1)), m.group(2))
            i += 1
            continue
        m = re.fullmatch(r"\*Figure (\d+)\. (.+)\*", st)
        if m:
            i += 1
            continue
        if re.fullmatch(r"-{3,}", st):
            i += 1
            continue

        m = re.match(r"^(#{2,4}) (.+)$", st)
        if m and "\n" not in st:
            level, text = len(m.group(1)), m.group(2).strip()
            sec = text.split()[0].rstrip(".")
            if level == 2:
                hid = f"sec{len(toc)+1}"
                toc.append((2, text, hid))
                body.append(f'<h2 id="{hid}">{inline(text)}</h2>')
            elif level == 3:
                hid = f"sub{len(toc)+1}_{len([t for t in toc if t[0]==3])+1}"
                toc.append((3, text, hid))
                body.append(f'<h3 id="{hid}">{inline(text)}</h3>')
            else:
                body.append(f'<h4>{inline(text)}</h4>')
            i += 1
            continue

        if st.startswith("```"):
            inner = b.split("\n")[1:]
            while inner and inner[-1].strip().startswith("```"):
                inner = inner[:-1]
            body.append(
                '<pre class="code"><code>' + html.escape("\n".join(inner)) + "</code></pre>"
            )
            i += 1
            continue

        if is_table(b):
            tab_n += 1
            cap = ""
            if pending_caption:
                n, ctext = pending_caption
                cap = f'<span class="capnum">Table {n}.</span> {inline(ctext)}'
                lot.append((n, ctext, f"tab{n}"))
                pending_caption = None
            tbl = parse_table(b, cap).replace("<table>", f'<table id="tab{tab_n}">', 1)
            body.append(tbl)
            i += 1
            continue

        if st.startswith("- "):
            items = []
            while i < len(blocks):
                lines = [l.strip() for l in blocks[i].split("\n") if l.strip()]
                if not lines or not all(l.startswith("- ") for l in lines):
                    break
                items += [l[2:] for l in lines]
                i += 1
            body.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>")
            continue

        if re.match(r"^\d+\. ", st):
            items = []
            while i < len(blocks):
                lines = [l.strip() for l in blocks[i].split("\n") if l.strip()]
                if not lines or not all(re.match(r"^\d+\. ", l) for l in lines):
                    break
                items += [re.sub(r"^\d+\. ", "", l) for l in lines]
                i += 1
            body.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ol>")
            continue

        text = " ".join(b.split("\n"))
        cls = ""
        if re.match(r"^\[\d+\] ", text):
            cls = ' class="ref"'
        body.append(f"<p{cls}>{inline(text)}</p>")
        for n, mention in FIG_AFTER.items():
            if n in fig_seen:
                continue
            if re.search(mention + r"(?![0-9])", text):
                body.append(figure_html(n))
                fig_seen.add(n)
                lof.append((n, FIGCAP[n][1], f"fig{n}"))
        for secid, nums in list(pending_extra.items()):
            if sec == secid:
                for n in nums:
                    if n not in fig_seen:
                        body.append(figure_html(n))
                        fig_seen.add(n)
                        lof.append((n, FIGCAP[n][1], f"fig{n}"))
                del pending_extra[secid]
        i += 1

    toc_html = "".join(
        f'<tr class="toc{lvl}"><td class="tt"><a href="#{hid}">{html.escape(txt)}</a></td>'
        f'<td class="pg"><a href="#{hid}"></a></td></tr>'
        for lvl, txt, hid in toc
    )
    lof_html = "".join(
        f'<tr><td class="tt"><a href="#{hid}"><span class="num">Figure {n}.</span> {inline(c)}</a></td>'
        f'<td class="pg"><a href="#{hid}"></a></td></tr>'
        for n, c, hid in sorted(lof)
    )
    lot_html = "".join(
        f'<tr><td class="tt"><a href="#{hid}"><span class="num">Table {n}.</span> {inline(c)}</a></td>'
        f'<td class="pg"><a href="#{hid}"></a></td></tr>'
        for n, c, hid in sorted(lot)
    )

    TEAM = [
        ("Hassan Ashraf Hassan Elsaadawy", "212400301", "3", "AI"),
        ("Basem Hesham Essam El-Din Mostafa", "212400204", "3", "IS"),
        ("Ahmed Hesham Mohamed Fathy", "212231148", "4", "IS"),
        ("Youssef Mohamed Abdel-Alim", "212300551", "3", "AI"),
        ("Anton Magdy Samy Gad", "212400179", "3", "IS"),
        ("Amr Ahmed Mohamed", "212130620", "4", "IS"),
    ]
    team_rows = "".join(
        f'<tr><td class="tn">{k}</td>'
        f'<td class="nm">{html.escape(nm)}</td>'
        f'<td class="id" dir="ltr">{sid}</td>'
        f'<td class="lvl">{lvl}</td>'
        f'<td class="dep">{dep}</td></tr>'
        for k, (nm, sid, lvl, dep) in enumerate(TEAM, 1)
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{TITLE}</title>
<style>
@page {{
  size: A4; margin: 2.5cm;
  @top-left {{ content: "{SHORT}"; font-family: "Liberation Sans"; font-size: 8.5pt; color: #555; }}
  @top-right {{ content: counter(page); font-family: "Liberation Sans"; font-size: 8.5pt; color: #555; }}
}}
@page :first {{ @top-left {{ content: none }} @top-right {{ content: none }} }}
html {{ font-family: "C059", "Liberation Serif", serif; font-size: 11pt; }}
body {{ line-height: 1.4; text-align: justify; hyphens: auto; margin: 0; }}
h1, h2, h3 {{ font-family: "Liberation Sans", sans-serif; text-align: left; hyphens: none; }}
h2 {{ font-size: 15pt; margin: 1.6em 0 0.5em; break-after: avoid; }}
h3 {{ font-size: 12pt; margin: 1.2em 0 0.35em; break-after: avoid; }}
h4 {{ font-size: 11pt; margin: 1em 0 0.3em; break-after: avoid; }}
p {{ margin: 0 0 0.55em; orphans: 2; widows: 2; }}
ul, ol {{ margin: 0 0 0.7em 1.2em; padding-left: 1.1em; }}
li {{ margin-bottom: 0.25em; }}
code {{ font-family: "DejaVu Sans Mono", monospace; font-size: 0.86em; }}
pre.code {{ font-family: "DejaVu Sans Mono", monospace; font-size: 7.9pt; line-height: 1.34;
  background: #f2f2f2; border: 0.4pt solid #d5d5d5; padding: 6pt 8pt 6pt 8pt; margin: 0.6em 0 0.9em;
  white-space: pre-wrap; word-wrap: break-word; text-align: left; hyphens: none; break-inside: avoid;
  text-indent: -3ch; padding-left: 3.6em; }}
table {{ border-collapse: collapse; width: 100%; font-size: 8.2pt; margin: 0.4em 0 1em;
  break-inside: avoid; hyphens: none; }}
td, th {{ padding: 2.1pt 3pt; }}
td.n {{ white-space: nowrap; }}
th, td {{ hyphens: none; }}
caption {{ break-after: avoid; page-break-after: avoid; caption-side: top; text-align: left; font-size: 9.4pt; margin-bottom: 0.35em;
  font-family: "C059", serif; }}
th, td {{ border-top: 0.5pt solid #999; border-bottom: 0.5pt solid #999; padding: 2.6pt 4pt;
  text-align: left; vertical-align: top; }}
thead th {{ border-bottom: 0.8pt solid #333; background: #f6f6f6; font-family: "Liberation Sans", sans-serif; font-size: 8.4pt; }}
tbody tr {{ break-inside: avoid; }}
table:not(.toctab) tbody td:first-child {{ white-space: nowrap; }}
figure {{ margin: 0.8em 0 1em; break-inside: avoid; text-align: center; }}
figure img {{ display: block; margin: 0 auto; width: 100%; height: auto; }}
figure.tall img {{ width: 13cm; }}
figure.gui img {{ width: 92%; }}
figcaption {{ font-size: 9.4pt; text-align: left; margin-top: 0.4em; }}
.capnum {{ font-weight: bold; }}
p.ref {{ margin-left: 1.4em; text-indent: -1.4em; text-align: left; hyphens: none; }}
.titlepage {{ page-break-after: always; text-align: center; }}
.titlepage .uni {{ font-family: "Liberation Sans"; font-size: 14pt; font-weight: bold; margin-top: 1.2cm; }}
.titlepage .fac {{ font-family: "Liberation Sans"; font-size: 11.5pt; margin-top: 0.25cm; }}
.titlepage .course {{ font-size: 11pt; margin-top: 2.2cm; }}
.titlepage .proj {{ font-family: "Liberation Sans"; font-size: 12.5pt; margin-top: 1.6cm; }}
.titlepage h1.t {{ font-size: 20pt; text-align: center; margin: 0.6cm 2cm 0; line-height: 1.25; }}
.titlepage table.team {{ margin: 1.4cm auto 0; width: 16cm; font-size: 10pt; }}
.titlepage .deptnote {{ margin-top: 0.35cm; font-size: 9pt; color: #555; }}
.titlepage table.team td.lvl {{ text-align: center; width: 1.3cm; }}
.titlepage table.team td.dep {{ text-align: center; width: 2.4cm; }}
.titlepage table.team th {{ font-family: "Liberation Sans"; font-size: 9.5pt; background: #fff;
  border-top: 0.5pt solid #999; border-bottom: 0.5pt solid #333; }}
.titlepage table.team td {{ border-top: none; border-bottom: 0.5pt solid #ccc; padding: 4.5pt 4pt; }}
.titlepage table.team td.tn {{ width: 1cm; color: #666; }}
.titlepage table.team td.nm {{ font-family: "C059", "Liberation Serif", serif;
  font-size: 10.5pt; text-align: left; padding-left: 6pt; }}
.titlepage table.team td.id {{ font-family: "Liberation Serif"; font-size: 10.5pt;
  text-align: center; direction: ltr; letter-spacing: 0.2pt; }}
.titlepage table.team td.fill {{ border-bottom: 0.6pt solid #666; }}
.titlepage .meta {{ margin-top: 1.5cm; font-size: 10.5pt; }}
.titlepage .meta .line {{ margin: 0.35cm 0; }}
.fillline {{ display: inline-block; width: 6.5cm; border-bottom: 0.6pt solid #666; height: 1em; }}
.toc {{ margin-top: 1.1cm; }}
.toc h2, .lof h2 {{ font-size: 13pt; margin: 0 0 0.6cm; }}
table.toctab {{ width: 100%; border-collapse: collapse; font-size: 10.4pt; margin: 0;
  break-inside: auto; }}
table.toctab td {{ border: none; padding: 1.1pt 0; text-align: left; hyphens: none; vertical-align: bottom; }}
table.toctab td.tt {{ width: 92%; }}
table.toctab td.pg {{ width: 8%; text-align: right; }}
table.toctab tr.toc3 td.tt {{ padding-left: 0.8cm; font-size: 10pt; }}
table.toctab a {{ color: #000; text-decoration: none; }}
table.toctab td.pg a::after {{ content: target-counter(attr(href), page); }}
.num {{ font-weight: bold; }}
.pb {{ page-break-before: always; }}
</style></head><body>

<div class="titlepage">
  <div class="uni">Capital University</div>
  <div class="fac">Faculty of Computing &amp; Artificial Intelligence</div>
  <div class="course">AI310 / CS361 Artificial Intelligence, Fall 2026</div>
  <div class="proj">Project 21</div>
  <h1 class="t">{TITLE}</h1>
  <div class="proj" style="margin-top:0.5cm; font-weight:normal; font-size:11.5pt">
    using a Genetic Algorithm and a Memetic Algorithm</div>
  <table class="team">
    <thead><tr><th>#</th><th>Name</th><th>Student ID</th><th>Level</th><th>Department</th></tr></thead>
    <tbody>{team_rows}</tbody>
  </table>
  <div class="deptnote">AI = Artificial Intelligence &nbsp;&middot;&nbsp; IS = Information Systems</div>
</div>

<div class="toc">
  <h2>Contents</h2>
  <table class="toctab">{toc_html}</table>
  <div class="lof" style="margin-top:1.2cm">
    <h2>Figures</h2>
    <table class="toctab">{lof_html}</table>
    <h2 style="margin-top:0.9cm">Tables</h2>
    <table class="toctab">{lot_html}</table>
  </div>
</div>

<div class="pb"></div>
{''.join(body)}
</body></html>"""

    (HERE / "report.html").write_text(html_doc)
    from weasyprint import HTML

    HTML(string=html_doc, base_url=str(HERE)).write_pdf(str(OUT))
    print("wrote", OUT, "figures:", len(lof), "tables:", len(lot), "toc:", len(toc))


if __name__ == "__main__":
    main()
