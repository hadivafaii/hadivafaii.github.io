"""Refresh the three original preview URLs from their current html-maker excerpts.

Run after rebuilding the source reports and before publishing. Keep the registered
sample titles, descriptions and original sharing images for these links.
"""
from html import escape
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[1]
PAGES = json.loads((SITE / "pages.json").read_text())
EXCERPTS = {
    "preview-jepa-chapter": "litrev-jepawm--fm--c8",
    "preview-jepa-optimizer": "litrev-jepawm--fm--tab-optimizer",
    "preview-pusht": "results-lewm-value-iter--far--fig-distance",
}


def build(name, key):
    source = SITE.parent / PAGES[key]["source"]
    text = source.read_text()
    assert PAGES[name]["source"] == f"{SITE.name}/samples/outline/{name}.html"
    assert source.stem == key and (HERE / f"{name}.png").is_file()
    report, tab, anchor = key.split("--")
    assert f'/{report}.html#{tab}/{anchor}"' in text and f'/{key}.png"' in text
    text = text.replace(f"/{key}.", f"/{name}.")
    head, body = text.split("</head>", 1)
    # The preview names and illustrations predate the generated section links.
    title = escape(PAGES[name]["title"])
    desc = escape(PAGES[name]["description"])
    head = re.sub(r"<title>.*?</title>", lambda m: f"<title>{title}</title>", head)
    for field, value in [("description", desc), ("og:description", desc),
                         ("og:title", title), ("og:image:alt", title)]:
        head, count = re.subn(r'(<meta (?:name|property)="' + field + r'" content=")[^"]*"',
                              lambda m: m[1] + value + '"', head)
        assert count == 1, field
    if name == "preview-jepa-optimizer":
        body = body.replace('<a class="original"',
                            '<p>Each row uses one paper’s runs and budgets. Compare the planners within each row.</p>\n'
                            '<a class="original"', 1)
    (HERE / f"{name}.html").write_text(head + "</head>" + body)


if __name__ == "__main__":
    for sample, excerpt in EXCERPTS.items():
        build(sample, excerpt)
        print(sample, "from", excerpt)
