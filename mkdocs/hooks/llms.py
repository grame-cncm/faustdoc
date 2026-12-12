"""
MkDocs hook: Markdown for LLMs and coding agents (https://llmstxt.org).

After the build, the site gets:

  /llms.txt              title, summary, then one link per page of the nav, by section,
                         each to the Markdown version of the page, with a one-line note
  /llms-full.txt         every page of the nav in Markdown, in nav order
  /<page>/index.md       the Markdown version of each page, next to its index.html

The Markdown is cleaned for machines: the interactive Faust examples
(<faust-editor><!-- code --></faust-editor>, faust-run blocks) become ```faust code
blocks, Markdown includes are resolved (*.md) or dropped (scripts), and relative links
become absolute URLs.

Configured in mkdocs.yml:

  hooks:
    - hooks/llms.py
  extra:
    llms:
      url: https://faust.grame.fr          # base URL of the deployed site (required)
      summary: one sentence                 # the "> " line of llms.txt
      details: |                            # free Markdown after the summary (optional)
        ...
      optional: [Projects, community/press.md]  # nav sections, pages or titles listed
                                            # under "## Optional"
      notes:                                # note of an entry, instead of the first
        community/help.md: ...              # sentence of the page (key: page or URL)
      full_exclude: [community/news.md]     # pages left out of llms-full.txt
      exclude: [licence.md]                 # pages left out of everything

Only the standard library and MkDocs are used, so the hook needs no extra package.
"""

import os
import re
import posixpath

_pages = {}  # src path -> dict(title, url, markdown)

FAUST_RUN = re.compile(r"<!--\s*faust-run\s*-->(.*?)<!--\s*/faust-run\s*-->", re.S)
FAUST_EDITOR = re.compile(r"<faust-(?:editor|widget)[^>]*>\s*<!--(.*?)-->\s*</faust-(?:editor|widget)>", re.S)
INCLUDE = re.compile(r"\{!\s*(.+?)\s*!\}")
LINK = re.compile(r"(\]\()([^)\s]+)(\))")
HTML_TAG = re.compile(r"<[^>]+>")


def _conf(config):
    return (config.get("extra") or {}).get("llms") or {}


def _base(config):
    return _conf(config).get("url", "").rstrip("/")


def _md_url(base, page_url):
    # page.url is "" for the home page, "dir/" for directory URLs, "file.html" otherwise
    if page_url == "" or page_url.endswith("/"):
        return f"{base}/{page_url}index.md"
    return f"{base}/{page_url}.md"


def _faust_code(block):
    m = FAUST_EDITOR.search(block)
    if not m:
        return block
    code = m.group(1).strip("\n")
    return f"```faust\n{code}\n```"


def _clean(markdown, page, config):
    base_path = config["docs_dir"]
    ext_conf = (config.get("mdx_configs") or {}).get("markdown_include.include") or {}
    if ext_conf.get("base_path"):
        base_path = os.path.normpath(os.path.join(os.path.dirname(config["config_file_path"]),
                                                  ext_conf["base_path"]))

    def include(m):
        name = m.group(1)
        if not name.endswith(".md"):
            return ""
        path = os.path.join(base_path, name)
        try:
            with open(path, encoding="utf-8") as f:
                return f.read()
        except OSError:
            return ""

    md = INCLUDE.sub(include, markdown)
    md = FAUST_RUN.sub(lambda m: _faust_code(m.group(1)), md)
    md = FAUST_EDITOR.sub(lambda m: f"```faust\n{m.group(1).strip(chr(10))}\n```", md)

    base = _base(config)
    src_dir = posixpath.dirname(page.file.src_uri)
    page_dir = page.url if page.url.endswith("/") or page.url == "" else posixpath.dirname(page.url) + "/"

    def link(m):
        target = m.group(2)
        if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#") or target.startswith("//"):
            return m.group(0)
        path, _, anchor = target.partition("#")
        anchor = "#" + anchor if anchor else ""
        if path.startswith("/"):
            return f"{m.group(1)}{base}{path}{anchor}{m.group(3)}"
        if path.endswith(".md"):
            src = posixpath.normpath(posixpath.join(src_dir, path))
            stem = src[:-3]
            url = "" if stem == "index" else (stem[:-5] if stem.endswith("/index") else stem) + "/"
            return f"{m.group(1)}{base}/{url}{anchor}{m.group(3)}"
        return f"{m.group(1)}{base}/{posixpath.normpath(posixpath.join(page_dir, path))}{anchor}{m.group(3)}"

    return LINK.sub(link, md).strip() + "\n"


