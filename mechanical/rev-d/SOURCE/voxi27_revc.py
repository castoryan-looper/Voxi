"""Voxi Talk Rev C trial enclosure for voxi-dev PCB v0.6. Units: mm."""
from pathlib import Path
import itertools
import json
import math
import sys

import cadquery as cq
import trimesh
from voxi27_mechanical import (
    rounded, cylinder, along_x, along_y, octagon, bounds, build as rev_b,
    W, H, ACTIVE_W, ACTIVE_H, ACTIVE_Y, CLAMP_CENTERS, COLORS,
)

BASE = Path(__file__).resolve().parent
DATA = json.loads((BASE/'voxi27_pcb_geometry.json').read_text(encoding='utf-8'))
DEPTH, SEAM = 31.5, -29.5
PCB_TOP, PCB_BOTTOM = -24.1, -25.7
USB = next(c for c in DATA['components'] if c['ref']=='J1')
USB_X, USB_Z = USB['origin'][0], PCB_TOP+1.58
SMA_X, SMA_Z = -13.25, -13
SCREWS = [(x,y) for x in (-20.8,20.8) for y in (3.55,78.45)]
MIC_X, MIC_Y = -19.25,42.005
DISPLAY_CLAMPS = [((x,16.5) if x>0 and y==23 else (x,y)) for x,y in CLAMP_CENTERS]
SPEAKER_Z = -8.2


def block(x0,y0,z0,x1,y1,z1):
    return rounded(x1-x0,y1-y0,z1-z0,0,(x0+x1)/2,(y0+y1)/2,z0)


def bottom_cut(w,h,r,x,z,y_lo,y_hi):
    return rounded(w,h,y_hi-y_lo,r).rotate((0,0,0),(1,0,0),90).translate((x,y_hi,z))


def components():
    for part in DATA['components']:
        x0,y0,x1,y1=part['xy']
        h=part['height_assumed']
        z0,z1=(PCB_TOP,PCB_TOP+h) if part['layer']==1 else (PCB_BOTTOM-h,PCB_BOTTOM)
        if part['ref']=='J1':
            x0,x1=USB_X-4.47,USB_X+4.47
            y0,y1=USB['mouth_y'],USB['mouth_y']+7.35
        yield part['ref'],block(x0,y0,z0,x1,y1,z1)


def edge_clamp_positions():
    result=[]
    for sign in (-1,1):
        x0,x1=sorted((sign*22.45,sign*25.0))
        for lo,hi in [(11,23),(31,43),(53,69)]:
            acceptable=[]
            for tick in range(lo*2,hi*2+1):
                y=tick/2
                if sign==1 and abs(y-29.7)<9.3:
                    continue
                if sign==-1 and abs(y-42)<3:
                    continue
                if all(b[2]<x0 or b[0]>x1 or b[3]<y-2.2 or b[1]>y+2.2
                       for b in (p['xy'] for p in DATA['components'])):
                    acceptable.append(y)
            if not acceptable:
                raise ValueError(f'No clear edge region for {sign}, {lo}:{hi}')
            midpoint=(lo+hi)/2
            result.append((sign,min(acceptable,key=lambda y:abs(y-midpoint))))
    return result


def footprint_sweep(z0,z1,clearance=0):
    wire = cq.Workplane('XY').polyline(DATA['outline'][:-1]).close()
    if clearance:
        wire=wire.offset2D(clearance,kind='intersection')
    return wire.extrude(z1-z0).translate((0,0,z0))


def open_ring(x,y,w,h,z0,z1,margin=1.1):
    return block(x-w/2,y-h/2,z0,x+w/2,y+h/2,z1).cut(
        block(x-w/2+margin,y-h/2+margin,z0-.1,x+w/2-margin,y+h/2-margin,z1+.1))


def pairwise_hits(named_a,named_b):
    result=[]
    for name_a,solid_a in named_a.items():
        bb=bounds(solid_a.val())
        for name_b,solid_b in named_b.items():
            if name_a==name_b:
                continue
            bc=bounds(solid_b.val())
            if any(lo>=hi-.00005 for lo,hi in [
                (max(bb.xmin,bc.xmin),min(bb.xmax,bc.xmax)),
                (max(bb.ymin,bc.ymin),min(bb.ymax,bc.ymax)),
                (max(bb.zmin,bc.zmin),min(bb.zmax,bc.zmax))]):
                continue
            volume=sum(s.Volume() for s in solid_a.intersect(solid_b).solids().vals())
            if volume>.002:
                result.append([name_a,name_b,round(volume,4)])
    return result


