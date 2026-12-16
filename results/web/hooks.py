import csv
import html
import shutil
import sys
from pathlib import Path

from mkdocs.structure.files import File

RESULTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RESULTS))
import onepager  # noqa: E402

CSVS = ("runs.csv", "attempts.csv", "speed.csv")
OK, BAD = {"yes", "correct"}, {"no", "wrong"}


def is_number(value):
    try:
        float(value)
    except ValueError:
        return False
    return True


def table_card(name):
    with open(RESULTS / name, newline="") as fh:
        head, *rows = csv.reader(fh)
    num = [all(is_number(r[i]) for r in rows if r[i]) for i in range(len(head))]
    th = "".join(f'<th{" class=num" if n else ""}><button type="button">{html.escape(h)}</button></th>' for h, n in zip(head, num))

    def cell(value, n):
        cls = "num" if n else "ok" if value in OK else "bad" if value in BAD else ""
        return f'<td{f" class={cls}" if cls else ""}>{html.escape(value)}</td>'

    tr = "".join("<tr>" + "".join(cell(v, n) for v, n in zip(r, num)) + "</tr>" for r in rows)
    github = f"{onepager.REPO}/blob/main/results/{name}"
    return (
        '<section class="card data-card">'
        f'<div class="toolbar"><input class="filter" type="search" placeholder="Filter, e.g. CC haiku high" aria-label="Filter rows"><span class="count"></span>'
        f'<span class="links"><a href="{name}" download>{name}</a><a href="{github}">view on GitHub</a></span></div>'
        f'<div class="scroll"><table class="data"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div></section>'
    )


def on_files(files, config):
    for name in CSVS:
        files.append(File(name, str(RESULTS), config["site_dir"], False))
    return files


def on_page_content(content, page, config, files):
    if page.meta.get("home"):
        return onepager.body(toggle=False, sources={n: n.replace(".csv", ".html") for n in CSVS})
    if name := page.meta.get("table"):
        return f'<main class="page">{content}{table_card(name)}</main>'
    return content


def on_post_build(config):
    out = Path(config["site_dir"]) / "assets"
    (out / "fonts").mkdir(parents=True, exist_ok=True)
    (out / "onepager.css").write_text(onepager.font_face(inline=False) + onepager.CSS.replace("LAYOUT", onepager.LAYOUT))
    for font in (onepager.OUT / "fonts").glob("*.woff2"):
        shutil.copy(font, out / "fonts" / font.name)
