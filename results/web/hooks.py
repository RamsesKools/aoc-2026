import csv
import html
import shutil
import sys
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RESULTS))
sys.path.insert(0, str(RESULTS / "web"))
import figures  # noqa: E402
import onepager  # noqa: E402
import provider_icons  # noqa: E402
import ranking  # noqa: E402
import report as R  # noqa: E402

OK, BAD = {"yes", "correct"}, {"no", "wrong"}


def is_number(value):
    try:
        float(value)
    except ValueError:
        return False
    return True


def card(thead, tbody, github):
    return (
        '<section class="card data-card">'
        '<div class="toolbar"><input class="filter" type="search" placeholder="Filter, e.g. CC haiku high" aria-label="Filter rows"><span class="count"></span>'
        f'<span class="links"><a href="{github}">view on GitHub</a></span></div>'
        f'<div class="scroll"><table class="data"><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table></div></section>'
    )


def th(label, num=False):
    return f'<th{" class=num" if num else ""}><button type="button">{html.escape(label)}</button></th>'


def table_card(name):
    with open(RESULTS / name, newline="") as fh:
        head, *rows = csv.reader(fh)
    num = [all(is_number(r[i]) for r in rows if r[i]) for i in range(len(head))]

    def cell(value, n):
        cls = "num" if n else "ok" if value in OK else "bad" if value in BAD else ""
        return f'<td{f" class={cls}" if cls else ""}>{html.escape(value)}</td>'

    tr = "".join("<tr>" + "".join(cell(v, n) for v, n in zip(r, num)) + "</tr>" for r in rows)
    return card("".join(th(h, n) for h, n in zip(head, num)), tr, f"{onepager.REPO}/blob/main/results/{name}")


CROWN = '<svg class="crown" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7l4.5 4L12 4l4.5 7L21 7l-2 11H5z"/><rect x="5" y="19" width="14" height="2" rx="1"/></svg>'
MEDAL = {1: "gold", 2: "silver", 3: "bronze"}


def contestants_card():
    tr = []
    for r in ranking.ranking():
        harness, model, effort = r["key"]
        medal = MEDAL.get(r["rank"], "")
        days = sum(state == "ok" for state, _ in r["strip"])
        strip = "".join(f'<i class="{state}" title="{html.escape(tip)}"></i>' for state, tip in r["strip"])
        tr.append(
            "<tr>"
            f'<td class="num rank {medal}">{CROWN if r["rank"] == 1 else ""}{r["rank"]}</td>'
            f'<td>{R.HARNESS[harness]}</td><td class="model">{provider_icons.icon(R.family(model))}{html.escape(R.model_name(model))}</td>'
            f"<td>{html.escape(effort)}</td>"
            f'<td class="num">{r["tokens"] / 1e6:.2f}M</td>'
            f'<td class="num"><span class="strip" role="img" aria-label="{days} of 12 days solved">{strip}</span><span class="sr">{days}</span></td>'
            f'<td class="{"ok" if r["flawless"] else "bad"}">{"yes" if r["flawless"] else "no"}</td>'
            f'<td class="num">{r["cost"]:.2f}</td>'
            "</tr>"
        )
    thead = th("Rank", True) + th("Harness") + th("Model") + th("Effort") + th("Total tokens", True) + th("Days solved", True) + th("Flawless") + th("Cost (EUR)", True)
    return card(thead, "".join(tr), f"{onepager.REPO}/blob/main/results/runs.csv")


def prose(content):
    return f'<div class="reader">{content}</div>' if content.strip() else ""


def logo_svg():
    svg = (Path(__file__).parent / "docs/favicon.svg").read_text().strip()
    svg = svg.replace('rx="12" fill="#1B2629"', 'rx="12" class="logo-bg"').replace('stroke="#1B2629"', 'class="logo-line"').replace('<rect x="36.5" y="41.5" width="21" height="12.5" rx="3" fill="#1B2629"/>', '<rect x="36.5" y="41.5" width="21" height="12.5" rx="3" class="logo-bg"/>')
    assert "#1B2629" not in svg
    return svg.replace("<svg ", '<svg class="logo" aria-hidden="true" ', 1)


def on_page_context(context, page, config, nav):
    context["gh_icon"] = onepager.GH_ICON
    context["logo_svg"] = logo_svg()
    return context


def on_page_content(content, page, config, files):
    if page.meta.get("home"):
        return onepager.body(toggle=False, footer=False, anchors=True)
    if page.meta.get("reader"):
        return f'<main class="reader">{figures.render(content)}</main>'
    if page.meta.get("contestants"):
        intro, _, outro = content.partition("<!-- table -->")
        return f'<main class="page">{prose(intro)}{contestants_card()}{prose(outro)}</main>'
    if name := page.meta.get("table"):
        return f'<main class="page">{prose(content)}{table_card(name)}</main>'
    return content


def on_post_build(config):
    out = Path(config["site_dir"]) / "assets"
    (out / "fonts").mkdir(parents=True, exist_ok=True)
    (out / "onepager.css").write_text(onepager.font_face(inline=False) + onepager.css())
    for font in (onepager.OUT / "fonts").glob("*.woff2"):
        shutil.copy(font, out / "fonts" / font.name)
