#!/usr/bin/env python3
"""Publish built HTML pages to https://hadivafaii.github.io and keep its homepage.

    python3 site.py publish FILE [--name N] [--kind K] [--title T] [--description D] [--keep-date] [--no-commit]
    python3 site.py publish --all [--keep-date] [--no-commit]   every page whose source changed since its last publish
    python3 site.py status                        which pages are current and which are behind
    python3 site.py remove NAME [--no-commit]
    python3 site.py home [--no-commit]            write the homepage again

A page has one source: the built file where it lives, in whatever repo or folder that is. This
repo holds a copy of it in docs/, which GitHub Pages serves, and nobody edits that copy. pages.json
records, for each published page, its source, the commit and fingerprint of the source at the last
publish, its kind and its one-sentence description. `status` compares every source with that
fingerprint, so a page that changed since its last publish is listed as behind.

The address is https://hadivafaii.github.io/NAME.html. NAME is the file's name; for a file called
site.html it is the folder's name without "html-"; for a results summary it is "results-" and the
name of the repo. --name overrides the rule once, and pages.json remembers it.

Use --kind sample for an unlisted excerpt with a matching PNG beside its HTML source.
The site checks both files. Samples stay outside the homepage and README groups.

publish adds a tag that keeps search engines from listing the page and a round button at the top
left that leads to the homepage, artifacts.html. The button's styles keep the theme control at
the bottom left, alongside the glossary button, even on pages built with an older kit. The
homepage lists the pages under their kind, each with its sentence and the day its content last changed.
It shows the first TOP of each kind, and a button under them shows the rest. It has the picture and a short list of the same links in a column at its left, as the pages have
their mark and their contents there. Each link has the page's own tab icon before it, read from the copy
in docs/. README.md holds the same list as tables, in the same order,
and the tool writes it again whenever it writes the homepage.
That day is the day the source file was written. --keep-date leaves it as it was, for a publish
that changes how a page is built and not what it says, such as a newer kit.
Its picture and its tab icon are scaled copies of icon/icon_full.png and icon/icon.png, made again
whenever an original is newer than its copy (this needs Pillow).

A link from one published page to another is NAME.html, NAME.html#id for a place in a single page,
NAME.html#key for a tab of a review and NAME.html#key/id for a chapter of that tab. `status` and
`publish` follow every such link in docs/ and list the ones that lead nowhere.

publish, remove and home commit and push this repo unless --no-commit is given. Sources are stored
relative to the folder that holds this repo, which is the same on every laptop.
"""
import datetime
import hashlib
import html as H
import json
import pathlib
import re
import subprocess
import sys
from urllib.parse import unquote

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
BASE = ROOT.parent
DOCS = ROOT / "docs"
RECORD = ROOT / "pages.json"
SITE = "https://hadivafaii.github.io"
HOME = "artifacts"
KINDS = {"results": "Results summaries", "review": "Literature reviews", "meeting": "Meeting summaries"}
RESERVED = {HOME, "index"}
TOP = 2   # how many pages of each kind the homepage shows before "Show more"; the column at the left lists them all
STAMP = 2   # raise it when NOINDEX or BUTTON changes; status then lists every page as behind
LIST = ("<!-- pages: site.py writes this list, do not edit it -->", "<!-- /pages -->")   # in README.md
ABOUT = "Research notes from Hadi Vafaii and collaborators: results, literature reviews and meetings."
ICONS = {"icon.png": 192, "icon_full.png": 720}   # a file of icon/ and the width in pixels of its copy in docs/
MARKS = {   # the drawing beside each heading of the homepage
    "results": '<path d="M3 21h18M6 18v-7M12 18V5M18 18v-10"/>',
    "meeting": '<path d="M4 5h16v11h-9l-5 4v-4H4z"/>',
    "review": '<path d="M12 6.5C10 5 7 4.5 3.5 4.5V18c3.5 0 6.5.5 8.5 2 2-1.5 5-2 8.5-2V4.5C17 4.5 14 5 12 6.5zM12 6.5V20"/>',
}

