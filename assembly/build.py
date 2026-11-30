"""Build the joined page: copy the spine and each section's latest page into one folder ready to publish.

Usage: python3 build.py OUT_DIR

Each section is copied from its owner's folder (read only; nothing there is changed). Two small scripts are added to the copy:
section.js at the top (it lets the page run inside the spine) and, until the owner moves the same lines into its own page,
the section's adapter.js from assembly/sections/<id>/ at the bottom. A page that already includes section.js gets neither.
A page with no <!doctype> gets a document skeleton, because a section is served as a plain file, not wrapped like an Artifact page.
"""
import glob, html, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PF = '/mnt/project-files'

# id: (source folder, files to leave out). Each owner keeps its folder in step with its published page.
SECTIONS = {
    # 'teaser': (f'{PF}/time-loop/00-teaser', ['roughcut']),   # left out (Sam, Oct 16 02:45: omit the intro video for now); adapter and credit (sources-panel/parked/) kept for its return
    'opening': (f'{PF}/butler-shooting/scene/page', ['*.glb', '*.py', 'fit.js', 'explore.html', 'PUBLISHED.md', 'trace_real.png']),   # its PUBLISHED.md lists the publish set
    'earbyarea': (f'{PF}/butler-shooting/infographics/00-face-map', ['*.py', '*.md', 'face_raw.png', 'proposal', 'proposal-template.html', 'stills', 'template*.html', 'tools', 'index-v*']),
    # 'margin': (f'{PF}/butler-shooting/infographics/02-speech', ['prep.py', 'track_raw.json', 'zones']),   # left out (Sam, Oct 17 21:22: skip "the bullet slipped between his ear and his skull"); spacer commented in spine/index.html, panel lines in sources-panel/parked/30-chances.md
    'ear': (f'{PF}/butler-shooting/infographics/01-ear-shot', ['build.py', 'template.html', '*.npz']),
    'target': (f'{PF}/butler-shooting/infographics/03-fire-while-turning', ['*.py', 'mock']),
    'chartminute': (f'{PF}/butler-shooting/open-questions/final-turn/page', ['speech_all.mp4', 'speech_all.webm', '*.py', 'template.html', 'data.json']),
    'bump': (f'{PF}/butler-shooting/infographics/04-the-bump', ['prep.py', 'raw']),
    'loop': (f'{PF}/time-loop/01-exhibits', ['*.py', '*.md', 'template*.html', 'frames.json', 'declutter', 'lines-*', 'butler-trump.*', 'rules-film.*']),   # the owner's unused clips (v27) stay out
    'loops': (f'{PF}/time-loop/03-loop-explainer', ['mock', 'tools', 'panels', 'README.md', '*.md', '*.png', '*.jpg']),   # The Loops: index.html and loop-1..4.webp only
}

# Small fixes the build applies to a copy until the owner makes them in its own page: id -> [(old, new)].
PATCHES = {}

SKELETON = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
            '<style>body { margin: 0; }</style></head><body>\n')


def sources_html():
    """The piece's sources panel, from sources-panel/*.md in file order. In each file a '## ' line names the chapter; the lines after it are
    credits, shown to every reader; lines after a 'Methodology:' line are method notes, gathered into one collapsed Methodology accordion
    (Sam, Oct 16: "we don't want to bother most readers with that")."""
    credits, method = [], []
    for f in sorted(glob.glob(f'{HERE}/sources-panel/*.md')):
        head, cred, meth, into = '', [], [], None
        for line in open(f, encoding='utf-8').read().splitlines():
            line = html.escape(line.strip(), quote=False)
            if line.startswith('## '):
                head, into = line[3:], cred
            elif line == 'Methodology:':
                into = meth
            elif line and into is not None:
                into.append(f'<p>{line}</p>')
        if cred:
            credits += [f'<h3>{head}</h3>'] + cred
        if meth:
            method += [f'<h3>{head}</h3>'] + meth
    out = credits
    if method:
        out += ['<details class="method"><summary>Methodology</summary>'] + method + ['</details>']
    return '\n'.join(out)


def build(out):
    os.makedirs(out, exist_ok=True)
    spine = open(f'{HERE}/spine/index.html', encoding='utf-8').read()
    spine = spine.replace('<!-- SOURCES -->', sources_html())
    open(f'{out}/index.html', 'w', encoding='utf-8').write(spine)
    for f in ('section.js', 'tokens.css'):
        shutil.copy(f'{HERE}/{f}', f'{out}/{f}')
    shutil.copy(f'{HERE}/spine/open.jpg', f'{out}/open.jpg')
    shutil.copytree(f'{HERE}/spine/cards', f'{out}/cards', dirs_exist_ok=True)   # the three question cards' stills (opening poster, broadcast fist frame, Groundhog Day alarm clock)   # the open screen's photograph, from design/snowfall-open/final
    for sid, (src, skip) in SECTIONS.items():
        dst = f'{out}/sections/{sid}'
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*skip, 'mock'))   # mock/: owners' review screenshots
        page = open(f'{dst}/index.html', encoding='utf-8').read()
        for f in skip:   # drop any <source> that points at a file left out
            page = re.sub(r'<source[^>]*src="%s"[^>]*>' % re.escape(f), '', page)
        for old, new in PATCHES.get(sid, []):
            if old in page:
                page = page.replace(old, new)
            else:
                print(f'note: patch for {sid} no longer matches; the owner may have fixed it')
        if not re.match(r'\s*<!doctype', page, re.I):
            page = SKELETON + page + '\n</body></html>\n'
        if 'section.js' not in page:
            # section.js goes first, before any of the page's own scripts
            page = re.sub(r'(<head[^>]*>)', r'\1<script src="../../section.js"></script>', page, count=1, flags=re.I)
            adapter = f'{HERE}/sections/{sid}/adapter.js'
            if os.path.exists(adapter):
                shutil.copy(adapter, f'{dst}/adapter.js')
                i = page.lower().rfind('</body>')
                page = page[:i] + '<script src="adapter.js"></script>\n' + page[i:] if i >= 0 else page + '<script src="adapter.js"></script>\n'
        open(f'{dst}/index.html', 'w', encoding='utf-8').write(page)
    # shared/ goes up only once a section loads from it, so an unused copy never adds to the publish
    pages = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(f'{out}/sections/*/index.html'))
    if '../../shared/' in pages:
        shutil.copytree(f'{HERE}/shared', f'{out}/shared', dirs_exist_ok=True, ignore=shutil.ignore_patterns('README.md'))
    elif os.path.exists(f'{out}/shared'):
        shutil.rmtree(f'{out}/shared')
    files = []
    for root, _, names in os.walk(out):
        for n in names:
            files.append(os.path.relpath(os.path.join(root, n), out))
    total = sum(os.path.getsize(os.path.join(out, f)) for f in files)
    print(f'{len(files)} files, {total / 1e6:.1f} MB in {out}')


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'dist'))
