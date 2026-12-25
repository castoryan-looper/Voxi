"""Derive review tables from the frozen PCB snapshot; never edit the EDA source."""
from pathlib import Path
from collections import defaultdict
import csv
import json
import re

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'hardware/pcb/review/v06-final-native-snapshot.json'


def natural(value):
    return [int(s) if s.isdigit() else s for s in re.split(r'(\d+)', value)]


def output(relative, fields, rows):
    path = ROOT / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    data = json.loads(SOURCE.read_text(encoding='utf-8-sig'))['value']
    components = sorted(data['components'], key=lambda c: natural(c['designator']))
    by_ref, groups, pad_rows = [], defaultdict(list), []
    for c in components:
        row = dict(reference=c['designator'], manufacturer=c.get('manufacturer', ''),
                   mpn=c.get('manufacturerId', ''), supplier=c.get('supplier', ''),
                   supplier_id=c.get('supplierId', ''), footprint=c.get('footprint', {}).get('name', ''),
                   layer=c['layer'], add_into_bom=str(c.get('addIntoBom', '')).lower(),
                   datasheet=c.get('otherProperty', {}).get('Datasheet', ''),
                   status='snapshot-only-NOT-FOR-FAB')
        by_ref.append(row)
        groups[tuple(row[k] for k in ('manufacturer', 'mpn', 'supplier', 'supplier_id', 'footprint', 'add_into_bom'))].append(row['reference'])
        for pad in c.get('pads', []):
            pad_rows.append(dict(reference=c['designator'], pad=pad['padNumber'], net=pad.get('net', ''),
                                 layer=c['layer'], status='snapshot-unverified-on-hardware'))
    assert len(by_ref) == 152
    output('hardware/bom/pcb-v0.6-by-reference.csv', list(by_ref[0]), by_ref)
    grouped = []
    for key, refs in sorted(groups.items(), key=lambda item: item[0]):
        row = dict(zip(('manufacturer', 'mpn', 'supplier', 'supplier_id', 'footprint', 'add_into_bom'), key))
        row.update(quantity=len(refs), references=';'.join(refs), status='snapshot-only-NOT-FOR-FAB')
        grouped.append(row)
    output('hardware/bom/pcb-v0.6-grouped.csv', list(grouped[0]), grouped)
    output('hardware/interfaces/pcb-pad-net-map-v0.6.csv', list(pad_rows[0]), pad_rows)
    connectors = [r for r in pad_rows if r['reference'].startswith('J')]
    output('hardware/interfaces/connectors-v0.6.csv', list(pad_rows[0]), connectors)
    mcu = [r for r in pad_rows if r['reference'] == 'U1']
    output('hardware/interfaces/mcu-module-pad-net-v0.6.csv', list(pad_rows[0]), mcu)
    worksheet = [dict(module_pad=r['pad'], pcb_net=r['net'], esp32_gpio='', polarity_or_direction='',
                      pull_or_power_domain='', driver_owner='', verified='', status='TBD-not-a-flash-config')
                 for r in mcu if r['net'] and r['net'] not in ('GND', '+3V3')]
    output('hardware/interfaces/custom-board-bsp-worksheet.csv', list(worksheet[0]), worksheet)
    print(json.dumps(dict(components=len(by_ref), groups=len(grouped), pad_records=len(pad_rows),
                          connector_pad_records=len(connectors), mcu_pad_records=len(mcu))))


if __name__ == '__main__':
    main()