NOINDEX = '<meta name="robots" content="noindex">'
BUTTON = """<a id="site-home" href="artifacts.html" title="All pages" aria-label="All pages"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 11.2 12 4.5l8 6.7M6.5 9.8V19h4v-5h3v5h4V9.8"/></svg></a>
<style>
#site-home{position:fixed;z-index:2147483645;left:calc(16px + env(safe-area-inset-left,0px));top:calc(16px + env(safe-area-inset-top,0px));width:40px;height:40px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#fff;color:#6b6f76;box-shadow:0 2px 12px rgba(0,0,0,.16);transition:color .2s}
#site-home:hover,#site-home:focus-visible{color:#1d1d1f}
#site-home svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) #site-home{background:#26282d;color:#9a9fa8}:root:not([data-theme="light"]) #site-home:hover{color:#e8e6e1}}
:root[data-theme="dark"] #site-home{background:#26282d;color:#9a9fa8}
:root[data-theme="dark"] #site-home:hover{color:#e8e6e1}
/* Older kits place the theme button at the top and open its menu downward. */
#kit-theme-control{top:auto;bottom:calc(16px + env(safe-area-inset-bottom,0px))}
#kit-theme-options{top:auto;bottom:calc(100% + 6px)}
/* Keep both corners clear of the glossary. On phones save the width for reading. */
@media (min-width:641px),(orientation:landscape){
  iframe.kit-overlay,.gloss-sheet .gloss{max-width:calc(100vw - 130px - 2 * env(safe-area-inset-left,0px))}
}
@media (max-width:640px) and (orientation:portrait){
  iframe.kit-overlay,.gloss-sheet .gloss{
    --edge:max(env(safe-area-inset-top,0px),env(safe-area-inset-bottom,0px));
    max-height:calc(100vh - 130px - 2 * var(--edge));
    max-height:calc(100dvh - 130px - 2 * var(--edge))
  }
}
@media print{#site-home{display:none}}
</style>
"""

