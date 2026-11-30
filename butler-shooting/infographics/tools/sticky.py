import sys, re
p, which = sys.argv[1], sys.argv[2]; s = open(p).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
# top block: only the standalone sound prompt is left
rep('''  <p class="kicker" data-c="kicker"></p>
  <h1 data-c="title"></h1>
  <p class="dek" data-c="dek"></p>
</div>''', '</div>')
# one pinned feature: the instruction, the sight and the shot line on one screen that holds while the reader scrolls on
rep('<section class="night" id="night">', '<div class="feature">\n<section class="night" id="night">')
rep('  <p class="line" id="line" aria-live="polite" data-c="flashStart"></p>',
    '  <div class="side"><h2 class="ask" data-c="title"></h2><p class="line" id="line" aria-live="polite" data-c="flashStart"></p></div>')
i = s.index('<section class="night" id="night">'); j = s.index('</section>', i) + len('</section>')
s = s[:j] + '\n</div>' + s[j:]
# methodology folds away
rep('  <div class="notes">\n    <h3 data-c="notesTitle"></h3>', '  <details class="notes">\n    <summary data-c="notesTitle"></summary>')
i = s.index('<details class="notes">'); j = s.index('  </div>\n</div>', i)
s = s[:j] + '  </details>\n</div>' + s[j + len('  </div>\n</div>'):]
rep("notesTitle: 'How this works',", "notesTitle: 'Methodology',")
if which == 'target':
    rep("  title: 'The bullet hit only his ear because two things lined up: the turn of his head and the spot it struck',",
        "  title: 'Can you hit him in the ear while he turns?',")
# styles
rep('.in-spine .notes { display: none; } /* "How this works" goes to the sources panel in the spine */',
    '.in-spine .wrap.top { display: none; }\n.in-spine .notes { display: none; } /* the spine\'s sources panel carries the methodology */')
s = s.replace('.in-spine .wrap.top { padding-top: 64px; }\n', '')
rep('.notes h3 {', '.notes summary { font-family: var(--font-head); font-size: 16px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--ink-2); cursor: pointer; padding: 6px 0; }\n.notes[open] summary { margin-bottom: 8px; }\n.notes h3 {')
rep('.wrap.top { padding-block: 36px 8svh; }', '.wrap.top { padding-block: 0; }')
s = re.sub(r'\.night \{ (--scene[^\n]*)\n  position: relative; background: #0b0b0b; color: #f0efec; min-height: 100svh;',
           r'/* the feature pins for most of a screen of scrolling, then lets go (Sam, 2026-10-16) */\n.feature { height: 150svh; }\n.night { \1\n  position: sticky; top: 0; height: 100svh; overflow: hidden; background: #0b0b0b; color: #f0efec;', s)
assert 'position: sticky; top: 0; height: 100svh' in s
rep('.line { font-family: var(--font-text);', '.side { max-width: 19rem; }\n.ask { font-family: var(--font-head); font-weight: 800; font-size: clamp(26px, 2.5vw, 36px); line-height: 1.1; letter-spacing: -.015em; margin: 0 0 18px; text-wrap: balance; }\n.line { font-family: var(--font-text);')
s = s.replace('margin: 0; max-width: 19rem; min-height: 6.8em; display: flex; align-items: center; }', 'margin: 0; min-height: 5.4em; }')
s = s.replace('  .line { max-width: none; padding-inline: 20px; font-size: 23px; min-height: 5.6em; align-items: flex-start; width: 100%; }',
              '  .side { max-width: none; width: 100%; padding-inline: 20px; }\n  .ask { font-size: 26px; margin-bottom: 10px; }\n  .line { font-size: 22px; min-height: 4.2em; }')
assert '.ask { font-size: 26px' in s
open(p, 'w').write(s)
