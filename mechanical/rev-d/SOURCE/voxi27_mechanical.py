"""Voxi Talk 2.7-inch Rev B mechanical prototype. Millimetres.
CAD axes: X positive to the user's right, Y up, Z toward the front.
The front is Z=0. The assembled rear surface is Z=-26.
Run: python voxi27_mechanical.py OUTPUT_DIRECTORY
Requires cadquery==2.8.0 and trimesh==5.2.0.
"""
from pathlib import Path
import itertools
import json
import math
import sys

import cadquery as cq
import trimesh
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

W, H, D = 53.5, 82.0, 26.0
SPLIT = 22.0
WALL = 2.0
FACE = 2.4
SCREEN_W, SCREEN_H = 45.8, 70.42
ACTIVE_W, ACTIVE_H = 38.192, 57.288
ACTIVE_TOP = 9.5
SCREEN_TOP = ACTIVE_TOP - 3.816
SCREEN_Y = H - SCREEN_TOP - SCREEN_H/2
ACTIVE_Y = H - ACTIVE_TOP - ACTIVE_H/2
SCREEN_THICKNESS = .98
CASE_SCREWS = [(x,y) for x in (-20.8,20.8) for y in (3.55,78.45)]
TRAY_SCREWS = [(x,y) for x in (-16,16) for y in (19,62)]
CLAMP_CENTERS = [(x,y) for x in (-23.6,23.6) for y in (23,59)]
COLORS = {
    'graphite': (.23,.25,.28), 'black': (.09,.10,.12),
    'red': (.55,.07,.095), 'screen': (.8,.81,.77),
}


def rounded(w,h,t,r,x=0,y=0,z=0):
    plate = cq.Workplane('XY').center(x,y).rect(w,h).extrude(t)
    return (plate.edges('|Z').fillet(r) if r else plate).translate((0,0,z))


def cylinder(r,h,x=0,y=0,z=0):
    return cq.Workplane('XY').circle(r).extrude(h).translate((x,y,z))


def along_x(r,h,x,y,z):
    return cylinder(r,h).rotate((0,0,0),(0,1,0),90).translate((x,y,z))


def along_y(r,h,x,y,z):
    return cylinder(r,h).rotate((0,0,0),(1,0,0),-90).translate((x,y,z))


def octagon(w,h,corner,z):
    x, y = w/2, h/2
    points = [(-x+corner,-y),(x-corner,-y),(x,-y+corner),(x,y-corner),
              (x-corner,y),(-x+corner,y),(-x,y-corner),(-x,-y+corner)]
    return cq.Workplane('XY',origin=(0,H/2,z)).polyline(points).close()


def bounds(shape):
    result = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape.wrapped,result,False,False)
    return cq.BoundBox(result)


