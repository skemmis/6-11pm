"""Writes index.html from template.html and data.json (run prep.py first)."""
from pathlib import Path
H = Path(__file__).parent
(H / 'index.html').write_text((H / 'template.html').read_text().replace('__DATA__', (H / 'data.json').read_text()))
