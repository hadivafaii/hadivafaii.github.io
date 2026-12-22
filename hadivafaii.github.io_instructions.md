# hadivafaii.github.io instructions

This repo is the public site <https://hadivafaii.github.io>. `README.md` has the commands
and the address rule. This file has the rules for agents. Hadi is referred to in the third
person.

## Rules

- **This is where Hadi's HTML pages are published** (since Dec 6, 2026): results summaries,
  meeting summaries, literature reviews and the like. Never publish one as a Claude
  artifact. claude.ai asks the reader before it opens any link in an artifact.
- **Everything here is public.** The repo is public and GitHub Pages serves `docs/` to
  anyone. Publish a page only when Hadi asks for it, or when the project's own
  instructions say that the page is published here.
- **Publish again after every change to a page that is already here** (Hadi, Dec 9 and Dec 10, 2026). Whenever
  Hadi asks for a change to an existing HTML page, rebuild it, commit its source and publish it again in
  the same turn, without asking, so that he can check the change online and never has to open the
  local file. A published page is never left behind its source.
- **Never edit a file in `docs/` by hand.** Change the source where it lives, rebuild it
  there, and run `python3 site.py publish <built file>`. A hand edit is overwritten by the
  next publish, and `status` cannot see it.
- **Commit the source before publishing it.** `pages.json` records the source's commit, so
  the published copy can be traced back. The tool says so when the source has uncommitted
  changes.
- **A page's address does not change.** Other pages and people link to it. Rename a page
  only when Hadi asks, and tell him the old address stops working.
- **Link another page by its full address:** `https://hadivafaii.github.io/NAME.html`, then
  `#key` for a tab of a review and `#key/id` for a place in that tab (`README.md`, "Links
  between pages"). `status` lists every such link that leads nowhere. A dead link is fixed
  in the source of the page that holds it.
- **Run `python3 site.py status` before you say a page is published**, and report its
  result. After a push, the page is live about a minute later; open it to confirm.
- **A change to the button or the tag** that `site.py` adds to every copy needs `STAMP`
  raised by one, then `python3 site.py publish --all`.
- **The list of pages in `README.md` is written by `site.py`,** between its two markers, in the
  order of the homepage. Never edit it by hand: change `pages.json` or publish, and the tool
  writes it again. It is the one list of what is on the site, so other repos link to it
  and do not keep a list of their own.
- **The homepage's pictures come from `icon/`.** To change one, replace `icon/icon.png` (the
  tab icon) or `icon/icon_full.png` (the picture at the top left) and run
  `python3 site.py home`. Never edit the scaled copies in `docs/`.
- **On a meeting page here a reader can only tick a todo.** The tick stays in that reader's
  browser, and nobody else sees it (Dec 21, 2026). The whole list stays editable when the
  page is open as a file.

## Git

This folder sits beside the three workspaces and follows their git setup. Its history is
in `~/.git-histories/hadivafaii/hadivafaii.github.io.git` on the commit laptop, and `.git`
here is a one-line pointer to it. Only the commit laptop commits and pushes, so `publish`
works only there. On another laptop, edit the sources and leave the publish to the commit
laptop. Never create a `.git` folder inside this Drive folder. The repo has one branch,
`main`.