def _note(markdown, limit=180):
    """First sentence of the first prose paragraph, as plain text."""
    md = re.sub(r"```.*?```", "", markdown, flags=re.S)
    for para in re.split(r"\n\s*\n", md):
        p = para.strip()
        if not p or p.startswith(("#", "<", "|", "-", "*", "!", ">", "[!", "{")):
            continue
        text = HTML_TAG.sub("", p)
        text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
        text = re.sub(r"[*_`]+", "", text)
        text = " ".join(text.split())
        if len(text) < 20:
            continue
        m = re.match(r"(.+?[.!?])(\s|$)", text)
        if m and len(m.group(1)) <= limit:
            return m.group(1)
        return text[:limit].rsplit(" ", 1)[0] + "..."
    # no prose (a page of examples, for instance): list its sections
    heads = re.findall(r"^##\s+(.+?)\s*#*\s*$", md, flags=re.M)
    if heads:
        shown = ", ".join(heads[:8])
        return f"{len(heads)} sections: {shown}" + (", ..." if len(heads) > 8 else "")
    return ""


def on_page_markdown(markdown, page, config, files, **kwargs):
    if _base(config):
        _pages[page.file.src_uri] = {
            "title": page.title or page.file.src_uri,
            "url": page.url,
            "markdown": _clean(markdown, page, config),
        }
    return markdown


def _walk(items, base, out, depth=0, section=None):
    """Nav -> list of (section, title, url, src or None)."""
    for item in items or []:
        if isinstance(item, str):
            out.append((section, None, None, item))
            continue
        for title, value in item.items():
            if isinstance(value, list):
                _walk(value, base, out, depth + 1, title.strip() if depth == 0 else section)
            elif isinstance(value, str) and value.endswith(".md"):
                out.append((section or title.strip(), title.strip(), None, value))
            else:
                out.append((section or title.strip(), title.strip(), value, None))
    return out


def on_post_build(config, **kwargs):
    conf = _conf(config)
    base = _base(config)
    if not base:
        return
    site_dir = config["site_dir"]
    exclude = set(conf.get("exclude") or [])
    full_exclude = set(conf.get("full_exclude") or []) | exclude
    optional = set(conf.get("optional") or [])

    # Markdown version of every page
    for src, p in _pages.items():
        if src in exclude:
            continue
        url = p["url"]
        rel = (url + "index.md") if (url == "" or url.endswith("/")) else (url + ".md")
        path = os.path.join(site_dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(p["markdown"])

    # llms.txt
    entries = _walk(config.get("nav") or [], base, [])
    lines = [f"# {config.get('site_name', '')}", ""]
    if conf.get("summary"):
        lines += [f"> {conf['summary'].strip()}", ""]
    if conf.get("details"):
        lines += [conf["details"].strip(), ""]
    sections, order, extra = {}, [], []
    for section, title, url, src in entries:
        key = section or "Pages"
        if key not in sections:
            sections[key] = []
            order.append(key)
        if src:
            if src in exclude or src not in _pages:
                continue
            p = _pages[src]
            note = conf.get("notes", {}).get(src) or _note(p["markdown"])
            line = f"- [{title or p['title']}]({_md_url(base, p['url'])})" + (f": {note}" if note else "")
        elif url:
            note = conf.get("notes", {}).get(url)
            if not re.match(r"^[a-z]+://", url):
                url = f"{base}/{url.lstrip('/')}"
            line = f"- [{title}]({url})" + (f": {note}" if note else "")
        else:
            continue
        # optional: a nav section, a page (src) or an entry title
        if key in optional or src in optional or title in optional:
            extra.append(line)
        else:
            sections[key].append(line)
    for key in order:
        if sections[key]:
            lines += [f"## {key}", ""] + sections[key] + [""]
    if extra:
        lines += ["## Optional", ""] + extra + [""]
    with open(os.path.join(site_dir, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines).rstrip() + "\n")

    # llms-full.txt, in nav order
    full = [f"# {config.get('site_name', '')}", ""]
    if conf.get("summary"):
        full += [f"> {conf['summary'].strip()}", ""]
    seen = set()
    for _, title, _, src in entries:
        if not src or src in full_exclude or src in seen or src not in _pages:
            continue
        seen.add(src)
        p = _pages[src]
        full += ["", "---", "", f"Source: {_md_url(base, p['url'])}", "", p["markdown"]]
    with open(os.path.join(site_dir, "llms-full.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(full).rstrip() + "\n")