def build():
    parts = {}

    def add(name, solid, color='graphite'):
        parts[name] = (solid,color)

    large = octagon(W,H,5.5,-3.4)
    small = octagon(W-6.5,H-9.3,3.4,0)
    bevel = cq.Solid.makeLoft([large.val(),small.val()],ruled=True)
    shell = octagon(W,H,5.5,-SPLIT).extrude(SPLIT-3.4).union(bevel)
    shell = shell.cut(octagon(W-2*WALL,H-2*WALL,3.2,-SPLIT-.1).extrude(SPLIT+.1-FACE))
    # Through window plus near-flush clear cover recess. AA has a straight opening.
    shell = shell.cut(rounded(ACTIVE_W+.35,ACTIVE_H+.35,3.4,.25,y=ACTIVE_Y,z=-3))
    shell = shell.cut(rounded(42.4,61.5,.96,1.1,y=ACTIVE_Y,z=-.85))
    for y in (7.5,10.7):
        shell = shell.cut(rounded(24,1.55,3.2,.66,y=y,z=-3.0))
    for x,y in CASE_SCREWS:
        shell = shell.union(cylinder(2.85,13.7,x,y,-22))
        shell = shell.cut(cylinder(.9,8.2,x,y,-22.1))
    for x,y in CLAMP_CENTERS:
        shell = shell.union(cylinder(2.1,3.6,x,y,-6.0))
    # Fitting envelope, separate from the actual display blank and flexible tail.
    shell = shell.cut(rounded(46.4,71.02,SPLIT-FACE+.1,0,y=SCREEN_Y,z=-SPLIT-.1))
    for x,y in CLAMP_CENTERS:
        shell = shell.cut(cylinder(.77,3.4,x,y,-6.1))
    for y in (45.6,61.6):
        shell = shell.cut(along_x(1.3,5,-28,y,-13))
    shell = shell.cut(along_x(2.15,6,23,29.7,-13))
    shell = shell.cut(along_y(2.35,6,-13.25,78,-13))
    shell = shell.cut(along_y(2.05,6,10.25,78,-13))
    shell = shell.cut(rounded(17.4,8.4,1.7,2).rotate((0,0,0),(1,0,0),90).translate((0,1.5,-13)))
    add('01_front_housing',shell)

    lid = octagon(W,H,5.5,-D).extrude(D-SPLIT-.12)
    lid = lid.faces('<Z').edges().chamfer(.55)
    rim = octagon(48.85,77.35,3.2,-22.13).extrude(1.48)
    rim = rim.cut(octagon(46.15,74.65,2.8,-22.3).extrude(2))
    # Join the rim to the cover and provide relief around the front screw bosses.
    rim = rim.union(octagon(48.85,77.35,3.2,-22.24).extrude(.24)
                    .cut(octagon(46.15,74.65,2.8,-22.3).extrude(.5)))
    for x,y in CASE_SCREWS:
        rim = rim.cut(cylinder(3.2,2,x,y,-22.4))
    lid = lid.union(rim)
    for x,y in CASE_SCREWS:
        lid = lid.cut(cylinder(1.3,5,x,y,-26.1)).cut(cylinder(2.35,2.0,x,y,-26.05))
    for x,y in TRAY_SCREWS:
        lid = lid.union(cylinder(2.5,5.35,x,y,-22.25)).cut(cylinder(.9,4.8,x,y,-21.6))
    for x in (-5.5,5.5):
        lid = lid.cut(cylinder(.9,3.3,x,57,-26.1))
    add('02_rear_cover',lid)

    tray = rounded(38,50,1.8,2,y=40.5,z=-16.9)
    for x,y in TRAY_SCREWS:
        tray = tray.cut(cylinder(1.3,3,x,y,-17.5))
    for x in (-8,8):
        tray = tray.cut(rounded(2.8,27,3,.85,x,40.5,-17.4))
    tray = tray.cut(rounded(16,5,3,1,y=18.8,z=-17.4))
    add('03_blank_pcb_carrier',tray,'black')

    add('04_screen_fit_gauge',rounded(SCREEN_W,SCREEN_H,SCREEN_THICKNESS,0,y=SCREEN_Y,z=-FACE-SCREEN_THICKNESS),'screen')
    add('05_front_cover_fit_gauge',rounded(42,61.1,.7,1,y=ACTIVE_Y,z=-.82),'screen')
    for i,(x,y) in enumerate(CLAMP_CENTERS,6):
        center = x-math.copysign(1.1,x)
        clamp = rounded(4.4,5,1.4,.6,center,y,-7.4).cut(cylinder(1.02,2,x,y,-7.65))
        pad_x = math.copysign(20.87,x)
        clamp = clamp.union(rounded(1.05,3.6,1.9,.25,pad_x,y,-6.1))
        add(f'{i:02d}_display_retainer',clamp,'black')

    ptt = rounded(12,30,3.35,2,y=53.6).rotate((0,0,0),(0,1,0),-90).translate((-W/2-.25,0,-13))
    ptt = ptt.cut(rounded(3,26,.8,0,-W/2-1.7,53.6,-7.45))
    for y in (45.6,61.6):
        ptt = ptt.union(along_x(1,3.5,-W/2-.26,y,-13))
    for y in range(43,67,3):
        ptt = ptt.cut(rounded(1,.63,8.8,0,-W/2-3.7,y,-17.4))
    add('10_ptt_cap',ptt,'black')
    add('11_ptt_trim',rounded(2.9,25.8,.6,0,-W/2-1.7,53.6,-7.44),'red')

    ring = along_y(9,1.85,10.25,82.05,-13).cut(along_y(2.05,2.2,10.25,82,-13))
    add('12_channel_ring',ring,'red')
    knob = along_y(9.4,11.0,10.25,84,-13).faces('>Y').edges().chamfer(.45)
    knob = knob.union(along_y(1.75,5.2,10.25,79,-13))
    for i in range(36):
        angle = i*math.tau/36
        knob = knob.cut(along_y(.36,9.8,10.25+9.38*math.cos(angle),84.4,-13+9.38*math.sin(angle)))
    add('13_channel_knob_fit_gauge',knob,'black')
    antenna = along_y(5.9,34.85,-13.25,82.15,-13).faces('>Y').edges().fillet(5.6)
    antenna = antenna.union(along_y(2.05,3.75,-13.25,78.55,-13))
    add('14_antenna_fit_gauge',antenna,'black')
    volume = along_x(8,1.6,W/2+.2,29.7,-13).faces('>X').edges().chamfer(.27)
    volume = volume.union(along_x(1.85,4.25,W/2-4,29.7,-13))
    for i in range(32):
        angle = i*math.tau/32
        volume = volume.cut(along_x(.23,1.4,W/2+.25,29.7+7.98*math.cos(angle),-13+7.98*math.sin(angle)))
    add('15_volume_knob_fit_gauge',volume,'black')

    clip = rounded(18,39,2.5,2,y=38.5,z=-34.5)
    clip = clip.union(rounded(18,12,6.2,1.7,y=57,z=-32.25))
    # Extend the arm to the root, without placing material through the rear shell.
    clip = clip.union(rounded(18,12,2.8,1.5,y=56,z=-34.45))
    for x in (-5.5,5.5):
        clip = clip.cut(cylinder(1.28,10,x,57,-35)).cut(cylinder(2.3,2,x,57,-34.55))
    add('16_belt_clip_fit_gauge',clip,'black')
    charging = rounded(17,8,1.15,1.8).rotate((0,0,0),(1,0,0),90).translate((0,1.25,-13))
    for x in (-4.5,4.5):
        charging = charging.cut(along_y(1.45,.43,x,.06,-13))
    add('17_charge_insert_fit_gauge',charging,'black')
    return parts


