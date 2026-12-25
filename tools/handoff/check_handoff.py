"""Check imported source integrity, derived tables, and local handoff links."""
from pathlib import Path
from urllib.parse import unquote, urlsplit
import argparse
import ast
import configparser
import csv
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[2]


def rows(relative):
    with (ROOT / relative).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check():
    manifest = json.loads((ROOT / 'HANDOFF-MANIFEST.json').read_text(encoding='utf-8'))
    checked = 0
    for item in manifest['imported_files']:
        path = ROOT / item['path']
        assert path.is_file(), f'Missing {path}'
        raw = path.read_bytes()
        assert len(raw) == item['bytes'], f'Size differs: {path}'
        assert hashlib.sha256(raw).hexdigest() == item['sha256'], f'Hash differs: {path}'
        checked += 1
    bom = rows('hardware/bom/pcb-v0.6-by-reference.csv')
    assert len(bom) == len({r['reference'] for r in bom}) == 152
    assert sum(int(r['quantity']) for r in rows('hardware/bom/pcb-v0.6-grouped.csv')) == 152
    assert len(rows('hardware/interfaces/pcb-pad-net-map-v0.6.csv')) == 533
    assert len(list((ROOT / 'mechanical/rev-d/STEP_parts').glob('*.step'))) == 6
    assert len(list((ROOT / 'mechanical/rev-d/STL_print').glob('*.stl'))) == 6
    for p in (ROOT / 'mechanical/rev-d/SOURCE').glob('*.py'):
        ast.parse(p.read_text(encoding='utf-8'))
    environments = configparser.ConfigParser(interpolation=None)
    environments.read(ROOT / 'software/firmware/platformio.ini')
    boards = json.loads((ROOT / 'software/boards/boards.json').read_text(encoding='utf-8'))
    for board in boards:
        assert (ROOT / 'software/boards' / board['id'] / 'README.md').is_file()
        if board['env']:
            assert 'env:' + board['env'] in environments
        else:
            assert board['status'] == 'not-implemented'
    documents = [ROOT / 'README.md', ROOT / 'mechanical/README.md', ROOT / 'design/README.md',
                 ROOT / 'hardware/README.md', ROOT / 'software/README.md']
    documents += list((ROOT / 'docs/product-handoff').glob('*.md'))
    documents += list((ROOT / 'software/boards').glob('*/README.md'))
    links = 0
    for doc in documents:
        text = doc.read_text(encoding='utf-8')
        for target in re.findall(r'\]\(([^\s)]+)\)', text):
            target = target.strip('<>')
            parsed = urlsplit(target)
            if parsed.scheme or target.startswith('#'):
                continue
            dest = doc.parent / unquote(parsed.path)
            assert dest.exists(), f'Broken link in {doc.relative_to(ROOT)}: {target}'
            links += 1
    return dict(imported_files_verified=checked, bom_reference_count=len(bom),
                pad_record_count=533, print_parts=6, board_entries=len(boards), checked_local_links=links,
                result='passed', scope='file integrity and handoff links; not manufacturing release')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    report = check()
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))
