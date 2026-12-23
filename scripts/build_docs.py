"""Build the docs site into ./site.

Runs the latest Great Docs on the sources in docs-source/, copies its output
(docs-source/_site, which is ignored) to ./site, and points every image at the hosted
copies so ./site carries no image files of its own.

Great Docs only accepts a local file for the navbar logo (it copies it and builds
the favicons from it), so the HTML is rewritten after the build.

Great Docs imports the package to write llms-full.txt, and skips the file quietly
when it can't. gilguard is installed into the build environment for that, with
GILGUARD_ACTION=off because the build runs on a standard (GIL) interpreter.

Run it with a GitHub token; without one the anonymous API rate limit can silently cost
the site its version badge:
    GH_TOKEN=$(gh auth token) python3 scripts/build_docs.py
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / 'docs-source' / '_site'
SITE = ROOT / 'site'

CDN = 'https://mkennedy-shared.nyc3.digitaloceanspaces.com/github'
LOGO_LIGHT = f'{CDN}/gilguard-logo-light.png'
LOGO_DARK = f'{CDN}/gilguard-logo-dark.png'

# Copies Great Docs drops into the output that the rewritten pages no longer use.
UNUSED = ['assets', 'gilguard-logo-light.png', 'gilguard-logo-dark.png', 'build-timings.json']

# <img src="../gilguard-logo-light.png" ... class="navbar-logo light-content">
NAVBAR_LOGO = re.compile(r'<img src="[^"]*gilguard-logo-light\.png"([^>]*class="navbar-logo (light|dark)-content")')


def _rewrite(html: str) -> str:
    def repl(m: re.Match) -> str:
        url = LOGO_DARK if m.group(2) == 'dark' else LOGO_LIGHT
        return f'<img src="{url}"{m.group(1)}'

    # dark-mode-toggle.js resolves the dark logo next to the light one, so it lands on the CDN too.
    return NAVBAR_LOGO.sub(repl, html)


def append_user_guide(site: Path) -> int:
    """Add the user guide, the skill and llms-full.txt to llms.txt; return the number of guide pages.

    Great Docs 0.18.0 lists only the API reference there; the release after it should list the guide too.
    The pages, their order and their titles come from the sidebar it generated. Finding none is an error:
    the sidebar's format has changed.
    """
    llms = site / 'llms.txt'
    text = llms.read_text(encoding='utf-8')
    if '### User Guide' in text:
        print('llms.txt: Great Docs lists the user guide itself now, so append_user_guide() can go')
        return 0
    config = (ROOT / 'docs-source' / 'great-docs.yml').read_text(encoding='utf-8')
    site_url = re.search(r'(?m)^site_url:\s*["\']?([^"\'\s]+)', config)
    if site_url is None:
        raise SystemExit('llms.txt: great-docs.yml has no site_url, so there is no address to link the guide to')
    base = site_url[1]
    quarto = (ROOT / 'docs-source' / '_quarto' / 'default' / '_quarto.yml').read_text(encoding='utf-8')
    guide = re.search(r'(?ms)^ *- id: user-guide\n(.*?)(?=^ *- id: |\Z)', quarto)

    pages = 0
    loose: list[str] = []  # pages outside any section, such as the guide's index
    sections: list[str] = []
    section_indent = None
    entry = re.compile(r'^( *)- (?:section: (.+)|text: (.+)\n +href: (user-guide/\S+)\.qmd)$', re.MULTILINE)
    for m in entry.finditer(guide.group(1) if guide else ''):
        indent = len(m[1])
        title = (m[2] or m[3]).strip('"\'')
        if m[2]:
            section_indent = indent
            sections += ['', f'#### {title}', '']
            continue
        inside = section_indent is not None and indent > section_indent
        (sections if inside else loose).append(f'- [{title}]({base}{m[4]}.html)')
        pages += 1
    if pages == 0:
        raise SystemExit('llms.txt: no user guide pages found in the generated _quarto.yml; its format has changed')

    lines = ['### User Guide', *([''] if loose else []), *loose, *sections, '', '### Agent Skill and Full Context', '']
    lines.append(f'- [Agent Skill (SKILL.md)]({base}skill.md): how to use the package, in one page for AI agents')
    lines.append(
        f'- [Full Documentation (llms-full.txt)]({base}llms-full.txt): the API reference and guide in one file'
    )
    llms.write_text(text.rstrip() + '\n\n' + '\n'.join(lines) + '\n', encoding='utf-8')
    return pages


def main() -> int:
    env = {**os.environ, 'GILGUARD_ACTION': 'off'}
    cmd = [
        'uvx',
        '--python',
        '3.14',
        '--from',
        'great-docs@latest',
        '--with-editable',
        str(ROOT),
        'great-docs',
        'build',
        '--config',
        'docs-source/great-docs.yml',
    ]
    subprocess.run(cmd, cwd=ROOT, check=True, env=env)

    print(f'llms.txt: added {append_user_guide(BUILD)} user guide pages')

    if SITE.exists():
        shutil.rmtree(SITE)
    shutil.copytree(BUILD, SITE)

    for name in UNUSED:
        p = SITE / name
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()

    pages = list(SITE.rglob('*.html'))
    for page in pages:
        page.write_text(_rewrite(page.read_text(encoding='utf-8')), encoding='utf-8')

    # Fail loudly if anything still points at a file we removed.
    stale = re.compile(r'(src|href)="(?!https?:)[^"]*(gilguard-logo-(light|dark)\.png|assets/)')
    leftovers = [str(p.relative_to(SITE)) for p in pages if stale.search(p.read_text(encoding='utf-8'))]
    if leftovers:
        print('Pages still reference removed local images:', *leftovers, sep='\n  ', file=sys.stderr)
        return 1

    for required in ('llms.txt', 'llms-full.txt', 'skill.md'):
        if not (SITE / required).exists():
            print(f'Great Docs did not produce {required}', file=sys.stderr)
            return 1

    print(f'Site ready in {SITE.relative_to(ROOT)}/ ({len(pages)} pages)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
