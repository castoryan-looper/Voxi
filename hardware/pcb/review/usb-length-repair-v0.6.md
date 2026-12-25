# voxi-dev v0.6 USB length DRC repair

2026-11-16. User requested clearing the USB differential length error.

## Implemented

- Preserved v0.5 ZIP and original Voxi/voxi-dev directories. Active native path remains `D:\Codex\voxi-dev\eda\voxi-dev-v05-usb-review\voxi-dev.eprj3` (contents now v0.6).
- Replaced 21 D− charging-detection branch segments with three shorter L3 segments; removed one unused transition via. Entire charging branch remains connected to U4.4.
- Native reported mismatch fell from 615.9 mil to 45.7 mil.
- Added 1.15993 mm of D+ local tuning on the existing top main trunk: three 1 mm-period shallow excursions, amplitude 0.48031 mm. Candidate verified over L2 copper with 0.30 mm reference margin and against actual pad/via/trace/polyline obstacles.
- No rule changes, pin/net changes, component movements, or schematic modifications. All 152 components and complete pin lists exactly equal prior snapshot.
- Saved native result: 2179 line segments / 280 vias, zero airwires and empty native PCB DRC result.

## Scope — not fabrication approval

This clears the native **whole-net** differential length rule, including charging branches. Final summed trace length is about 140.632 mm on each net. This is not a claim that every pin-to-pin path is matched:

- Independent approximate J1.A6→R6.2 D+ path: 106.097 mm.
- J1.A7→R5.2 D− path: 111.826 mm; residual path mismatch about 5.729 mm.
- Charging paths: approximately 33.279 / 33.554 mm.
- Estimates omit pad/via propagation and are not signal-integrity certification. Both Type-C orientations, branch loading and MCU-side paths still need explicit assessment. Do not reuse the green total-net DRC as proof of pin-pair equality.
- Deleted signal via's previous antipad was conservatively left in the existing static ground rather than risking unreviewed copper regeneration. No new signal via was added.
- Existing impedance/reference, power, actual component heights, FPC reach and assembly/manufacturing reviews remain. No Gerber production release or order.

Proofs: `design/v06-charge-native-receipt.json`, `v06-tune-native-receipt.json`, `v06-final-native-snapshot.json`, `v06-reopened-check.json`. All offline candidate work is explicitly separate from native proof.