def build():
    parts={}
    references={}
    cols={}
    notes={}

    def add(name,shape,description,color='graphite',reference=False):
        (references if reference else parts)[name]=shape
        cols[name]=color
        notes[name]=description

    outer=octagon(W,H,5.5,-3.4)
    inner=octagon(W-6.5,H-9.3,3.4,0)
    face=cq.Solid.makeLoft([outer.val(),inner.val()],ruled=True)
    shell=octagon(W,H,5.5,SEAM).extrude(-3.4-SEAM).union(face)
    shell=shell.cut(octagon(W-4,H-4,3.2,SEAM-.1).extrude(-2.4-SEAM+.1))
    shell=shell.cut(rounded(ACTIVE_W+.35,ACTIVE_H+.35,3.2,.25,y=ACTIVE_Y,z=-3))
    shell=shell.cut(rounded(42.4,61.5,.96,1.1,y=ACTIVE_Y,z=-.85))
    # Keep the two front grooves as styling recesses; speaker outlet is underneath.
    for y in (7.5,10.7):
        shell=shell.cut(rounded(24,1.55,.95,.66,y=y,z=-.85))
    for x,y in SCREWS:
        shell=shell.union(cylinder(2.55,8.8,x,y,SEAM))
    shell=shell.cut(footprint_sweep(SEAM-.2,PCB_TOP+.02,.28))
    for x,y in SCREWS:
        shell=shell.cut(cylinder(.9,6.1,x,y,SEAM-.08))
    for x,y in DISPLAY_CLAMPS:
        shell=shell.union(cylinder(2.1,3.6,x,y,-6))
    screen_y=H-(9.5-3.82)-70.42/2
    shell=shell.cut(rounded(46.4,71.02,-2.4-SEAM+.1,0,y=screen_y,z=SEAM-.1))
    for x,y in DISPLAY_CLAMPS:
        shell=shell.cut(cylinder(.77,3.4,x,y,-6.1))

    # USB recess floor at Y=2.5; J1 mouth is Y=3.006 in unmodified PCB.
    shell=shell.union(bottom_cut(16,9,1.4,USB_X,USB_Z,0,2.95))
    shell=shell.cut(bottom_cut(10.6,4.5,.65,USB_X,USB_Z,-1,4.1))
    shell=shell.cut(bottom_cut(14.2,7.4,.8,USB_X,USB_Z,-1,2.5))
    shell=shell.cut(along_y(3.4,4.6,SMA_X,78.2,SMA_Z))
    # Downward cable body envelope is a reference; 2-mm roof is the nut land.
    shell=shell.cut(along_y(6,2,SMA_X,78,SMA_Z))
    shell=shell.cut(along_y(3.65,5,10.25,78,-13))
    shell=shell.cut(along_x(3.65,5,23.4,29.7,-13))
    for y in (45.6,61.6):
        shell=shell.cut(along_x(1.35,5,-28,y,-13))
    # For a separate power key, drill through this blind pilot after confirming wiring.
    shell=shell.cut(along_x(3.25,3.1,22.6,17,-13))
    for x in (-8.8,-6.4,-4,-1.6,.8):
        shell=shell.cut(bottom_cut(1.2,7,0,x,SPEAKER_Z,-.3,2.35))

    # Tabs hold the battery and radio trays. Screws enter from rear.
    battery_tabs=[(-23.8,30),(23.8,66)]
    radio_tabs=[(-23.8,45),(23.8,68.5)]
    for centers,z in [(battery_tabs,-10.55),(radio_tabs,-18.5)]:
        for x,y in centers:
            x0,x1=sorted((math.copysign(23.0,x),math.copysign(25.6,x)))
            shell=shell.union(rounded(x1-x0,5,3.7,.36,(x0+x1)/2,y,z))
            shell=shell.cut(cylinder(.72,3.35,x,y,z-.05))

    clamps=edge_clamp_positions()
    for i,(sign,y) in enumerate(clamps,21):
        x0,x1=sorted((sign*22.35,sign*25.1))
        ledge=block(x0,y-2,PCB_TOP,x1,y+2,PCB_TOP+3.0).cut(shell)
        add(f'{i:02d}_pcb_edge_seat',ledge,'Bond to the inner wall after inserting display, align with rear cover pad.')
    # Positive Y stops bear only on the board edges, away from USB and cables.
    for low,high in [(1.7,3.57),(78.22,80.28)]:
        for x in ((-16,3) if low<4 else (-16,16)):
            shell=shell.union(block(x-.8,low,PCB_BOTTOM-.2,x+.8,high,PCB_TOP+.42))
    shell=shell.cut(rounded(45.98,70.60,-2.4-SEAM+.1,0,y=screen_y,z=SEAM-.1))
    add('01_front_housing',shell,'Front shell with actual J1 opening, SMA, encoder bores, PCB edge ledges and tray bosses.')

    cover=octagon(W-.12,H-.12,5.5,-DEPTH).extrude(1.85)
    # Alignment pegs borne on the face of the rear cover, outside the PCB outline.
    for sign,y in clamps:
        x0,x1=sorted((sign*22.45,sign*24.35))
        cover=cover.union(block(x0,y-1.35,-29.66,x1,y+1.35,PCB_BOTTOM-.25))
    for x,y in SCREWS:
        cover=cover.cut(cylinder(1.27,2.2,x,y,-31.6)).cut(cylinder(2.35,1.35,x,y,-31.55))
    for x in (-5.5,5.5):
        cover=cover.cut(cylinder(1.25,2.2,x,57,-31.6))
    cover=cover.cut(cylinder(.72,2.2,MIC_X,MIC_Y,-31.6))
    add('02_rear_cover',cover,'Rear cover, PCB soft preload pads, MIC1 opening and clip holes.')

    # Open cage and two strap slots. No hard compression on the pouch.
    battery=open_ring(0,44,29.7,46.5,-12.05,-10.55,2.0)
    for x in (-14.15,14.15):
        battery=battery.union(rounded(1.4,46.5,4.1,.48,x,44,-10.55))
    for x,y in battery_tabs:
        x0,x1=sorted((math.copysign(13,x),math.copysign(24.5,x)))
        battery=battery.union(rounded(x1-x0,4.6,1.5,.6,(x1+x0)/2,y,-12.05))
        battery=battery.cut(cylinder(.91,1.9,x,y,-12.25))
    for y in (33,55):
        battery=battery.union(rounded(28.5,3.2,1.5,.6,0,y,-12.05))
    add('03_battery_cradle',battery,'Soft pouch sample bay, 26 x 43 x 5.0 mm, foam/adhesive strap, pull-tab side access.')

    lte=open_ring(0,55,22.6,22.6,-20,-18.5,1.6)
    for x in (-10.95,10.95):
        lte=lte.union(rounded(1.25,22.6,3.1,.45,x,55,-18.5))
    # The right arm bends up outside the footprint of nearby headers.
    for x,y in radio_tabs:
        side=math.copysign(1,x)
        lo,hi=sorted((side*10.2,side*24.5))
        arm_y=min(max(y,45),68.2)
        lte=lte.union(rounded(hi-lo,4.4,1.5,.55,(lo+hi)/2,arm_y,-20))
        if y!=arm_y:
            lte=lte.union(rounded(2.6,abs(y-arm_y)+4.4,1.5,.55,math.copysign(23.25,x),(y+arm_y)/2,-20))
        lte=lte.cut(cylinder(.91,2,x,y,-20.2))
    add('04_ml307_cradle',lte,'ML307R Tiny CORE parallel cradle; open ends for cable; foam strap for trial.')

    # The thin speaker lies flat over the bottom outlet, port facing the floor.
    spk=bottom_cut(17.5,13.5,1,-4,SPEAKER_Z,2.14,5.46)
    spk=spk.cut(bottom_cut(15.55,11.55,.5,-4,SPEAKER_Z,2.68,5.56))
    spk=spk.cut(bottom_cut(12.8,9.3,.5,-4,SPEAKER_Z,2.03,2.72))
    spk=spk.cut(block(-13,4,-10,-9,5.6,-6))
    spk=spk.cut(block(-13,1.9,-2.42,5,5.6,0))
    add('05_speaker_cradle',spk,'Adhesive-seated speaker cradle with port and lead exit; use compliant gasket.')

    ptt=block(-24.48,46.1,-18,-19.6,61.1,-8)
    ptt=ptt.cut(block(-24.51,48.1,-15.6,-19.45,59.1,-10.4))
    for y in (46.9,60.3):
        ptt=ptt.cut(along_x(1.0,5.2,-24.6,y,-13))
    for y in (45.6,61.6):
        ptt=ptt.cut(along_x(1.4,2,-25,y,-13))
    ptt=ptt.cut(shell)
    add('06_ptt_switch_bracket',ptt,'Separate trial bracket for a wired switch; available pocket 11 x 5.2 mm. Adhesive trial location.')
    add('07_sma_hole_test',along_y(7.3,2,0,0,0).cut(along_y(3.4,2.4,0,-.2,0)),
        'Independent SMA coupon, same 2 mm thickness and diameter as chassis. Exclude from assembly.')

    earlier=rev_b()
    for name,new in [('05_front_cover_fit_gauge','08_front_cover_fit_gauge'),
                     ('10_ptt_cap','13_ptt_cap'),('11_ptt_trim','14_ptt_trim')]:
        item,color=earlier[name]
        add(new,item,'Rev B exterior; cosmetic / geometry sample.',color)
    for i,name in enumerate(k for k in earlier if 'display_retainer' in k):
        dy=DISPLAY_CLAMPS[i][1]-CLAMP_CENTERS[i][1]
        add(f'{i+9:02d}_display_retainer',earlier[name][0].translate((0,dy,0)),'Trial screen retaining clip, requires soft shim.', 'black')
    channel=earlier['13_channel_knob_fit_gauge'][0]
    volume=earlier['15_volume_knob_fit_gauge'][0]
    add('15_channel_knob_sample',channel,'Cosmetic sample. Adapt bore to selected encoder shaft and engagement length.','black')
    add('16_volume_knob_sample',volume,'Cosmetic sample. Low height; adapt shaft interface and press travel.','black')
    ring=earlier['12_channel_ring'][0].cut(along_y(3.7,3,10.25,82,-13))
    add('17_channel_ring',ring,'Separate accent ring with encoder bushing clearance.','red')
    clip=earlier['16_belt_clip_fit_gauge'][0].translate((0,0,-(DEPTH-26)))
    add('18_clip_fit_gauge',clip,'Reference belt clip test piece; rear through-fasteners; fit with PCB removed.','black')
    add('19_pcb_print_check',footprint_sweep(PCB_BOTTOM,PCB_TOP),'Bare v0.6 PCB outline gauge from board file. No drilling.')
    add('20_screen_print_check',rounded(45.8,70.42,1.0,0,y=screen_y,z=-3.4),'Panel outline gauge, Yingruida drawing page 6. Excludes FPC tail.','screen')

    add('R01_battery',block(-13,22.5,-10.55,13,65.5,-5.55),'26 x 43 x 5.0 reserve, match selected cell including tab/PCM separately.',reference=True)
    add('R02_ml307',block(-10,45,-18.5,10,64,-12.5),'20 x 19 x 6 LeLian Tiny CORE, excluding harness/SIM service.',reference=True)
    add('R03_speaker',bottom_cut(15,11,.12,-4,SPEAKER_Z,2.72,5.22),'CMS-151125-078SP envelope.',reference=True)
    add('R04_channel_encoder',block(3.25,72,-20,17.25,80,-6).cut(channel),'14 x 8 x 14 packaging estimate, mock spindle excluded. M7 mounting bore.',reference=True)
    add('R05_volume_encoder',block(17.7,22.7,-20,24.75,36.7,-6).cut(volume),'7.05 x 14 x 14 packaging estimate, mock spindle excluded.',reference=True)
    add('R06_sma_nut_tool',along_y(6,5,SMA_X,82,SMA_Z),'12 mm diameter bearing/approach reference outside/at panel. See README.',reference=True)
    add('R07_sma_cable_body',along_y(5.5,9,SMA_X,71,SMA_Z),'Illustrative max body zone behind roof, no coax bend model.',reference=True)
    add('R08_discrete_power_switch',block(20.4,13.5,-16.5,24.2,20.5,-9.5),'Optional power switch envelope; pilot is blind by default.',reference=True)
    add('R09_usb_plug_nose',bottom_cut(9.2,3.25,.55,USB_X,USB_Z,-4,USB['mouth_y']),'Approximate plug metal nose approach to J1 mouth.',reference=True)
    add('R10_usb_plug_housing',bottom_cut(13.3,6.5,1,USB_X,USB_Z,-8,2.45),'Plug housing gauge; check your cable first.',reference=True)
    add('R11_mic_gasket',cylinder(1.52,3.92,MIC_X,MIC_Y,-29.62)
        .cut(cylinder(.72,4.2,MIC_X,MIC_Y,-29.7)),'Provisional compliant rear MIC seal, axial gap 3.95.',reference=True)
    add('R13_display_fpc_exit',block(-8,5.55,-6.2,6,13.6,-3.4),
        'Short local corridor behind the panel only; route and extension to J3 require actual flex and adapters.',reference=True)
    return parts,references,cols,notes,clamps