HOME_CSS = """
/* The page is laid out like the pages it lists: a column at the left with the picture and a short list of
   the pages, and the full list beside it. The light background is the background of the picture. */
:root{--bg:#f9f6f5;--fg:#1d1d1f;--muted:#6b6f76;--line:#e4e1da;--soft:#efebe7;--link:#2f5bd3;--results:var(--fg);--meeting:#1f8a5b;--review:#b4532a;
  --ui:-apple-system,"Helvetica Neue",Helvetica,Arial,sans-serif}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#141518;--fg:#e8e6e1;--muted:#9a9fa8;--line:#2e3036;--soft:#23252a;--link:#8fb2ff;--meeting:#6fcf9f;--review:#e59a72}}
:root[data-theme="dark"]{--bg:#141518;--fg:#e8e6e1;--muted:#9a9fa8;--line:#2e3036;--soft:#23252a;--link:#8fb2ff;--meeting:#6fcf9f;--review:#e59a72}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.5 Charter,"Bitstream Charter","Sitka Text",Cambria,Georgia,serif}
a{color:var(--link);text-decoration:none}
svg{flex:none;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.layout{display:grid;grid-template-columns:250px minmax(0,1fr);gap:40px;max-width:1090px;margin:0 auto;padding:0 24px}
nav{position:sticky;top:0;align-self:start;max-height:100vh;overflow-y:auto;padding:28px 0 40px;font:13.5px/1.45 var(--ui)}
.mark{display:block;margin:0 0 12px}
.mark img{display:block;width:100%;max-width:240px;height:auto;border-radius:10px}
.about{margin:0;color:var(--muted)}
.part{display:flex;align-items:center;gap:7px;margin:18px 0 4px;font-weight:600;font-size:11.5px;letter-spacing:.04em;text-transform:uppercase;color:var(--muted)}
.part svg{width:15px;height:15px}
ol,ul{list-style:none;margin:0;padding:0}
nav li{margin:2px 0}
nav li a{display:flex;gap:7px;padding:2px 8px;border-radius:6px;color:var(--fg)}
nav li a:hover{background:var(--soft)}
main{max-width:720px;padding:30px 0 64px}
header{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:8px 16px}
h1{font-size:28px;line-height:1.2;margin:0}
.sort{font:13px/1.4 var(--ui);color:var(--muted)}
.sort button{font:inherit;color:inherit;background:none;border:0;padding:2px 0;margin-left:10px;cursor:pointer;border-bottom:1.5px solid transparent}
.sort button[aria-pressed="true"]{color:var(--fg);border-bottom-color:var(--fg)}
h2{display:flex;align-items:center;gap:9px;font:600 13px/1.4 var(--ui);letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:36px 0 4px;padding-bottom:8px;border-bottom:1px solid var(--line);scroll-margin-top:16px}
h2 svg{width:18px;height:18px}
main li{padding:10px 0}
.top{display:flex;align-items:baseline;justify-content:space-between;gap:16px}
.top a{display:flex;gap:9px;font-weight:600}
.top a:hover{text-decoration:underline}
.pub:any-link{color:var(--pub-light)}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .pub:any-link{color:var(--pub-dark)}}
:root[data-theme="dark"] .pub:any-link{color:var(--pub-dark)}
.pub .label::after{content:"↗" / "";font-size:.72em;margin-left:.12em;vertical-align:.28em}
.pub .label{min-width:0}
time{flex:none;font:13px/1.4 var(--ui);color:var(--muted);white-space:nowrap}
main p{margin:2px 0 0 27px;color:var(--muted)}
/* The button under a group that has more pages than it shows. It lines up with the sentences above it. */
.more{display:block;margin:4px 0 0 27px;padding:4px 0;font:13px/1.4 var(--ui);color:var(--muted);background:none;border:0;cursor:pointer}
.more:hover{color:var(--fg);text-decoration:underline}
.more::after{content:"";display:inline-block;width:6px;height:6px;margin-left:8px;border:solid currentColor;border-width:0 1.5px 1.5px 0;transform:translateY(-3px) rotate(45deg)}
.more[aria-expanded="true"]::after{transform:rotate(-135deg)}
@media print{.more{display:none}}
/* A page's own icon before its title, the one its browser tab shows. The text beside it lines up with the
   heading of its group, and a long title wraps beside the icon. */
.ico{flex:none;width:18px;height:18px;margin-top:4px;border-radius:22%;background:center/contain no-repeat}
nav .ico{width:15px;height:15px;margin-top:2px}
/* Keep the final link in the sticky list above the theme button. */
@media (min-width:901px) and (max-width:1200px){
  nav{max-height:calc(100vh - 64px - env(safe-area-inset-bottom,0px))}
}
/* On a narrow screen the column goes on top and keeps the picture and the sentence; the full list follows at once. */
@media (max-width:900px){
  html{scroll-padding-bottom:calc(64px + env(safe-area-inset-bottom,0px))}
  .layout{display:block;padding:0 16px}
  nav{position:static;max-height:none;overflow:visible;padding:24px 0 0}
  nav .part,nav ol{display:none}
  .mark img{width:220px;max-width:100%}
  main{padding-top:22px;padding-bottom:calc(64px + env(safe-area-inset-bottom,0px))}
}
"""

HOME_JS = """
(function(){
  var buttons = document.querySelectorAll('.sort button');
  // The page is written with the last changed first, so "last modified" is the order the rows came in.
  var lists = Array.prototype.map.call(document.querySelectorAll('[data-sort]'), function(list){
    return {list: list, rows: Array.prototype.slice.call(list.children)};
  });
  function sort(by){
    lists.forEach(function(l){
      var rows = l.rows.slice();
      if(by === 'name') rows.sort(function(a, b){ return a.dataset.title.localeCompare(b.dataset.title); });
      rows.forEach(function(r){ l.list.appendChild(r); });
    });
    buttons.forEach(function(b){ b.setAttribute('aria-pressed', String(b.dataset.by === by)); });
    try{ localStorage.setItem('artifacts-sort', by); }catch(e){}
  }
  buttons.forEach(function(b){ b.addEventListener('click', function(){ sort(b.dataset.by); }); });
  var by = null;
  try{ by = localStorage.getItem('artifacts-sort'); }catch(e){}
  if(by === 'name') sort(by);
  // The styles hide a group's rows past the first few while its list has the class "short", so the rows on show
  // follow the sort.
  document.querySelectorAll('.more').forEach(function(b){
    var list = document.getElementById(b.getAttribute('aria-controls')), closed = b.textContent;
    b.addEventListener('click', function(){
      var open = !list.classList.toggle('short');
      b.setAttribute('aria-expanded', String(open));
      b.textContent = open ? 'Show less' : closed;
      if(!open) b.scrollIntoView({block: 'nearest'});
    });
  });
  // The picture leads to the top of the page and leaves the address alone.
  document.querySelector('.mark').addEventListener('click', function(e){ e.preventDefault(); window.scrollTo(0, 0); });
})();
"""