def export(target):
    (target/'STEP_parts').mkdir(parents=True,exist_ok=True)
    (target/'STL_print').mkdir(exist_ok=True)
    parts = build()
    assembly = cq.Assembly(name='Voxi_Talk_27_RevB_mechanical_prototype')
    verification = {'units':'mm','parts':{},'intersections_mm3':[]}
    for name,(solid,color) in parts.items():
        if solid.solids().size()!=1 or not solid.val().isValid():
            raise ValueError(f'Invalid solid: {name} ({solid.solids().size()} solids)')
        step = target/'STEP_parts'/f'{name}.step'
        cq.exporters.export(solid,str(step))
        loaded = cq.importers.importStep(str(step))
        assert loaded.solids().size()==1 and loaded.val().isValid(),name
        placement = solid
        if name.startswith('01_'):
            placement = placement.rotate((0,0,0),(0,1,0),180)
        elif name.startswith(('12_','13_','14_','17_')):
            placement = placement.rotate((0,0,0),(1,0,0),90)
        elif name.startswith(('10_','11_','15_')):
            placement = placement.rotate((0,0,0),(0,1,0),90)
        bb = bounds(placement.val())
        placement = placement.translate((-bb.center.x,-bb.center.y,-bb.zmin))
        stl = target/'STL_print'/f'{name}.stl'
        cq.exporters.export(placement,str(stl),tolerance=.025,angularTolerance=.12)
        mesh = trimesh.load_mesh(stl)
        assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume>0,name
        assert abs(mesh.bounds[0,2])<.0002,name
        bb = bounds(solid.val())
        verification['parts'][name] = {'xyz_mm':[round(bb.xlen,3),round(bb.ylen,3),round(bb.zlen,3)],
                                        'watertight':True,'step_reimport_valid':True}
        assembly.add(solid,name=name,color=cq.Color(*COLORS[color]))
        print('Exported',name,flush=True)
    for (name_a,(a,_)),(name_b,(b,_)) in itertools.combinations(parts.items(),2):
        overlap = a.intersect(b)
        volume = sum(s.Volume() for s in overlap.solids().vals())
        if volume>.005:
            verification['intersections_mm3'].append([name_a,name_b,round(volume,5)])
    screen_sweep = rounded(SCREEN_W,SCREEN_H,SPLIT-FACE+.3,0,y=SCREEN_Y,z=-SPLIT-.3)
    swept_overlap = parts['01_front_housing'][0].intersect(screen_sweep)
    verification['display_rear_insertion_overlap_mm3'] = round(sum(s.Volume() for s in swept_overlap.solids().vals()),6)
    assert not verification['intersections_mm3'], verification['intersections_mm3']
    assert verification['display_rear_insertion_overlap_mm3'] < .005
    step = target/'Voxi_Talk_27_RevB_Assembly.step'
    assembly.export(str(step))
    assert cq.importers.importStep(str(step)).solids().size()==len(parts)
    assembly.export(str(target/'Voxi_Talk_27_RevB_Preview.glb'))
    (target/'verification.json').write_text(json.dumps(verification,indent=2),encoding='utf-8')
    print('Intersections:',verification['intersections_mm3'],flush=True)


if __name__=='__main__':
    export(Path(sys.argv[1]))
