"""Check the six archived CAD parts; optionally compare a fresh Rev D export."""
from pathlib import Path
import argparse
import json
import cadquery as cq
import trimesh

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rebuilt', type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    baseline = ROOT / 'mechanical/rev-d'
    parts = []
    for path in sorted((baseline / 'STEP_parts').glob('*.step')):
        step = cq.importers.importStep(str(path))
        assert step.solids().size() == 1 and step.val().isValid(), path.name
        mesh = trimesh.load_mesh(baseline / 'STL_print' / (path.stem + '.stl'))
        assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume > 0, path.name
        row = dict(part=path.stem, step_valid=True, stl_watertight=True,
                   volume_mm3=round(step.val().Volume(), 6))
        if args.rebuilt:
            rebuilt = cq.importers.importStep(str(args.rebuilt / 'STEP_parts' / path.name))
            assert rebuilt.solids().size() == 1 and rebuilt.val().isValid()
            delta = abs(rebuilt.val().Volume() - step.val().Volume())
            assert delta < 0.001, (path.name, delta)
            old_box, new_box = step.val().BoundingBox(), rebuilt.val().BoundingBox()
            assert max(abs(getattr(old_box, k) - getattr(new_box, k))
                       for k in ('xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax')) < 0.001
            rebuilt_mesh = trimesh.load_mesh(args.rebuilt / 'STL_print' / (path.stem + '.stl'))
            assert rebuilt_mesh.is_watertight and rebuilt_mesh.is_winding_consistent and rebuilt_mesh.volume > 0
            row.update(rebuilt_valid=True, rebuilt_volume_difference_mm3=round(delta, 9))
        parts.append(row)
    assert len(parts) == 6
    assert cq.importers.importStep(str(baseline / 'Voxi_Talk_27_RevD_Assembly.step')).solids().size() == 6
    if args.rebuilt:
        report = json.loads((args.rebuilt / 'verification.json').read_text(encoding='utf-8'))
        for key in ('parts_against_parts', 'PCB_against_parts', 'PCB_components_against_parts',
                    'cartridge_payload_against_cartridge', 'encoder_and_sma_access'):
            assert not report[key], (key, report[key])
        assert len(report['insertion_samples']) == 11 and not any(report['insertion_samples'].values())
        assert len(report['PTT_press']) == 4 and not any(report['PTT_press'].values())
    result = dict(result='passed', unit='mm', part_count=6, parts=parts,
                  cadquery_version=cq.__version__, trimesh_version=trimesh.__version__,
                  scope='nominal geometry only; not tolerance, wiring, flexible parts or manufacturing release')
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(result=result['result'], parts=len(parts), rebuilt=bool(args.rebuilt))))


if __name__ == '__main__':
    main()
