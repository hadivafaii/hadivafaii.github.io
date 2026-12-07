# hadivafaii.github.io

Hadi Vafaii's published HTML pages: <https://hadivafaii.github.io/artifacts.html>.

This is where Hadi's HTML pages are published. They are no longer published as Claude
artifacts, because claude.ai asks the reader before it opens any link in one.

The pages are results summaries, meeting summaries and literature reviews. Each one is
built somewhere else, in the repo or folder where its work lives. This repo holds a copy
of each built page in `docs/`, which GitHub Pages serves, and the tool that makes the
copies. Nobody edits a copy.

## Commands

Run them from this folder.

```bash
python3 site.py publish <built file>     # publish a page, or publish it again after a change
python3 site.py status                   # which pages are behind their source, and which links between pages lead nowhere
python3 site.py publish --all            # publish every page that is behind
python3 site.py remove <name>            # take a page down
python3 site.py home                     # write the homepage again
```

`publish` copies the file to `docs/`, writes the homepage again, commits and pushes. The
page is live about a minute later. The homepage shows the day each page's content last
changed, which is the day its source file was written. Add `--keep-date` to a publish that
changes how a page is built and not what it says, such as a newer kit.

## Addresses

A page's address is `https://hadivafaii.github.io/NAME.html`.

| The built file | NAME | Example |
|---|---|---|
| a file of its own | the file's name | `2026-11-29_hadi_utkarsh_tejas.html` |
| `site.html` of a review | the folder's name without `html-` | `html-litrev-genwm/site.html` → `litrev-genwm` |
| `site.html` of a results summary | `results-` and the repo's name | `diffusion-planning` → `results-diffusion-planning` |

`--name` sets another name on the first publish, and the tool remembers it
(`dataset-t-gate` and `tutorial-planning` were named this way). The first
publish also needs `--description "..."`, one sentence that says what the page is. The
homepage shows it. `--kind` (`results`, `meeting` or `review`) and `--title` override what
the tool reads from the page.

## Links between pages

A link from one published page to another is the full address, with the place after `#`:

| Address | Opens |
|---|---|
| `NAME.html` | the page, or the first tab of a review |
| `NAME.html#id` | a place in a page that is one file, such as a meeting summary |
| `NAME.html#key` | the tab `key` of a review or a results summary |
| `NAME.html#key/id` | the place `id` in that tab, such as `litrev-jepawm.html#fm/c8` |

Any of these can be sent to a colleague. `status` and `publish` follow every
such link in `docs/` and list the ones that lead nowhere, along with any link to a Claude
artifact. A review also still reads `#key--id`, the form these addresses had on claude.ai.

## The homepage

`artifacts.html` lists the pages under their kind, each with its sentence and the day its
content last changed, sorted by that day or by name. The picture at its top left and the
icon in the browser tab are scaled copies of `icon/icon_full.png` and `icon/icon.png`. The
tool makes a copy again when its original is newer, which needs Pillow
(`python3 -m pip install pillow`). The sentence under the picture is `ABOUT` in `site.py`.

## How drift is caught

`pages.json` records each page's source file, the commit of the source at the last
publish, and a fingerprint of the file. `status` compares every source with its
fingerprint and lists the pages whose source changed since. Sources are stored relative
to the folder that holds this repo, so `status` works on any laptop that has the
workspaces.

## What the tool adds to a copy

Two things, and nothing else: a tag that keeps search engines from listing the page, and
a round button at the bottom left that leads to the homepage.

## Files

| File | What it is |
|---|---|
| `site.py` | The tool. Python's standard library, and Pillow when a picture in `icon/` changed. |
| `pages.json` | The record of published pages. The tool writes it. Edit it by hand only to change a title, a description or the day a page's content last changed (`modified`), then run `python3 site.py home`. |
| `icon/` | The originals of the homepage's picture (`icon_full.png`) and tab icon (`icon.png`), and other pictures of Hadi's. |
| `docs/` | The site as served: one file per page, `artifacts.html` (the homepage), the two scaled pictures, and `index.html`, which leads to the homepage. |
