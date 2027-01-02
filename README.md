# hadivafaii.github.io

Hadi Vafaii's published HTML pages: <https://hadivafaii.github.io/artifacts.html>.

This is where Hadi's HTML pages are published. They are no longer published as Claude
artifacts, because claude.ai asks the reader before it opens any link in one.

The pages are results summaries, meeting summaries and literature reviews. Each one is
built somewhere else, in the repo or folder where its work lives. This repo holds a copy
of each built page in `docs/`, which GitHub Pages serves, and the tool that makes the
copies. Nobody edits a copy.

## Pages

Every page on the site, in the order of the homepage: by kind, and within a kind the page
whose content changed last comes first. `site.py` writes this list from `pages.json` whenever
it writes the homepage, so do not edit it here. Sources are paths from the folder that holds
Hadi's workspaces.

<!-- pages: site.py writes this list, do not edit it -->
**Results summaries**

| Page | What it is | Last changed | Source |
|---|---|---|---|
| [Joining short episodes into long plans](https://hadivafaii.github.io/results-diffusion-search.html) | Joining short training episodes into long plans by a route through the training frames, by search over many varied plans and by practice in a learned world model, on images of three mazes, with further tests on a puzzle of handwritten digits and on Push-T: the final results. | Jan 2, 2027 | `proj-hsc/code/diffusion-search/results/html-summary/site.html` |
| [The Push-T family](https://hadivafaii.github.io/results-push-t-family.html) | A guide to the Push-T simulators: how the published simulator behaves, how our version makes walls stop the pusher and the T, and which tasks, data and choices the family rests on. | Dec 27, 2026 | `proj-hsc/code/push-t-family/results/html-summary/site.html` |
| [Value iteration on a frozen LeWM](https://hadivafaii.github.io/results-lewm-value-iter.html) | Planning with a frozen LeWM world model on Push-T by value iteration on a graph of its latent states, against LeWM's own planner and a planner that shortens its plans: the results so far. | Dec 25, 2026 | `proj-hsc/code/lewm-value-iter/results/html-summary/site.html` |
| [Diffusion against JEPA](https://hadivafaii.github.io/results-diffusion-planning.html) | Planning with video diffusion against planning with a JEPA world model, trained on the same data and scored by the same test: the final results. | Dec 25, 2026 | `proj-hsc/code/diffusion-planning/results/html-summary/site.html` |
| [T-Gate introduction](https://hadivafaii.github.io/dataset-t-gate.html) | An introduction to the T-Gate dataset, a planning task in which one small visual detail decides which of two routes works: why it exists, how it was made, and what the first results say. | Dec 14, 2026 | `proj-hsc/code/diffusion-planning/results/html-tgate-intro/index.html` |

**Literature reviews**

| Page | What it is | Last changed | Source |
|---|---|---|---|
| [JEPA world models that plan](https://hadivafaii.github.io/litrev-jepawm.html) | A review of 178 papers on planning with joint-embedding world models, with an interactive TwoRoom comparison of graph costs, waypoints and value iteration. | Jan 1, 2027 | `proj-hsc/html/html-jepa-marathon/site.html` |
| [Generative world models and planners](https://hadivafaii.github.io/litrev-genwm.html) | 318 papers on world models and planners that generate observations, and when they beat models that predict only in a latent space. | Jan 1, 2027 | `proj-hsc/html/html-litrev-genwm/site.html` |
| [Planning with world models](https://hadivafaii.github.io/tutorial-planning.html) | Learn how planners use world models, try interactive demos and compare Push-T results across evaluation protocols. | Dec 28, 2026 | `proj-hsc/html/html-litrev-planning/site.html` |
| [Clone-structured causal graph (CSCG): a tutorial](https://hadivafaii.github.io/tutorial-cscg.html) | How a clone-structured causal graph uses memory to tell identical observations apart, learn a map and plan a route. | Dec 14, 2026 | `proj-hsc/html/html-tutorial-cscg/site.html` |

**Meeting summaries**

| Page | What it is | Last changed | Source |
|---|---|---|---|
| [Sunday research meeting, Dec 20, 2026](https://hadivafaii.github.io/2026-12-20_hadi_utkarsh_tejas.html) | Iterative inference and looped transformers: the todos for the week, the four problems the meeting left open, what was said, and working notes on each problem. | Dec 23, 2026 | `proj-gra/proj-gra-transcripts/sunday-meetings/2026-12-20_hadi_utkarsh_tejas.html` |
| [Sunday research meeting, Nov 29, 2026](https://hadivafaii.github.io/2026-11-29_hadi_utkarsh_tejas.html) | Frontier models and world models on one planning benchmark: the todos for the week, the four problems the meeting left open, and what was said. | Dec 14, 2026 | `proj-gra/proj-gra-transcripts/sunday-meetings/2026-11-29_hadi_utkarsh_tejas.html` |
| [Sunday research meeting, Nov 22, 2026](https://hadivafaii.github.io/2026-11-22_hadi_utkarsh_tejas.html) | Planning benchmarks, structured world models and large pretrained models: the todos for the week, the six problems the meeting left open, and what was said. | Dec 14, 2026 | `proj-gra/proj-gra-transcripts/sunday-meetings/2026-11-22_hadi_utkarsh_tejas.html` |
<!-- /pages -->

## Commands

Run them from this folder.

```bash
python3 site.py publish <built file>     # publish a page, or publish it again after a change
python3 site.py status                   # which pages are behind their source, and which links between pages lead nowhere
python3 site.py publish --all            # publish every page that is behind
python3 site.py remove <name>            # take a page down
python3 site.py home                     # write the homepage and the list above again
```

`publish` copies the file to `docs/`, writes the homepage and the list above again, commits and pushes. The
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
artifact. A review writes the place into the address after every click on a tab or a chapter,
so the address bar always holds a link to where the reader is. The form `#key--id`, which these
addresses had on claude.ai, is no longer read.

## The homepage

`artifacts.html` is laid out like the pages it lists. A column at the left holds the picture
(a link back to the top), one sentence that says what the site is (`ABOUT` in `site.py`), and
the contents: the three kinds, each with its mark and short links to its pages. The main column
lists the pages under their kind, each with its sentence and the day its content last changed.
It shows the first two of each kind in the current sort order, and a button under them shows the
rest (`TOP` in `site.py` sets the number). The column at the left always lists every page.
In both lists a page's title uses the opening tab's colour, with its icon before the title
and a small raised ↗ after it.
The tool reads it from the page's copy in `docs/`, so a page whose icon changes shows the new
one at its next publish.
Both lists sort by that day or by name. On a narrow screen the column moves to the top and
keeps the picture and the sentence only.

The round button at the bottom left shares the reader's System, Light or Dark setting with
the published pages. The homepage build inlines `theme-control.html`, the site's copy of
html-maker's `assets/kit/theme-control.html`.

The picture and the icon in the browser tab are scaled copies of `icon/icon_full.png` and
`icon/icon.png`. The tool makes a copy again when its original is newer, which needs Pillow
(`python3 -m pip install pillow`).

## How drift is caught

`pages.json` records each page's source file, the commit of the source at the last
publish, and a fingerprint of the file. `status` compares every source with its
fingerprint and lists the pages whose source changed since. Sources are stored relative
to the folder that holds this repo, so `status` works on any laptop that has the
workspaces.

## What the tool adds to a copy

The tool adds a tag that keeps search engines from listing the page and a round Home button
at the top left. The button's styles also put the theme control at the bottom left, with
Glossary just to its right. The theme menu opens upward.

## Files

| File | What it is |
|---|---|
| `site.py` | The tool. Python's standard library, and Pillow when a picture in `icon/` changed. |
| `pages.json` | The record of published pages. The tool writes it. Edit it by hand only to change a title, a description or the day a page's content last changed (`modified`), then run `python3 site.py home`. |
| `icon/` | The originals of the homepage's picture (`icon_full.png`) and tab icon (`icon.png`), and other pictures of Hadi's. |
| `docs/` | The site as served: one file per page, `artifacts.html` (the homepage), the two scaled pictures, and `index.html`, which leads to the homepage. |
