# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import re
from pathlib import Path

DOCS_DIR = Path(__file__).parent.resolve()  # docs/source
REPO = DOCS_DIR.parent.parent  # repository root


def _version():
    text = (REPO / "faradeye" / "__init__.py").read_text(encoding="utf-8")
    m = re.search(r'__version__\s*=\s*["\']([^"\']+)["\']', text)
    return m.group(1) if m else "unknown"


# -- Project information -----------------------------------------------------

project = "FaradEye"
copyright = "%Y, Mohamoud Ali (FaradEye) and Drew Maatman (KiPI)"
author = "Mohamoud Ali"
release = _version()
version = release


# -- General configuration ---------------------------------------------------

extensions = [
    "myst_parser",
    "sphinx_design",
    "sphinx_copybutton",
]


myst_enable_extensions = [
    "colon_fence",  # ::: fences for admonitions and grids
    "deflist",
    "attrs_inline",
    "substitution",
]
myst_heading_anchors = 3  # [text](#heading-slug) links, as on GitHub
myst_substitutions = {"release": release}

source_suffix = {".md": "markdown", ".rst": "restructuredtext"}
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]
templates_path = ["_templates"]

copybutton_prompt_text = r"\$ |PS> "
copybutton_prompt_is_regexp = True


# -- HTML output -------------------------------------------------------------

html_theme = "pydata_sphinx_theme"
html_title = f"FaradEye {release}"
html_favicon = "../../faradeye/resources/faradeye_48.png"
html_static_path = ["_static"]
html_css_files = ["custom.css"]

html_theme_options = {
    "logo": {"text": "FaradEye",
             "image_light": "_static/logo/faradeye_mark_on_light.svg",
             "image_dark": "_static/logo/faradeye_mark_on_dark.svg"},
    "navigation_depth": 3,
    "show_toc_level": 2,
    "show_nav_level": 1,
    "header_links_before_dropdown": 6,
    "navbar_align": "left",
    "use_edit_page_button": True,
    "icon_links": [
        {
            "name": "GitHub",
            "url": "https://github.com/MohamoudAli12/FaradEye",
            "icon": "fa-brands fa-github",
        }
    ],
    "footer_start": ["copyright"],
    "footer_end": ["sphinx-version"],
}
html_context = {
    "github_user": "MohamoudAli12",
    "github_repo": "FaradEye",
    "github_version": "main",
    "doc_path": "docs/source",
}
# Pages that are short enough not to need the right-hand "On this page" bar.
html_sidebars = {
    "index": [],
}
