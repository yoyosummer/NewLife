"""检查解压出的快照。只使用 Python 标准库。"""
from pathlib import Path
from hashlib import sha256

root = Path(__file__).resolve().parent
rows = (root/'MANIFEST.sha256').read_text(encoding='utf8').splitlines()
bad = []
for line in rows:
    expected, relative = line.split('  ', 1)
    path = root/relative
    if not path.is_file() or sha256(path.read_bytes()).hexdigest() != expected:
        bad.append(relative)
if bad:
    raise SystemExit('Missing or changed:\n' + '\n'.join(bad))
print('SHA-256 OK:', len(rows), 'files')
