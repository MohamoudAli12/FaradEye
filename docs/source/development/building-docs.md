# Building these docs

The documentation is a [Sphinx](https://www.sphinx-doc.org) site written in Markdown
([MyST](https://myst-parser.readthedocs.io)) with the
[PyData theme](https://pydata-sphinx-theme.readthedocs.io). Its source is in `docs/source/`,
and every push to `main` publishes it to <https://mohamoudali12.github.io/FaradEye/>
(`.github/workflows/docs.yml`), which is what FaradEye's **Help** button opens.

## Build

From the repository root:

```sh
uv sync --group docs                                  # Sphinx, MyST, the theme and extensions
uv run sphinx-build -b html docs/source docs/build/html
```

Then open `docs/build/html/index.html`. Or, from `docs/`:

```sh
uv run make html          # same build
uv run make livehtml      # live preview at http://127.0.0.1:8000, rebuilt on every save
uv run make clean         # start over
```

Add `-W --keep-going` to `sphinx-build` (or `SPHINXOPTS="-W --keep-going"` to `make`) to
turn warnings, such as a broken cross-reference, into errors.

## Layout

The site follows the [Diátaxis](https://diataxis.fr/) split. Put a page in the folder that
matches what its reader is doing, not what it is about:

| Folder | Reader is | A page here |
|---|---|---|
| `source/tutorials/` | Learning, on an example | Takes them from nothing to a result, step by step, with no choices to make |
| `source/how-to/` | Doing a job on their own board | Starts from a goal and gives the shortest reliable route to it |
| `source/reference/` | Looking something up | Describes, completely and neutrally, with no instructions |
| `source/explanation/` | Trying to understand | Discusses why: physics, methods, limits |
| `source/development/` | Working on FaradEye | Principles and pointers into the code |

Each folder's `index.md` has the `toctree` that lists its pages; a new page must be added there
to appear in the navigation. `source/images/` holds the screenshots (shared with the README),
and `source/_static/custom.css` the theme tweaks for tables, inline SVG diagrams and equations.

## Shared files

Some content lives once and is read from elsewhere:

- **Screenshots**: `source/images/`. Pages refer to `/images/<name>.png`; the README uses
  the same files by their full `raw.githubusercontent.com` address, so they show on PyPI.
- **Changelog** and **research notes**: included from `docs/CHANGELOG.md` and
  `docs/research.md`.
- **Version**: read from `faradeye/__init__.py`.

## Writing rules

- **Say why, point to what.** The app's tooltips and the code are the source of truth for
  exact fields, defaults and lists. A page explains what a thing is for and when to use it,
  and points to where the details live; it does not copy a roster that the next release will
  change.
- **One home per fact.** If two pages need the same fact, one states it and the other links.
- **Screenshots** are taken in the dark theme, at the window's real size on a high-DPI screen,
  from the examples in `examples/`, so anyone can reproduce them. Name them after what they
  show (`dc-voltage.png`), not where they are used.

## Writing tips

- Cross-reference a section by its label: `` {ref}`text <dc-howto>` ``. Labels are written
  as `(dc-howto)=` on the line before a heading. A page: `` {doc}`/how-to/dc-drop` ``.
- Notes and warnings: `:::{tip}` … `:::`, `:::{warning}` … `:::`.
- PASS/FAIL badges: `` {bdg-success}`PASS` ``, `` {bdg-danger}`FAIL` ``.
- Keys: `` {kbd}`Ctrl+1` ``.