def export(target):
    for folder in ('STEP_parts','STL_print','REFERENCE_ONLY'):
        (target/folder).mkdir(parents=True,exist_ok=True)
    parts,references,colors,notes,clamps=build()
    physical={n:s for n,s in parts.items() if not n.startswith('07_')}
    modeled_copper=dict(components())
    report={
        'units':'mm','PCB_contact_sites':clamps,'J1':{'x':USB_X,'z':USB_Z,'mouth_y':USB['mouth_y']},
        'physical_intersections':pairwise_hits(physical,physical),
        'pcb_region_conflicts':pairwise_hits(physical,modeled_copper),
        'reserve_vs_parts':pairwise_hits(references,physical),
        'reserve_vs_pcb_regions':pairwise_hits(references,modeled_copper),
        'relocation_validation':{},
    }
    print(json.dumps({k:v for k,v in report.items() if k.endswith(('conflicts','intersections','parts','regions'))},indent=2),flush=True)
    for n,s in physical.items():
        if n.startswith(('01_','03_','04_','05_','06_')):
            report['relocation_validation'][n]=pairwise_hits({'pcb_rear_insertion_sweep':footprint_sweep(SEAM-2,PCB_TOP)},{n:s})
    screen_sweep=rounded(45.8,70.42,-2.4-SEAM+2,0,y=H-(9.5-3.82)-70.42/2,z=SEAM-2)
    report['bare_screen_insertion_before_subassemblies']=pairwise_hits(
        {'screen_rear_insertion_sweep':screen_sweep},{'01_front_housing':parts['01_front_housing']})
    (target/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    if '--check' in sys.argv:
        return
    assembly=cq.Assembly(name='Voxi_Talk_RevC_PCB_v06_Prototype')
    for name,s in parts.items():
        assert s.solids().size()==1 and s.val().isValid(),name
        step=target/'STEP_parts'/f'{name}.step'
        cq.exporters.export(s,str(step))
        readback=cq.importers.importStep(str(step))
        assert readback.solids().size()==1 and readback.val().isValid(),name
        pose=s
        if name.startswith('01_'):
            pose=pose.rotate((0,0,0),(0,1,0),180)
        elif name.startswith(('05_','07_','15_','17_')):
            pose=pose.rotate((0,0,0),(1,0,0),90)
        elif name.startswith(('13_','14_','16_')):
            pose=pose.rotate((0,0,0),(0,1,0),90)
        bb=bounds(pose.val())
        stl=target/'STL_print'/f'{name}.stl'
        cq.exporters.export(pose.translate((-bb.center.x,-bb.center.y,-bb.zmin)),str(stl),tolerance=.024,angularTolerance=.11)
        mesh=trimesh.load_mesh(stl)
        assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume>0 and abs(mesh.bounds[0,2])<.0002,name
        if name in physical:
            assembly.add(s,name=name,color=cq.Color(*COLORS[colors[name]]))
        print('OK',name,flush=True)
    step=target/'Voxi_Talk_27_RevC_Assembly.step'
    assembly.export(str(step))
    assert cq.importers.importStep(str(step)).solids().size()==len(physical)
    assembly.export(str(target/'Voxi_Talk_27_RevC_Preview.glb'))
    for name,s in references.items():
        cq.exporters.export(s,str(target/'REFERENCE_ONLY'/f'{name}.step'))
        assembly.add(s,name=name,color=cq.Color(.18,.65,.35,.55))
    shapes=cq.Compound.makeCompound([s.val() for s in modeled_copper.values()])
    cq.exporters.export(shapes,str(target/'REFERENCE_ONLY'/'R12_PCB_component_keepouts.step'))
    assembly.add(shapes,name='R12_PCB_component_keepouts',color=cq.Color(.98,.58,.12,.46))
    assembly.export(str(target/'REFERENCE_ONLY'/'Voxi_Talk_RevC_Stackup_Reference.step'))
    (target/'part_notes.json').write_text(json.dumps(notes,indent=2),encoding='utf-8')
    report['export_verified']={'part_step_and_stl':len(parts),'assembly_solids':len(physical)}
    (target/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':
    export(Path(sys.argv[1]))