def fail(message):
    raise SystemExit("FAILED: " + message)


def git(cwd, *args):
    """The output of a git command, or None when it fails (no repo, no git)."""
    try:
        done = subprocess.run(["git", *args], cwd=cwd, text=True, capture_output=True)
    except OSError:
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def load():
    return json.loads(RECORD.read_text(encoding="utf-8")) if RECORD.exists() else {}


def save(record):
    RECORD.write_text(json.dumps(record, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")


def key_of(path):
    """How pages.json names a source: relative to the folder that holds this repo when it is inside it."""
    try:
        return path.relative_to(BASE).as_posix()
    except ValueError:
        return path.as_posix()


def path_of(key):
    return (BASE / key) if not pathlib.PurePosixPath(key).is_absolute() else pathlib.Path(key)


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def origin(path):
    """The source's repo ("org/name"), the last commit that changed it, and whether it has uncommitted changes."""
    top = git(path.parent, "rev-parse", "--show-toplevel")
    if not top:
        return {"repo": None, "commit": None, "uncommitted": False}
    m = re.search(r"github\.com[:/](.+?)(?:\.git)?$", git(top, "remote", "get-url", "origin") or "")
    return {"repo": m.group(1) if m else pathlib.Path(top).name,
            "commit": git(top, "log", "-1", "--format=%h", "--", str(path)) or None,
            "uncommitted": bool(git(top, "status", "--porcelain", "--", str(path)))}


def guess_kind(path, text):
    if 'id="page-data"' in text and "data-todos" in text:
        return "meeting"
    config = path.parent / "site.json"
    if config.exists():
        try:
            kinds = {d.get("kind") for d in json.loads(config.read_text(encoding="utf-8")).get("pages", {}).values()}
        except (ValueError, AttributeError):
            kinds = set()
        if kinds & {"results", "summary"}:
            return "results"
    return "review"


def default_name(path, kind):
    if kind == "results":
        top = git(path.parent, "rev-parse", "--show-toplevel")
        return "results-" + pathlib.Path(top).name if top else "results-" + path.parent.name
    if path.name not in ("site.html", "index.html", "artifact.html"):
        return path.stem
    return re.sub(r"^html-", "", path.parent.name)


def title_of(text):
    m = re.search(r"<title>(.*?)</title>", text, flags=re.S | re.I)
    return re.sub(r"^[^\w(]+", "", H.unescape(m.group(1)).strip()) if m else ""


def meta_description(text):
    m = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', text, flags=re.I)
    return H.unescape(m.group(1)).strip() if m else ""


def stamp(text):
    """The published copy: the source with the no-index tag and the home button added."""
    if 'id="site-home"' in text:
        fail("this file is already a published copy; publish its source")
    head = re.search(r"<head[^>]*>", text, flags=re.I)
    end = text.lower().rfind("</body>")
    if not head or end < 0:
        fail("the file has no <head> or no </body>: it is not a complete HTML page")
    if not re.search(r'<meta\s+name="robots"', text[:end], flags=re.I):
        text = text[:head.end()] + "\n" + NOINDEX + text[head.end():]
        end += len(NOINDEX) + 1
    return text[:end] + BUTTON + text[end:]


def state(name, entry):
    """current, or the reason the published copy is behind its source."""
    source = path_of(entry["source"])
    if not source.exists():
        return "source missing"
    if not (DOCS / f"{name}.html").exists():
        return "copy missing"
    if fingerprint(source) != entry["sha256"]:
        return "behind"
    if entry["kind"] == "sample":
        image, copy = source.with_suffix(".png"), DOCS / f"{name}.png"
        if not image.is_file():
            return "source missing"
        sha = fingerprint(image)
        if not copy.is_file() or entry["image_sha256"] != sha or fingerprint(copy) != sha:
            return "behind (preview image)"
    if entry.get("stamp") != STAMP:
        return "behind (the button or tag changed)"
    return "current"


def day(stamp_):
    return datetime.datetime.fromisoformat(stamp_).strftime("%b %-d, %Y")


def write_icons():
    """Scaled copies of the pictures of icon/ in docs/, made again when an original is newer. Returns their sizes."""
    DOCS.mkdir(exist_ok=True)
    sizes = {}
    for name, width in ICONS.items():
        original, copy = ROOT / "icon" / name, DOCS / name
        if not original.exists():
            fail(f"icon/{name} is missing: the homepage shows it")
        try:
            from PIL import Image
        except ImportError:
            fail(f"Pillow is needed to scale icon/{name}: python3 -m pip install pillow")
        if not copy.exists() or copy.stat().st_mtime < original.stat().st_mtime:
            picture = Image.open(original).convert("RGB")
            picture = picture.resize((width, round(picture.height * width / picture.width)), Image.LANCZOS)
            picture.save(copy, "PNG", optimize=True)
            print(f"wrote docs/{name} from icon/{name}")
        with Image.open(copy) as picture:
            sizes[name] = picture.size
    return sizes


TAB_DOCUMENT = re.compile(r'<script type="application/json" id="kit-page-([^"]+)">(.*?)</script>', re.S)


def parts(text):
    """The pages inside a published file: one per tab of a review, under its key, or the file itself under ""."""
    found = {m.group(1): json.loads(m.group(2)) for m in TAB_DOCUMENT.finditer(text)}
    return found or {"": text}


MODELS = re.compile(r'<script type="application/json" id="kit-models">(.*?)</script>', re.S)


def has_id(page, name):
    if name == "top" or re.search(r'\sid=(["\'])' + re.escape(name) + r"\1", page) is not None:
        return True
    # A glossary draws the profile of a model on demand, so the page holds no such id. The kit gives each
    # profile a stable place, "model-" and its id, and the list the place "models" (kit/check.py knows them too).
    data = MODELS.search(page)
    return bool(data) and name in {"models"} | {"model-" + item["id"] for item in json.loads(data.group(1))}


def dead_links(record):
    """Every link from a published page to a published page that leads nowhere, and how many were followed."""
    files = {n: parts((DOCS / f"{n}.html").read_text(encoding="utf-8")) for n in record if (DOCS / f"{n}.html").exists()}
    bad, count = [], 0
    for name, pages in sorted(files.items()):
        for key, page in pages.items():
            here = f"{name}.html" + (f" (tab {key})" if key else "")
            for href in sorted(set(re.findall(r'href="([^"]+)"', page))):
                href = H.unescape(href)
                if "claude.ai/artifact" in href:
                    bad.append(f"{here}: {href} is a Claude artifact; link the page on this site")
                    continue
                m = re.fullmatch(r"(?:" + re.escape(SITE) + r"/|\./)?([A-Za-z0-9][A-Za-z0-9._-]*)\.html(?:#(.*))?", href)
                if not m or (m.group(1) == HOME and not href.startswith(SITE) and not m.group(2)):
                    continue   # the home button
                count += 1
                target, frag = m.group(1), m.group(2) or ""
                if target == HOME:
                    continue
                if target not in files:
                    bad.append(f"{here}: {href}: {target}.html is not published")
                    continue
                there = files[target]
                if "" in there:
                    if frag and not has_id(there[""], frag):
                        bad.append(f'{here}: {href}: {target}.html has no place called "{frag}"')
                    continue
                tab, _, place = frag.partition("/")
                if frag and tab not in there:
                    bad.append(f'{here}: {href}: {target}.html has no tab "{tab}" (it has {", ".join(there)})')
                elif place and not has_id(there[tab], place):
                    bad.append(f'{here}: {href}: the tab "{tab}" of {target}.html has no place called "{place}"')
    return bad, count


def report_links(record):
    bad, count = dead_links(record)
    for line in bad:
        print("dead link  " + line)
    print(f"links between pages: {count} followed, " + (f"{len(bad)} lead nowhere" if bad else "all lead somewhere"))
    return len(bad)


def grouped(record):
    """The pages in the order of the homepage: by kind, then the last changed first."""
    for kind, heading in KINDS.items():
        rows = sorted(((n, e) for n, e in record.items() if e["kind"] == kind),
                      key=lambda ne: (ne[1]["modified"], ne[1]["title"]), reverse=True)
        if rows:
            yield kind, heading, rows


def write_list(record):
    """The list of pages in README.md, between its two markers: the homepage's content as tables."""
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    if text.count(LIST[0]) != 1 or text.count(LIST[1]) != 1:
        print("README.md does not hold the two markers of the page list, so the list is not written")
        return
    cell = lambda t: t.replace("|", "\\|")
    out = []
    for kind, heading, rows in grouped(record):
        out += [f"**{heading}**", "", "| Page | What it is | Last changed | Source |", "|---|---|---|---|"]
        out += [f'| [{cell(e["title"])}]({SITE}/{name}.html) | {cell(e["description"])} | {day(e["modified"])} '
                f'| `{e["source"]}` |' for name, e in rows]
        out.append("")
    head, rest = text.split(LIST[0])
    readme.write_text(head + LIST[0] + "\n" + "\n".join(out) + LIST[1] + rest.split(LIST[1])[1], encoding="utf-8")


def icon_of(head):
    """The address of the tab icon. Prefer the SVG when a page has several."""
    tags = re.findall(r'<link\b[^>]*\brel="icon"[^>]*>', head)
    for tag in sorted(tags, key=lambda t: "image/svg+xml" not in t):
        m = re.search(r'\bhref="([^"]*)"', tag)
        href = H.unescape(m.group(1)) if m else ""
        if href and not re.search(r'["\\\s]', href):   # it goes into url("...") in the homepage's styles
            return href
    return ""


def page_identity(name):
    """Use the opening tab's document colour in both themes, alongside its favicon."""
    page = DOCS / f"{name}.html"
    text = page.read_text(encoding="utf-8") if page.exists() else ""
    tab = TAB_DOCUMENT.search(text)
    head = (json.loads(tab[2]) if tab else text).partition("</head>")[0]
    icon = icon_of(head)
    variable = re.search(r"--doc:\s*var\((--doc-[\w-]+)\)", head)
    prop = variable[1] if variable else "--doc"
    colors = re.findall(re.escape(prop) + r":\s*(#[a-fA-F0-9]{6})\b", head)
    if colors:
        light = colors[0]
        dark = next((color for color in colors if color != light), None)
    else:
        # Older standalone pages may specify their identity only in the favicon.
        tile = re.search(r"""<rect\b[^>]*\bfill=["'](#[a-fA-F0-9]{6})["']""", unquote(icon))
        light, dark = (tile[1] if tile else "var(--link)"), None
    return icon, light, dark or f"color-mix(in srgb,{light},white 45%)"


def write_home(record):
    write_list(record)
    groups, short = [], []
    icons = {}   # the address of an icon and its class; pages with the same icon share one

    for kind, heading, rows in grouped(record):
        items, links = [], []
        for name, e in rows:
            data = f'data-title="{H.escape(e["title"].lower(), quote=True)}"'
            href, light, dark = page_identity(name)
            cls = " " + icons.setdefault(href, f"i{len(icons)}") if href else ""
            link = (f'<a class="pub" href="{name}.html" style="--pub-light:{light};--pub-dark:{dark}">'
                    f'<span class="ico{cls}" aria-hidden="true"></span><span class="label">{H.escape(e["title"])}</span></a>')
            items.append(
                f'<li {data}><div class="top">{link}'
                f'<time datetime="{e["modified"][:10]}" title="Last modified">{day(e["modified"])}</time></div>'
                f'<p>{H.escape(e["description"])}</p></li>')
            links.append(f'<li {data}>{link}</li>')
        mark = f'<svg viewBox="0 0 24 24" aria-hidden="true" style="color:var(--{kind})">{MARKS[kind]}</svg>'
        rest = len(rows) - TOP
        more = (f'\n<button type="button" class="more" aria-expanded="false" aria-controls="list-{kind}">Show {rest} more</button>'
                if rest > 0 else "")
        groups.append(f'<h2 id="{kind}">{mark}{heading}</h2>\n<ul id="list-{kind}" class="short" data-sort>\n'
                      + "\n".join(items) + "\n</ul>" + more)
        short.append(f'<div class="part">{mark}{heading}</div>\n<ol data-sort>\n' + "\n".join(links) + "\n</ol>")
    icon_css = "".join(f'.{cls}{{background-image:url("{href}")}}\n' for href, cls in icons.items())
    top_css = f"@media screen{{.short>li:nth-child(n+{TOP + 1}){{display:none}}}}\n"
    sizes = write_icons()
    w, h = sizes["icon_full.png"]
    # Inline the same html-maker control used by the published pages.
    theme_control = (ROOT / "theme-control.html").read_text(encoding="utf-8")
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
{theme_control}
{NOINDEX}
<title>Artifacts</title>
<link rel="icon" type="image/png" href="icon.png">
<link rel="apple-touch-icon" href="icon.png">
<style>{HOME_CSS}{top_css}{icon_css}</style>
<noscript><style>.short>li{{display:list-item!important}}.more{{display:none}}</style></noscript>
</head>
<body id="top">
<div class="layout">
<nav aria-label="Pages">
<a class="mark" href="#top" title="Back to the top"><img src="icon_full.png" width="{w}" height="{h}" alt="Artifacts"></a>
<p class="about">{H.escape(ABOUT)}</p>
{chr(10).join(short)}
</nav>
<main>
<header>
<h1>Artifacts</h1>
<div class="sort">Sort by<button type="button" data-by="modified" aria-pressed="true">last modified</button><button type="button" data-by="name" aria-pressed="false">name</button></div>
</header>
{chr(10).join(groups) if groups else "<p>Nothing is published yet.</p>"}
</main>
</div>
<script>{HOME_JS}</script>
</body>
</html>
"""
    (DOCS / f"{HOME}.html").write_text(page, encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    (DOCS / "index.html").write_text(
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n' + NOINDEX + "\n"
        f'<meta http-equiv="refresh" content="0; url={HOME}.html">\n<title>Artifacts</title>\n</head>\n'
        f'<body><a href="{HOME}.html">Artifacts</a></body>\n</html>\n', encoding="utf-8")

def commit(message, no_commit):
    if no_commit:
        print("written, not committed (--no-commit)")
        return
    if git(ROOT, "add", "-A", ".") is None:
        fail("git add did not work here; commit and push this repo on the commit laptop")
    if not git(ROOT, "status", "--porcelain"):
        print("nothing changed")
        return
    for args in (["commit", "-q", "-m", message], ["push", "-q", "-u", "origin", "main"]):
        done = subprocess.run(["git", *args], cwd=ROOT)
        if done.returncode:
            fail("git %s did not work; the files are written, so commit and push by hand" % args[0])
    print("committed and pushed")


def publish_one(source, record, name=None, kind=None, title=None, description=None, keep_date=False):
    source = source.resolve()
    if not source.is_file():
        fail(f"{source} is not a file")
    text = source.read_text(encoding="utf-8")
    key = key_of(source)
    known = next((n for n, e in record.items() if e["source"] == key), None)
    old = record.get(known, {})
    kind = kind or old.get("kind") or guess_kind(source, text)
    if kind not in KINDS and kind != "sample":
        fail(f'--kind must be one of {", ".join(KINDS)}, sample')
    name = name or known or default_name(source, kind)
    name = re.sub(r"\.html$", "", name)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name) or name in RESERVED:
        fail(f'"{name}" cannot be a page name: use letters, digits, ".", "_" and "-", and not "{HOME}" or "index"')
    if name in record and record[name]["source"] != key:
        fail(f'the name "{name}" belongs to {record[name]["source"]}; pass another --name')
    if kind == "sample":
        image, copy = source.with_suffix(".png"), DOCS / f"{name}.png"
        if not image.is_file() or f'{SITE}/{name}.png' not in text:
            fail(f"a sample needs {image.name} and a link to {SITE}/{name}.png")
        if copy.exists() and not (name == known and old.get("kind") == "sample"):
            fail(f"{copy.name} is already in use")
    if known and old["kind"] == "sample" and (known != name or kind != "sample"):
        (DOCS / f"{known}.png").unlink(missing_ok=True)
    if known and known != name:
        (DOCS / f"{known}.html").unlink(missing_ok=True)
        del record[known]
        print(f"renamed: {known} -> {name} (the old address is gone)")
    title = title or old.get("title") or title_of(text)
    description = description or old.get("description") or meta_description(text)
    if not title:
        fail("the page has no <title>; pass --title")
    if not description:
        fail('pass --description "one sentence that says what the page is"')
    sha = fingerprint(source)
    entry = dict(old, kind=kind, title=title, description=" ".join(description.split()), source=key, sha256=sha,
                 stamp=STAMP, **origin(source))
    if "modified" not in entry or (old.get("sha256") != sha and not keep_date):
        entry["modified"] = datetime.datetime.fromtimestamp(source.stat().st_mtime).isoformat(timespec="minutes")
    DOCS.mkdir(exist_ok=True)
    (DOCS / f"{name}.html").write_text(stamp(text), encoding="utf-8")
    if kind == "sample":
        copy.write_bytes(image.read_bytes())
        entry["image_sha256"] = fingerprint(copy)
    else:
        entry.pop("image_sha256", None)
    record[name] = entry
    where = f'{entry["repo"]}@{entry["commit"]}' if entry["commit"] else key
    print(f"{SITE}/{name}.html  <-  {key}" + ("  (the source has uncommitted changes)" if entry["uncommitted"] else ""))
    return f"{name} from {where}"


def options(argv, names, switches):
    out, rest, i = {}, [], 0
    while i < len(argv):
        a = argv[i]
        if a in switches:
            out[a[2:].replace("-", "_")] = True
        elif a in names:
            if i + 1 >= len(argv):
                fail(f"{a} needs a value")
            out[a[2:]] = argv[i + 1]
            i += 1
        elif a.startswith("--"):
            fail(f"unknown option {a}")
        else:
            rest.append(a)
        i += 1
    return out, rest


def cmd_publish(argv):
    opts, files = options(argv, {"--name", "--kind", "--title", "--description"}, {"--all", "--keep-date", "--no-commit"})
    record = load()
    if opts.get("all"):
        if files or set(opts) - {"all", "keep_date", "no_commit"}:
            fail("--all takes no file, and only --keep-date and --no-commit beside it")
        behind = [n for n, e in sorted(record.items()) if state(n, e) not in ("current", "source missing")]
        missing = [n for n, e in sorted(record.items()) if state(n, e) == "source missing"]
        for n in missing:
            print(f"skipped {n}: its source {record[n]['source']} is not here")
        if not behind:
            print("every page is current")
        done = [publish_one(path_of(record[n]["source"]), record, keep_date=opts.get("keep_date")) for n in behind]
    else:
        if len(files) != 1:
            fail("give one file, or --all")
        done = [publish_one(pathlib.Path(files[0]), record, opts.get("name"), opts.get("kind"), opts.get("title"),
                            opts.get("description"), opts.get("keep_date"))]
    save(record)
    write_home(record)
    report_links(record)
    if done:
        commit("Publish " + "; ".join(done), opts.get("no_commit"))
    return 0


def cmd_status(argv):
    if argv:
        fail("status takes no argument")
    record, bad = load(), 0
    for name, entry in sorted(record.items()):
        s = state(name, entry)
        bad += s != "current"
        print(f"{s:<16} {name:<40} {entry['source']}")
    print("every page is current" if record and not bad else
          "nothing is published yet" if not record else
          f"{bad} of {len(record)} pages need attention: python3 site.py publish --all")
    dead = report_links(record)
    return 1 if bad or dead else 0


def cmd_remove(argv):
    opts, names = options(argv, set(), {"--no-commit"})
    record = load()
    if len(names) != 1 or re.sub(r"\.html$", "", names[0]) not in record:
        fail("give the name of one published page: " + ", ".join(sorted(record)))
    name = re.sub(r"\.html$", "", names[0])
    (DOCS / f"{name}.html").unlink(missing_ok=True)
    if record[name]["kind"] == "sample":
        (DOCS / f"{name}.png").unlink(missing_ok=True)
    del record[name]
    save(record)
    write_home(record)
    print(f"removed {SITE}/{name}.html")
    commit(f"Remove {name}", opts.get("no_commit"))
    return 0


def cmd_home(argv):
    opts, rest = options(argv, set(), {"--no-commit"})
    if rest:
        fail("home takes no argument")
    write_home(load())
    print(f"wrote docs/{HOME}.html")
    commit("Write the homepage again", opts.get("no_commit"))
    return 0


def main(argv):
    commands = {"publish": cmd_publish, "status": cmd_status, "remove": cmd_remove, "home": cmd_home}
    if not argv or argv[0] not in commands:
        print(__doc__)
        return 2
    return commands[argv[0]](argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
