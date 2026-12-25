"""Rev D removable electronics cartridge. All dimensions are in millimetres."""
from pathlib import Path
import json
import sys

import cadquery as cq
import trimesh
from voxi27_revc import (
    ACTIVE_H, ACTIVE_W, ACTIVE_Y, COLORS, DEPTH, H, MIC_X, MIC_Y,
    PCB_BOTTOM, PCB_TOP, SCREWS, SEAM, SMA_X, SMA_Z, USB_X, USB_Z, W,
    along_x, along_y, block, bottom_cut, bounds, build as rev_c, components,
    cylinder, edge_clamp_positions, footprint_sweep, octagon, pairwise_hits, rounded,
)

PTT_Y = 53.6
PTT_GUIDES = (45.6, 61.6)
PTT_Z = -13
PTT_STOP = .65
PTT_TIP = -23.60
PTT_PAD = .45
SWITCH_FACE = -23.0
FRAME_RAIL = 24.40
FRAME_HOLD = [(-24,10),(24,10),(-24,70),(24,70)]


def screw_bore_x(part, y, z=-13):
    return part.cut(along_x(.72,4.2,22.75,y,z))


def build():
    old, old_refs, _, _, _ = rev_c()
    outer=octagon(W,H,5.5,-3.4)
    front=cq.Solid.makeLoft([outer.val(),octagon(W-6.5,H-9.3,3.4,0).val()],ruled=True)
    shell=octagon(W,H,5.5,SEAM).extrude(-3.4-SEAM).union(front)
    shell=shell.cut(octagon(W-4,H-4,3.2,SEAM-.15).extrude(-2.4-SEAM+.15))
    shell=shell.cut(rounded(ACTIVE_W+.35,ACTIVE_H+.35,3.2,.25,y=ACTIVE_Y,z=-3))
    shell=shell.cut(rounded(42.4,61.5,.96,1.1,y=ACTIVE_Y,z=-.85))
    for y in (7.5,10.7):
        shell=shell.cut(rounded(24,1.55,.95,.66,y=y,z=-.85))
    for x,y in SCREWS:
        shell=shell.union(cylinder(2.55,8.8,x,y,SEAM))
        shell=shell.cut(cylinder(.9,6.1,x,y,SEAM-.08))
    shell=shell.cut(footprint_sweep(SEAM-.2,PCB_TOP+.05,.18))
    shell=shell.cut(rounded(46.1,70.72,27.1,0,y=41.11,z=SEAM-.1))
    shell=shell.union(bottom_cut(16,9,1.4,USB_X,USB_Z,0,2.95))
    shell=shell.cut(bottom_cut(10.6,4.5,.65,USB_X,USB_Z,-1,4.1))
    shell=shell.cut(bottom_cut(14.2,7.4,.8,USB_X,USB_Z,-1,2.5))
    for x in (-9.9,-7.5,-5.1,-2.7,-.3):
        shell=shell.cut(bottom_cut(1.2,7,0,x,-8.2,-.3,2.35))
    for y in PTT_GUIDES:
        shell=shell.cut(along_x(1.35,5,-28,y,PTT_Z))
    shell=shell.cut(along_x(1.8,5,-28,PTT_Y,PTT_Z))
    shell=shell.cut(along_x(3.25,3.1,22.6,15,-13))

    # Exterior-installed top plate and side plate. Their components can enter after the cartridge.
    shell=shell.cut(block(-23.0,80.3,-22.2,23.0,82.4,-4.5))
    shell=shell.cut(block(-19.25,78,-19.1,-7.25,82.4,-6.9))
    shell=shell.cut(block(2.8,78,-20.3,17.7,82.4,-5.7))
    for x in (-19.35,19.35):
        shell=shell.union(block(x-1.4,78.1,-22.55,x+1.4,80.3,-18.7))
        shell=shell.cut(along_y(.72,3.45,x,77.0,-20.35))
    top=block(-22.75,80.43,-21.95,22.75,82,-4.75)
    top=top.intersect(octagon(W-.1,H,5.5,-24).extrude(22))
    top=top.cut(along_y(3.4,3.5,SMA_X,79.5,SMA_Z))
    top=top.cut(along_y(3.65,3.5,10.25,79.5,-13))
    for x in (-19.35,19.35):
        top=top.cut(along_y(.95,2.2,x,80.15,-20.35)).cut(along_y(1.45,.85,x,81.35,-20.35))

    shell=shell.cut(block(25.10,17.6,-22.2,27.0,42.2,-4.1))
    shell=shell.cut(block(24.70,22.25,-20.5,27.0,37.15,-5.5))
    side_screws=(20,39.8)
    for y in side_screws:
        shell=shell.union(block(23.25,y-1.45,-15.1,25.12,y+1.45,-11.0))
        shell=screw_bore_x(shell,y)
    side=block(25.25,17.85,-21.95,26.75,41.95,-4.35)
    side=side.cut(along_x(3.65,3,24.6,29.7,-13))
    for y in side_screws:
        side=side.cut(along_x(.95,2.2,24.9,y,-13)).cut(along_x(1.66,.76,26.12,y,-13))
    # Tall guide strips register the cartridge laterally during insertion.
    for sign in (-1,1):
        x0,x1=sorted((sign*24.55,sign*25.12))
        for y in (12,69):
            shell=shell.union(block(x0,y-1,-29.45,x1,y+1,-4))
        x0,x1=sorted((sign*23.55,sign*25.12))
        for y0,y1 in ((7,7.8),(74.2,75)):
            shell=shell.union(block(x0,y0,-28.35,x1,y1,-4.45))

    lid=octagon(W-.12,H-.12,5.5,-DEPTH).extrude(1.85)
    for x,y in SCREWS:
        lid=lid.cut(cylinder(1.27,2.2,x,y,-31.6)).cut(cylinder(2.35,1.35,x,y,-31.55))
    for x in (-5.5,5.5):
        lid=lid.cut(cylinder(1.25,2.2,x,57,-31.6))
    lid=lid.cut(cylinder(.72,2.2,MIC_X,MIC_Y,-31.6))

    # Rigid side rails, device trays and speaker pocket form one printable solid.
    frame=block(-FRAME_RAIL,8,-23.25,-23.4,74,-3.75)
    frame=frame.union(block(23.4,8,-23.25,FRAME_RAIL,74,-3.75))
    for y in (19,67.3):
        frame=frame.union(block(-FRAME_RAIL,y-1,-10.5,FRAME_RAIL,y+1,-8.5))
    for name in ('03_battery_cradle','04_ml307_cradle'):
        tray=old[name].intersect(block(-FRAME_RAIL,1,-29,FRAME_RAIL,76,-3.7))
        frame=frame.union(tray)
    frame=frame.union(old['05_speaker_cradle'].translate((-1.1,0,0)))
    frame=frame.union(block(-13.15,3,-13.6,-11.55,9.8,-11.5))
    frame=frame.union(block(-FRAME_RAIL,8.55,-13.6,-11.65,10.3,-11.5))
    frame=frame.cut(bottom_cut(15.30,11.30,.32,-5.1,-8.2,2.70,5.7))
    for x,y in FRAME_HOLD:
        frame=frame.union(block(x-.4,y-1.15,-28.75,x+.4,y+1.15,-2.415))
        lid=lid.union(block(x-.43,y-1.2,-29.7,x+.43,y+1.2,-28.88))

    # Screen mounts from the front on six rear lands using removable compliant tape.
    for x in (-22.25,22.25):
        for y in (12.4,41.1,68.4):
            frame=frame.union(block(x-1.48,y-2.8,-5.5,x+1.48,y+2.8,-3.75))

    # Channels admit the PTT pushrod, retention screw heads and exterior-mounted port bodies.
    frame=frame.cut(block(17.45,22.15,-20.75,24.65,37.25,-5.3))
    for y in side_screws:
        frame=frame.cut(block(23.05,y-1.65,-15.45,24.65,y+1.65,-3.65))
    for y in PTT_GUIDES:
        frame=frame.cut(block(-24.65,y-2.1,-15.2,-23.00,y+2.1,-3.65))
    frame=frame.cut(block(-24.65,51.65,-15.05,-23.05,55.55,-3.65))

    # The open pocket accepts a wired 6 x 6 mm tact switch before the PCB.
    mount=block(-24.3,49.25,-18.25,-16.5,57.95,-16.18)
    mount=mount.union(block(-18.15,49.25,-17.95,-16.5,57.95,-8.9))
    mount=mount.union(block(-21.6,49.25,-17.95,-16.5,50.35,-9.2))
    mount=mount.union(block(-21.6,56.85,-17.95,-16.5,57.95,-9.2))
    mount=mount.cut(block(-18.25,51.5,-16.2,-16.4,55.7,-10.05))
    frame=frame.union(mount)

    # Four integral spring clips and six PCB seats. The arms flex outward during installation.
    snap_sites=[(-1,13),(-1,37),(1,39),(1,61)]
    for sign,y in edge_clamp_positions():
        a,b=sorted((sign*22.35,sign*FRAME_RAIL))
        frame=frame.union(block(a,y-1.28,PCB_TOP,b,y+1.28,PCB_TOP+1.05))
    for sign,y in snap_sites:
        a,b=sorted((sign*23.48,sign*24.45))
        c,d=sorted((sign*23.38,sign*24.07))
        frame=frame.cut(block(a-.02,y-2.4,-23.31,b+.02,y+2.4,-16.75))
        frame=frame.union(block(c,y-1.45,-27.65,d,y+1.45,-15.7))
        coords=[(sign*23.4,-27.65),(sign*22.80,-26.45),(sign*22.80,-25.95),(sign*23.5,-25.95)]
        tooth=cq.Workplane('XZ',origin=(0,y+1.4,0)).polyline(coords).close().extrude(2.8)
        frame=frame.union(tooth)
    # Relieve printed structure where the fixed case fasteners or port bosses would enter.
    frame=frame.cut(shell)

    # One exterior paddle: two guide posts, central plunger and two foam pockets.
    released=-W/2-PTT_STOP
    key=rounded(12,30,3.05,1.8,y=PTT_Y).rotate((0,0,0),(0,1,0),-90).translate((released,0,PTT_Z))
    for y in PTT_GUIDES:
        key=key.cut(along_x(2.1,.86,released-.82,y,PTT_Z))
        key=key.union(along_x(1.08,-24.75-released+1.1,released-1.10,y,PTT_Z))
        key=key.cut(along_x(.52,2.7,-27.36,y,PTT_Z))
    key=key.union(along_x(1.52,PTT_TIP-released+.17,released-.17,PTT_Y,PTT_Z))
    key=key.cut(along_x(1.2,.15,PTT_TIP-.10,PTT_Y,PTT_Z))

    parts={
        '01_front_housing':shell, '02_rear_cover':lid,
        '03_one_piece_cartridge':frame, '04_ptt_paddle':key,
        '05_top_SMA_encoder_mount':top,'06_side_encoder_mount':side,
    }
    gauges={
        'A01_SMA_test':old['07_sma_hole_test'],
        'A02_PCB_fit':old['19_pcb_print_check'],
        'A03_display_fit':old['20_screen_print_check'].translate((0,0,-.15)),
        'A04_front_window_fit':old['08_front_cover_fit_gauge'],
    }
    refs={n:old_refs[n] for n in ('R01_battery','R02_ml307','R03_speaker','R07_sma_cable_body','R08_discrete_power_switch','R11_mic_gasket','R13_display_fpc_exit')}
    refs['R03_speaker']=refs['R03_speaker'].translate((-1.1,0,0))
    refs['R08_discrete_power_switch']=refs['R08_discrete_power_switch'].translate((0,-2,0))
    # Keep the switch housing and its effective plunger face separate.
    refs['PTT_switch_body']=block(-22.1,50.55,-16.05,-18.7,56.65,-9.95)
    refs['PTT_switch_plunger']=along_x(1.28,.9,SWITCH_FACE,PTT_Y,PTT_Z)
    refs['PTT_compliant_pad']=along_x(1.15,PTT_PAD+.1,PTT_TIP-.1,PTT_Y,PTT_Z)
    return parts,gauges,refs


