# AGENTS.md — working on the Faust documentation

This repository is the source of <https://faustdoc.grame.fr>, built with
mkdocs. Rules for coding agents (and humans in a hurry). The `README.md`
gives the same procedure in short; `make help` lists the targets.

## General rules

- The published site is the `docs/` folder at the root, **committed in this
  repository**: GitHub Pages serves it from `master`. Nothing is built at
  deployment, so a change to a source shows on the site only after
  `make build` and a commit of `docs/`.
- Never edit `docs/` by hand: it is the output of `make build`
  (`site_dir: ../docs` in `mkdocs/mkdocs.yml`).
- Never delete `docs/CNAME`: the site needs it. `make build` restores it with
  `git checkout docs/CNAME`; if it is gone, run that command.
- Pushing to `master` publishes the site. Do not commit, push or download
  files without an explicit request.
- The hook `mkdocs/hooks/llms.py` writes, at each build, `llms.txt`,
  `llms-full.txt` and a Markdown copy of every page (`<page>/index.md`) for
  LLMs and coding agents. Its settings (summary, details, notes per page,
  optional sections) are under `extra: llms:` in `mkdocs/mkdocs.yml`; update a
  note there when a page changes its purpose. The same hook runs on
  faust.grame.fr.

## Where to edit

There are two kinds of pages under `mkdocs/docs/`:

| kind | edit | examples |
| :--- | :--- | :--- |
| written by hand | the file in `mkdocs/docs/` itself | `manual/architectures.md`, `manual/embedding.md`, `manual/community.md`, `manual/remote.md`, `manual/soundfiles.md`, `about.md`, `index.md` |
| generated from `src/` | the file in `src/`, never its copy in `mkdocs/docs/` | `src/manual/*.md` (syntax, compiler, quick-start, midi, osc, http, faq, errors, optimizing, introduction, tools, llm), `src/tutorials/*.md`, `src/workshops/*.md` |
| generated from the Faust distribution | nothing here: change Faust, then rebuild | `manual/options.md` (from `faust --help`), the faust2xxx part of `manual/tools.md` (from `faust/tools/faust2appls`), `src/examples/*.md` and `mkdocs/docs/examples/` (from `faust/examples`), `rsrc/examples.zip` |

`make md` turns each `src/<path>.md` into `mkdocs/docs/<path>.md` through
`scripts/faustcode.awk`: every Faust code block becomes a `<faust-editor>`
with a block diagram, whose `.dsp` and `.svg` go in an `exfaust<N>/` folder
next to the page (`make svg` draws them). These copies are ignored by git
(`.gitignore`) and rewritten whenever their source is newer, so an edit made
to a copy is lost at the next build. A page with a source in `src/` must
never have a tracked copy in `mkdocs/docs/`: when you add a file to `src/`,
add its copy to `.gitignore` as well.

A new page must also be added to `nav:` in `mkdocs/mkdocs.yml`, and, if it
deserves one, a note under `extra: llms: notes:`.

## Prerequisites

- mkdocs and its plugins: `make install` (mkdocs 1.5.3, markdown-include,
  mkdocs-bootswatch, python-markdown-math).
- A `faust` compiler in the `PATH` (for `options.md` and the block diagrams)
  and a Faust source tree in `./faust` (ignored by git; change it with
  `make FAUSTDIR=...`) for the examples and the tools page. Both should be
  the current Faust version: an older or newer one changes `options.md`, the
  tools page and the examples.
- `make dependencies` (run by `make build`) downloads into `mkdocs/docs/js/`
  and `mkdocs/docs/css/` the highlight.js, faust-web-component and MathJax
  files when they are missing. They stay untracked.

## Preview

```sh
make serve                                         # http://localhost:8000
cd mkdocs && python3 -m mkdocs serve -a localhost:8002   # when 8000 is taken (faustwebsite)
```

`make serve` shows the pages as they are in `mkdocs/docs/`: after editing a
file in `src/`, run `make md` (and `make svg` if a code block changed) to see
the change.

## Publishing

1. Edit the sources (see "Where to edit") and check them with the preview.
2. Commit the sources, with a message that says what changed
   (`Document X in Y`, `Using LLMs: ...`). Stage by path, never `git add -A`
   or `git commit -a`: the tree holds untracked local files
   (`mkdocs/docs/js/`, build products of `quick-reference/tools/rail-src/`,
   `mkdocs/mkdocs`).
3. Run `make build`. It runs `make all` (examples, md, qref, options, tools,
   svg), `make dependencies`, then `mkdocs build` into `docs/`, then restores
   `docs/CNAME`.
4. Read `git status` and `git diff --stat` before committing:
   - expected: `docs/` (the changed pages, `docs/llms-full.txt`,
     `docs/search/search_index.json`, `docs/sitemap.xml.gz`, often
     `docs/index.html`);
   - unexpected: changes to `manual/options.md`, `manual/tools.md` or
     the examples come from the Faust version in the `PATH` or in `./faust`,
     not from your edit. Report them; do not commit them along unless the
     maintainer agrees;
   - `docs/CNAME` must not appear as deleted.
5. Commit `docs/` alone (`git add docs`), titled `Regenerated.`, as in the
   history: one commit for the sources, one for the generated site.
6. Push to `master` only when asked. The site updates within a few minutes;
   check the page on <https://faustdoc.grame.fr>.

## Other targets

- `make qref` builds the quick reference (LaTeX, in `quick-reference/`; it
  builds the `rail` tool on demand). `docs/qreference/` is ignored.
- `make exlist` prints the `nav:` lines of the examples, to paste into
  `mkdocs/mkdocs.yml` when an example folder is added to Faust.
- `make clean` deletes the generated pages, examples and diagrams.
