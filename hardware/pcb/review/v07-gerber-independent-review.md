# Voxi-dev v0.6 manufacturing-output independent review

Date: 2026-11-16. **Review only; not manufacturing release.** Read-only inspection of original v06-review export and `design/v06-final-native-snapshot.json`; no native edits and no original export changes.

## Findings and disposition

### 1. Duplicate drill-file counting, not 560 physical vias

- `Drill_PTH_Through.DRL`: **292 round drill hits + 4 G85 slots = 296 PTH features**. Round hits contain 280 vias and 12 component holes; the four 0.8 mm routed slots are USB-C mechanical anchors.
- `Drill_PTH_Through_Via.DRL`: **280 round via hits**, every (X, Y, diameter) tuple is an exact subset of the complete PTH file. Neither file has duplicate round hits internally.
- `Drill_NPTH_Through.DRL`: 3 round unplated holes.
- Physical unique feature count is **299** (296 PTH features + 3 NPTH), not the analyzer's summed 579. Its 560 via count double-counts the complete PTH file and redundant via-only subset.
- This proves redundant representation across files, **not that the PCB design contains twice-drilled holes**. Whether a CAM importer merges or executes both files is not established here.
- **Packaging action:** keep original export immutable; in a separately documented fabrication copy include complete PTH + NPTH as the only production drill programs, moving via-only subset into a reference-only location outside the submitted CAM ZIP. Alternatively obtain explicit fabricator confirmation of handling. Do not delete the complete PTH file, which also contains component holes and G85 slots.

### 2. The two low-confidence GR-004 paste-count warnings do not demonstrate missing paste

The analyzer compares only paste D03 flash count with copper flash count. This denominator includes 280 via flashes per outer copper layer, while its numerator omits paste regions:

| Layer | Paste flashes | Paste regions | Native non-through SMD pads tested | Pads with zero paste overlap |
|---|---:|---:|---:|---:|
| Top | 184 | 180 | 368 | **0** |
| Bottom | 99 | 50 | 149 | **0** |

An independent parser reads all rectangular/circular/oval flashes and all G36/G37 polygon regions, unions them as physical paste geometry, then intersects every native SMD pad polygon on its actual side. No arc interpolation, polarity subtraction or aperture macros are present in these paste files. Bottom transforms use actual native pad coordinates/rotation. Every one of **517 SMD pads** has paste overlap.

- Top minimum paste/copper overlap area ratio: **64.0421% at U4 pin 25 exposed pad**; U2 pin 21 exposed pad **64.0576%**.
- Bottom minimum ratio: **78.0153%**. Many passive pads have approximately 78% or 82.6% coverage from their library's reduced paste definition.
- Top flash+region count 364 is not required to equal 368 pad count: Gerber regions may span adjoining land geometry. Counting commands is not counting solder joints.
- Thus the specific flash-count heuristic warnings are **not substantiated as missing apertures**. This does **not** validate stencil thickness, aperture area ratio, paste volume, bridge risk, exposed-pad windowing, or each component's assembly recommendation. Those remain assembly/CAM review items. Do not increase apertures merely to silence GR-004.

### 3. Board contour is single, closed, simple and matches native board

- GKO contains one closed **8-segment** simple contour, no cutouts.
- Bounds X -23.25 to +23.25 mm; Y -78 to -4 mm: **46.5 × 74 mm**.
- Four corners have 4 × 4 mm chamfers. True polygon area **3409 mm²**; analyzer's 3441 mm² is only bounding-box area.
- Native/Gerber symmetric-difference area **0.00017024 mm²**, consistent with coordinate rounding, not a meaningful outline discrepancy.
- GKO aperture width is 0.1016 mm; outline is evaluated by its contour centerline, not stroke-expanded bounds.

## Evidence and reproduction

- `tools/v07-gerber-independent.py`
- `design/v07-gerber-independent-evidence.json`: all 517 pad overlap fractions, slot source lines, drill subset check, contour points, and original-file SHA256 hashes.
- Run from workspace: `/tmp/voxi-local-audit-uv/bin/python projects/voxi-dev/tools/v07-gerber-independent.py`
- Geometry helper uses immutable footprint definitions for classifying through-hole pads. Native SMD pad positions/shapes come from v06 snapshot.

## Remaining boundary

This check resolves the drill double-count explanation and missing-paste heuristic, and establishes a closed board contour. It is **not** an independent electrical ERC/DRC, Gerber copper connectivity proof, impedance signoff, assembly interference check, stencil-process qualification, or production release. Manufacture only after the parent project's remaining electrical, BOM, thermal, mechanical and CAM checks are closed.