def quality(parts,gauges,refs):
    fixed={n:parts[n] for n in ('01_front_housing','04_ptt_paddle')}
    fixed.update({f'ptt_retention_head_{i}':along_x(1.9,.85,-24.75,y,PTT_Z)
                  for i,y in enumerate(PTT_GUIDES)})
    cart={'cartridge':parts['03_one_piece_cartridge'],'pcb':gauges['A02_PCB_fit'],
          'display':gauges['A03_display_fit']}
    cart.update({n:refs[n] for n in ('R01_battery','R02_ml307','R03_speaker','PTT_switch_body','PTT_switch_plunger')})
    pcba=dict(components())
    cart.update(pcba)
    checks={
        'parts_against_parts':pairwise_hits(parts,parts),
        'PCB_against_parts':pairwise_hits({'pcb':gauges['A02_PCB_fit']},parts),
        'PCB_components_against_parts':pairwise_hits(pcba,parts),
        'cartridge_payload_against_cartridge':pairwise_hits({n:cart[n] for n in cart if n!='cartridge' and n not in pcba},
                                                            {'frame':parts['03_one_piece_cartridge']}),
        'insertion_samples':{},
        'PTT_press':{},
        'encoder_and_sma_access':{},
    }
    for travel in (0, .2, 1, 2, 3.5, 5, 8, 12, 17, 23, 32):
        moving={n:s.translate((0,0,-travel)) for n,s in cart.items()}
        checks['insertion_samples'][str(travel)]=pairwise_hits(fixed,moving)
    for stroke in (0,.2,.4,PTT_STOP):
        # The elastomer tip and moving plunger intentionally meet. Check structural clearance only.
        paddle=parts['04_ptt_paddle'].translate((stroke,0,0))
        checks['PTT_press'][str(stroke)]=pairwise_hits({'paddle_moving':paddle},{
            'housing':parts['01_front_housing'],'frame':parts['03_one_piece_cartridge'],
            'switch_body':refs['PTT_switch_body']})
    # Check the purchased bodies against shell and cartridge along radial insertion.
    port_paths={
        'side_encoder':block(17.7,22.5,-20.25,28,36.9,-5.75),
        'channel_encoder':block(3.25,72,-20,17.25,83,-6),
        'SMA':along_y(5.5,12,SMA_X,71,SMA_Z),
    }
    hardware_at_mount={k:v for k,v in cart.items()}
    hardware_at_mount['housing']=parts['01_front_housing']
    checks['encoder_and_sma_access']=pairwise_hits(port_paths,hardware_at_mount)
    checks['ptt_nominal_mm']={'shell_stop':PTT_STOP,'pad_gap':round(SWITCH_FACE-(PTT_TIP+PTT_PAD),3),
                             'remaining_input_after_gap':round(PTT_STOP-(SWITCH_FACE-PTT_TIP-PTT_PAD),3)}
    return checks


