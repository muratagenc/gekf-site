"""Builds donate/index.html from the owner's public, non-fork GitHub repos (gh repo list).
Usage: python3 tools/build_donate.py   (needs gh; re-run whenever a repo is added)"""
import html, json, subprocess
from pathlib import Path

SKIP = {"cv", "gekf-site", "muratagenc.github.io", "future_projects_in_queue"}   # personal / site repos
GROUPS = [
    ("AI research", ["ai-research-team-paper", "researcher2", "researcher", "ai-simworld", "research-results", "dtv8", "dtv8-pilot"]),
    ("AI agents and languages", ["d8lang", "excession", "agi_agent", "gencocode", "llm_benchmarker", "pcb_designer", "autonomous_crypto_strategy_engine"]),
    ("Tools and apps", ["phonelink", "politescrape", "statreport", "observer", "talkingDictionaryInPython", "UniversalDataBaseManager"]),
    ("Teaching and guides", ["python", "data_science", "FlowgorithmTutorial", "JavaFXStudies", "DeepLearningServerPrep", "elk_guide"]),
]
repos = json.loads(subprocess.run(["gh", "repo", "list", "muratagenc", "--visibility", "public", "--source", "--limit", "200",
                                   "--json", "name,description,url"], capture_output=True, text=True, check=True).stdout)
by = {r["name"]: r for r in repos if r["name"] not in SKIP}
placed, sections = set(), []
for title, names in GROUPS:
    items = [by[n] for n in names if n in by]
    placed |= {r["name"] for r in items}
    if items: sections.append((title, items))
rest = sorted((r for n, r in by.items() if n not in placed), key=lambda r: r["name"].lower())
if rest: sections.append(("More projects", rest))
def li(r):
    d = html.escape((r.get("description") or "").strip())
    return f'      <li><a href="{r["url"]}">{html.escape(r["name"])}</a>{": " + d if d else ""}</li>'
body = "\n".join(f'  <div class="card">\n    <strong>{t}</strong>\n    <ul>\n' + "\n".join(li(r) for r in items) + "\n    </ul>\n  </div>" for t, items in sections)
tpl = Path("donate/template.html").read_text()
Path("donate/index.html").write_text(tpl.replace("<!--PROJECTS-->", body).replace("<!--COUNT-->", str(len(by))))
print(len(by), "projects,", [t for t, _ in sections])
