# hadivafaii.github.io

Hadi Vafaii's published HTML pages: <https://hadivafaii.github.io/artifacts.html>.

The pages are results summaries, meeting summaries and literature reviews. Each one is
built somewhere else, in the repo or folder where its work lives. This repo holds a copy
of each built page in `docs/`, which GitHub Pages serves, and the tool that makes the
copies. Nobody edits a copy.

## Commands

Run them from this folder.

```bash
python3 site.py publish <built file>     # publish a page, or publish it again after a change
python3 site.py status                   # which pages are behind their source
python3 site.py publish --all            # publish every page that is behind
python3 site.py remove <name>            # take a page down
```

`publish` copies the file to `docs/`, writes the homepage again, commits and pushes. The
page is live about a minute later.

## Addresses

A page's address is `https://hadivafaii.github.io/NAME.html`.

| The built file | NAME | Example |
|---|---|---|
| a file of its own | the file's name | `2026-11-29_hadi_utkarsh_tejas.html` |
| `site.html` of a review | the folder's name without `html-` | `html-litrev-genwm/site.html` → `litrev-genwm` |
| `site.html` of a results summary | `results-` and the repo's name | `diffusion-planning` → `results-diffusion-planning` |

`--name` sets another name on the first publish, and the tool remembers it. The first
publish also needs `--description "..."`, one sentence that says what the page is. The
homepage shows it. `--kind` (`results`, `meeting` or `review`) and `--title` override what
the tool reads from the page.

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
| `site.py` | The tool. Python's standard library only. |
| `pages.json` | The record of published pages. The tool writes it. Edit it by hand only to change a title or a description, then run `python3 site.py home`. |
| `docs/` | The site as served: one file per page, `artifacts.html` (the homepage), and `index.html`, which leads to the homepage. |