def export(target,check_only):
    target.mkdir(parents=True,exist_ok=True)
    parts,gauges,refs=build()
    audit=quality(parts,gauges,refs)
    (target/'verification.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    print('solids',[(n,s.solids().size(),s.val().isValid()) for n,s in parts.items()],flush=True)
    print(json.dumps({k:([v for v in value if v] if isinstance(value,list) else {a:b for a,b in value.items() if b})
                      for k,value in audit.items() if value},indent=2),flush=True)
    if check_only:
        return
    for dirname in ('STL_print','STEP_parts','OPTIONAL_FIT_GAUGES','REFERENCE'):
        (target/dirname).mkdir(exist_ok=True)
    asm=cq.Assembly(name='Voxi_Talk_RevD_no_knobs')
    for name,solid in (parts|gauges).items():
        assert solid.val().isValid() and solid.solids().size()==1,name
        step_dir,stl_dir=('STEP_parts','STL_print') if name in parts else ('OPTIONAL_FIT_GAUGES',)*2
        dest=target/step_dir/f'{name}.step'
        cq.exporters.export(solid,str(dest))
        assert cq.importers.importStep(str(dest)).solids().size()==1,name
        pose=solid
        if name.startswith('01'):
            pose=pose.rotate((0,0,0),(0,1,0),180)
        elif name.startswith(('03','04','06')):
            if name.startswith(('04','06')):
                pose=pose.rotate((0,0,0),(0,1,0),90)
            else:
                pose=pose.rotate((0,0,0),(0,1,0),180)
        elif name.startswith(('05','A01')):
            pose=pose.rotate((0,0,0),(1,0,0),90)
        bb=bounds(pose.val())
        stl=target/stl_dir/f'{name}.stl'
        cq.exporters.export(pose.translate((-bb.center.x,-bb.center.y,-bb.zmin)),str(stl),tolerance=.025,angularTolerance=.11)
        mesh=trimesh.load_mesh(stl)
        assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume>0,name
        if name in parts:
            asm.add(solid,name=name,color=cq.Color(*COLORS['black' if name.startswith('04') else 'graphite']))
    dest=target/'Voxi_Talk_27_RevD_Assembly.step'
    asm.export(str(dest))
    assert cq.importers.importStep(str(dest)).solids().size()==len(parts)
    asm.export(str(target/'Voxi_Talk_27_RevD.glb'))
    for name,shape in refs.items():
        cq.exporters.export(shape,str(target/'REFERENCE'/f'{name}.step'))
    audit['export']={'production_prototype_parts':len(parts),'optional_fit_gauges':len(gauges)}
    (target/'verification.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')


if __name__=='__main__':
    export(Path(sys.argv[1]),'--check' in sys.argv)
