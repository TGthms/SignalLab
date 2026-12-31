"""Refresh the offline release after changes to the static app."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1] / 'dist'
digest = hashlib.sha256()
assets = []
for file in sorted(root.rglob('*')):
    if file.suffix not in {'.js', '.mjs', '.css', '.svg', '.html', '.webmanifest', '.png', '.json'}:
        continue
    if file.name in {'offline-assets.js', 'og-image.svg', 'og-image.png'}:
        continue
    name = file.relative_to(root).as_posix()
    digest.update(name.encode())
    digest.update(file.read_bytes())
    if name != 'sw.js':
        assets.append(name)
(root / 'offline-assets.js').write_text(
    f'const release = "{digest.hexdigest()[:16]}";\nconst assets = {json.dumps(assets,indent=2)};\n'
)
