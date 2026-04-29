"""
ESPa Mini v2 — Enclosure Generator  (v7)
=========================================
Water-resistant enclosure for outdoor/wet mounting.

v7 changes (post second-print feedback):
  - Fixed lid height: lid now accounts for ledge height (sits ON ledge, not inside channel)
  - Enlarged thumb notches (R 8→12, depth 5→7) — usable grip for opening
  - Lowered hold-down arms (clearance 2→1mm) — PCB held more snugly
  - Moved L/R PCB stands to Y=5 and Y=44 — clear of through-hole pins underneath
  - Moved L/R stands inward (LIP_CLEAR 2→1mm) — halves horizontal PCB play
  - Increased text size (14→18pt) — larger counter in 'a' prints cleanly on FDM
  - Added support ribs under ledge tracks — eliminates stringing on long overhangs
  - Repositioned snap grooves/bumps to avoid enlarged thumb scoops
  - Reduced width (PCB_GAP 7→5mm) — tighter enclosure, less wasted space
  - Shortened lower hold-down arm (4→3mm) — was hitting RJ-45 connector

v6 changes (post first-print feedback):
  - Scaled up: more PCB clearance, wider corridor, roomier baffle spacing
  - Removed press-fit post (too fragile/imprecise for FDM)
  - Added gentle PCB edge guides (drop-in, no force required)
  - Guides avoid USB and RJ45 connector areas (Y edges clear)
  - Reduced snap bumps: 2 only (1 per long wall) — gentle friction
  - Thicker ledge (3mm) — no stringing/drooping during print
  - Thicker lid roof (3.5mm) and walls (2.5mm) — structurally sound
  - Fixed lid interior hollow — no wasted thin shelf at opening
  - Thicker baffles and wider gaps — natural cable bend

Output files:
  assembly_base.stl  — base (print right-side up)
  assembly_pcb.stl   — PCB positioned inside (viewer only)
  assembly_lid.stl   — lid positioned inside (flip for printing)

Coordinate system:  XY centered, Z=0 = interior floor, Y- = connector end
All units: mm
"""

from build123d import (
    BuildPart, BuildSketch, BuildLine,
    RectangleRounded, Rectangle, Circle, Text, Line,
    Plane, Mode, Align, FontStyle,
    extrude, export_stl,
    Locations, Compound, Location, Vector,
    import_step,
)

# ============================================================
# PCB DIMENSIONS (from STEP analysis)
# ============================================================
PCB_W = 32.39
PCB_L = 50.90
PCB_T = 2.54

RJ45_H = 13.58           # Tallest component above PCB top
COMP_BELOW = 2.38        # Through-hole pins below PCB bottom

# ============================================================
# ENCLOSURE PARAMETERS
# ============================================================
WALL = 2.0               # 5 perimeters at 0.4mm — solid, saves filament vs 2.5
FLOOR = 1.5              # 1.5mm — ~4 perimeters at 0.4mm nozzle, plenty strong
PCB_GAP = 4.0            # Tight — wall meets shelf edge, no wasted space
CORNER_R = 2.0           # Slightly more rounding

# -- Vertical --
STANDOFF_H = 2.5         # PCB above floor (just above pin tips — saves 1.5mm height)
COMP_CLEAR = 3.0         # Comfortable headroom above tallest component

# -- Cable corridor --
CORRIDOR_DEPTH = 40.0    # Room for RJ45 plug + boot + cable slack
CABLE_ENTRY_W = 22.0     # Wide — easy cable threading
CABLE_ENTRY_H = 22.0     # Tall — room for plug + boot

# -- Snap-fit / lid --
LID_GAP = 0.4            # Generous tolerance — easy open/close
LEDGE_W = 3.0            # Thick ledge — clean overhang printing
LEDGE_H = 3.0            # Tall ledge — solid support
SNAP_BUMP = 0.15         # Barely-there — easy open/close is priority
SNAP_BUMP_H = 1.0        # Short bumps
SNAP_TAB_W = 10.0        # Wide tabs for smooth engagement

# -- Seal lip --
SEAL_LIP_W = 0.8
SEAL_LIP_H = 2.0

# -- Thumb notches --
THUMB_R = 9.0              # Sized to clear ledge track (max ~10mm before intersection)
THUMB_DEPTH = 7.0          # Deeper scoop for better finger purchase

# -- Mounting tabs --
MOUNT_TAB_W = 14.0
MOUNT_TAB_D = 10.0
MOUNT_SCREW_DIA = 4.5

# -- PCB support shelves --
SHELF_W = 6.0             # lip + clearance + 1mm PCB overlap — NOT connected to wall (saves filament)
SHELF_L = 30.0            # Length of each shelf (Y) — generous bearing area
LIP_W = 3.0               # Raised wall on shelf (X stop) — chunky, printable
LIP_H = 3.0               # Lip height above shelf surface
LIP_CLEAR = 1.0           # Clearance between lip inner face and PCB edge (tighter = less wobble)
Y_STOP_H = 2.0            # Y+ ledge rises this far above PCB rest surface

# -- Y- connector-gap arms --
ARM_H_ABOVE_PCB = 4.0     # Arms extend 4mm above PCB surface (into connector gap)
ARM_Y_THICK = 2.0         # Arm thickness in Y direction

# -- PCB hold-down arms (X+ side) --
HOLD_ARM_OVERHANG = 2.0   # How far arm extends past PCB right edge (inward)
HOLD_ARM_CLEAR = 1.0      # Clearance above PCB top surface — snug but still easy to insert
HOLD_ARM_THICK = 2.0      # Arm thickness (Z)
HOLD_ARM_LEN = 6.0        # Default arm length (Y) — overridden per arm below

# -- Cable tie anchor --
TIE_POST_H = 4.0          # Post height (just enough for cable + tie)
TIE_POST_W = 2.0          # Post width (X direction)
TIE_POST_D = 2.0          # Post depth (Y direction)
TIE_SLOT_W = 3.5          # Gap between posts (zip tie is ~3mm wide)
TIE_BRIDGE_T = 1.5        # Bridge bar thickness (Z)

# -- Text --
ENGRAVE_DEPTH = 0.8        # Shallow engrave — clean on FDM
FONT_SIZE = 14             # Lid text — fits nicely, counter of 'a' still printable
FONT_SIZE_FLOOR = 10       # Floor text — smaller, fits in corridor

# ============================================================
# DERIVED DIMENSIONS
# ============================================================
INT_W = PCB_W + 2 * PCB_GAP
INT_L = PCB_L + 2 * PCB_GAP + CORRIDOR_DEPTH
INT_H = STANDOFF_H + PCB_T + RJ45_H + COMP_CLEAR

EXT_W = INT_W + 2 * WALL
EXT_L = INT_L + 2 * WALL

# The PCB is shifted toward Y+ to leave corridor on Y-
PCB_CENTER_Y = CORRIDOR_DEPTH / 2

PCB_X0 = -PCB_W / 2
PCB_X1 = PCB_W / 2
PCB_Y0 = PCB_CENTER_Y - PCB_L / 2   # Connector edge (Y-)
PCB_Y1 = PCB_CENTER_Y + PCB_L / 2   # Far edge (Y+)

INT_X0, INT_X1 = -INT_W / 2, INT_W / 2
INT_Y0, INT_Y1 = -INT_L / 2, INT_L / 2

SPLIT_ABOVE_PCB = 6.0
BASE_INT_H = STANDOFF_H + PCB_T + SPLIT_ABOVE_PCB
BASE_EXT_H = FLOOR + INT_H + WALL

LEDGE_Z = FLOOR + BASE_INT_H
LID_EXT_W = INT_W - 2 * LID_GAP
LID_EXT_L = INT_L - 2 * LID_GAP
LID_TOTAL_H = BASE_EXT_H - LEDGE_Z - LEDGE_H    # Lid sits ON TOP of ledge (can't fit into channel)
ROOF = 1.5                                       # Thinner roof — saves filament, still solid
LID_INT_H = LID_TOTAL_H - ROOF                   # Hollow all the way to the opening

print("=" * 55)
print("  eSpa Mini v2 Enclosure (v7 — second-print revision)")
print("=" * 55)
print(f"PCB:          {PCB_W:.1f} x {PCB_L:.1f} x {PCB_T:.1f} mm")
print(f"Interior:     {INT_W:.1f} x {INT_L:.1f} x {INT_H:.1f} mm")
print(f"External:     {EXT_W:.1f} x {EXT_L:.1f} x {BASE_EXT_H:.1f} mm")
print(f"Corridor:     {CORRIDOR_DEPTH:.0f} mm deep")
print(f"PCB gap:      {PCB_GAP:.0f} mm per side")
print(f"PCB Y:        {PCB_Y0:.1f} to {PCB_Y1:.1f}")


# ============================================================
# BUILD BASE
# ============================================================
print("\nBuilding base...")
ic = max(CORNER_R - WALL, 0.5)

with BuildPart() as base:
    # -- Outer shell --
    with BuildSketch():
        RectangleRounded(EXT_W, EXT_L, CORNER_R)
    extrude(amount=BASE_EXT_H)

    # -- Hollow interior (open top) --
    with BuildSketch(Plane.XY.offset(FLOOR)):
        RectangleRounded(INT_W, INT_L, ic)
    extrude(amount=BASE_EXT_H - FLOOR, mode=Mode.SUBTRACT)

    # -- Internal ledge for lid (U-shape: sides + back, open at Y-) --
    # Both side arms run the full interior length to the Y- wall.
    # No material across Y- — the bug-shield tongue goes there.
    for lx in [INT_X0 + LEDGE_W / 2, INT_X1 - LEDGE_W / 2]:
        with BuildSketch(Plane.XY.offset(LEDGE_Z)):
            with Locations([(lx, 0)]):
                Rectangle(LEDGE_W, INT_L)
        extrude(amount=LEDGE_H)
    # Back crossbar (Y+)
    with BuildSketch(Plane.XY.offset(LEDGE_Z)):
        with Locations([(0, INT_Y1 - LEDGE_W / 2)]):
            Rectangle(INT_W - 2 * LEDGE_W, LEDGE_W)
    extrude(amount=LEDGE_H)

    # -- Support ribs under ledge tracks (prevents stringing on long FDM overhangs) --
    LEDGE_RIB_SPACING = 25.0
    LEDGE_RIB_THICK = 2.0
    for lx in [INT_X0 + LEDGE_W / 2, INT_X1 - LEDGE_W / 2]:
        rib_y = INT_Y0 + LEDGE_RIB_SPACING / 2
        while rib_y < INT_Y1 - LEDGE_RIB_SPACING / 4:
            with BuildSketch(Plane.XY.offset(FLOOR)):
                with Locations([(lx, rib_y)]):
                    Rectangle(LEDGE_W, LEDGE_RIB_THICK)
            extrude(amount=LEDGE_Z - FLOOR)
            rib_y += LEDGE_RIB_SPACING

    # -- Snap-fit grooves (4 total — 2 per long wall, flanking thumb scoops) --
    snap_groove_z = LEDGE_Z + LEDGE_H + SNAP_BUMP_H + 0.5  # Aligns with lid bump position
    snap_groove_h = SNAP_BUMP_H + 0.5
    snap_groove_w = SNAP_TAB_W + 1.0
    snap_groove_depth = SNAP_BUMP + 0.2
    snap_y_offsets = [-20.0, 20.0]   # Either side of thumb scoop (R=12mm, enlarged)

    for side_x, x_dir in [(INT_W / 2, 1), (-INT_W / 2, -1)]:
        for sy in snap_y_offsets:
            with BuildSketch(Plane(
                origin=(side_x, sy, snap_groove_z),
                x_dir=(0, 1, 0),
                z_dir=(x_dir, 0, 0)
            )):
                Rectangle(snap_groove_w, snap_groove_h)
            extrude(amount=snap_groove_depth, mode=Mode.SUBTRACT)

    # -- PCB support shelves with guide lips --
    # Two freestanding shelves (not connected to wall — saves filament).
    # Each shelf is split into two 10mm segments aligned with the hold-down
    # arm Y positions.  On X+ side, the upper lip extends upward to connect
    # with the hold-down arm — creating a continuous column for strength.
    #
    #   Wall  [gap]  shelf — lip |  1mm  | PCB edge ...
    #
    # Gap between lip inner faces = PCB_W + 2*LIP_CLEAR = 34.4mm
    # PCB width = 32.4mm  →  2mm clearance per side
    SHELF_SEG = 10.0  # Each segment length (Y)
    # Segments aligned with hold-down arm Y positions
    seg_positions = [
        (5.0,  SHELF_SEG),   # Lower — below pin headers, clear PCB underside
        (44.0, SHELF_SEG),   # Upper — above pin headers, clear PCB underside
    ]
    lip_inner_face_x = PCB_W / 2 + LIP_CLEAR  # 18.2mm from center
    # Height for the connecting lip: extends from standoff top to arm top
    connect_lip_h = PCB_T + HOLD_ARM_CLEAR + HOLD_ARM_THICK  # ~6.5mm
    for sx_sign in [-1, 1]:
        shelf_x = sx_sign * lip_inner_face_x  # Centered on lip zone, gap to wall
        lip_cx = sx_sign * (lip_inner_face_x + LIP_W / 2)
        for i, (seg_y, seg_len) in enumerate(seg_positions):
            # Shelf platform segment (floor to standoff height)
            with BuildSketch(Plane.XY.offset(FLOOR)):
                with Locations([(shelf_x, seg_y)]):
                    Rectangle(SHELF_W, seg_len)
            extrude(amount=STANDOFF_H)
            # Guide lip — on X+ upper segment, extend to connect with arm
            is_xplus = (sx_sign == 1)
            lip_h = connect_lip_h if is_xplus else LIP_H
            with BuildSketch(Plane.XY.offset(FLOOR + STANDOFF_H)):
                with Locations([(lip_cx, seg_y)]):
                    Rectangle(LIP_W, seg_len)
            extrude(amount=lip_h)

    # -- Y- retention: base ledge (PCB top height) --
    # The PCB leans on this ledge when vertical — assume zero clearance at Y-.
    # Ledge inner face positioned at PCB_Y0 - 0.3mm (just touching).
    # Ledge rises to STANDOFF_H + PCB_T = full PCB top surface.
    # This supports the entire PCB edge when a cable is pulling it down.
    ystop_y_front = PCB_Y0 - 0.3 - ARM_Y_THICK / 2  # Inner face ~0.3mm from PCB edge
    base_ledge_h = STANDOFF_H + PCB_T  # Full PCB height
    with BuildSketch(Plane.XY.offset(FLOOR)):
        with Locations([(0, ystop_y_front)]):
            Rectangle(INT_W, ARM_Y_THICK)
    extrude(amount=base_ledge_h)

    # -- Full-width Y+ ledge --
    # Prevents PCB sliding toward Y+ (upward when mounted vertically).
    # PCB leans away from this, so keep 2mm clearance.
    y_plus_gap = 2.0
    ystop_y_back = PCB_Y1 + y_plus_gap + ARM_Y_THICK / 2
    with BuildSketch(Plane.XY.offset(FLOOR)):
        with Locations([(0, ystop_y_back)]):
            Rectangle(INT_W, ARM_Y_THICK)
    extrude(amount=base_ledge_h)

    # -- PCB hold-down arms (X+ side only) --
    # Two arms extending from the X+ wall, overhanging the PCB right edge.
    # PCB inserts by angling left-edge-down first, then swinging right edge
    # under these arms.  2mm clearance + 2mm overhang → gentle tilt to insert.
    # Generous clearance — FDM tolerance friendly, no force needed.
    #
    # Arm positions (enclosure Y coords):
    #   Y=8   — above RJ-45 connector area, below buttons
    #   Y=43  — above pin headers, near PCB top
    hold_arm_z = FLOOR + STANDOFF_H + PCB_T + HOLD_ARM_CLEAR
    hold_arm_inner_x = PCB_X1 - HOLD_ARM_OVERHANG
    hold_arm_w = INT_W / 2 - hold_arm_inner_x
    hold_arm_cx = (hold_arm_inner_x + INT_W / 2) / 2
    hold_arms = [
        (5.0, 2.0),    # Near RJ-45 — minimal length, max space for PCB to slide right
        (44.0, 6.0),   # Above pin headers — clear PCB underside
    ]
    for arm_y, arm_len in hold_arms:
        with BuildSketch(Plane.XY.offset(hold_arm_z)):
            with Locations([(hold_arm_cx, arm_y)]):
                Rectangle(hold_arm_w, arm_len)
        extrude(amount=HOLD_ARM_THICK)

    # -- Cable entry hole (Y- wall) --
    cable_z = FLOOR + CABLE_ENTRY_H / 2
    cable_cut_depth = WALL + LEDGE_W + 2.0
    with BuildSketch(Plane(
        origin=(0, -EXT_L / 2, cable_z),
        x_dir=(1, 0, 0), z_dir=(0, 1, 0)
    )):
        RectangleRounded(CABLE_ENTRY_W, CABLE_ENTRY_H, 2.0)
    extrude(amount=cable_cut_depth, mode=Mode.SUBTRACT)

    # -- Cable tie anchor (strain relief) --
    # Closed rectangular loop on X+ wall: post on X- side, wall on X+ side,
    # bridge on top connecting them.  Zip tie threads through the tunnel.
    # Cable runs in Y direction alongside the X+ wall toward RJ-45.
    tie_y = INT_Y0 + 8.0   # 8mm inside from Y- interior wall
    # Post sits AWAY from wall — offset by slot width so the gap is between post and wall
    tie_post_x = INT_W / 2 - TIE_SLOT_W - TIE_POST_D / 2
    # Post rising from floor (forms X- side of the loop)
    with BuildSketch(Plane.XY.offset(FLOOR)):
        with Locations([(tie_post_x, tie_y)]):
            Rectangle(TIE_POST_D, TIE_POST_W)
    extrude(amount=TIE_POST_H)
    # Bridge on top connecting post to wall (closes the loop)
    bridge_w = TIE_POST_D + TIE_SLOT_W  # spans from post outer edge to wall face
    bridge_cx = INT_W / 2 - bridge_w / 2
    with BuildSketch(Plane.XY.offset(FLOOR + TIE_POST_H)):
        with Locations([(bridge_cx, tie_y)]):
            Rectangle(bridge_w, TIE_POST_W)
    extrude(amount=TIE_BRIDGE_T)

    # -- Square off Y+ corners for clean tab junction --
    for fx in [-(EXT_W / 2 - CORNER_R / 2), EXT_W / 2 - CORNER_R / 2]:
        with BuildSketch():
            with Locations([(fx, EXT_L / 2 - CORNER_R / 2)]):
                Rectangle(CORNER_R, CORNER_R)
        extrude(amount=BASE_EXT_H)

    # -- Mounting tabs (rounded outer corners, straight junction) --
    tab_r = min(3.0, MOUNT_TAB_D / 2 - 0.1)
    tab_total_d = MOUNT_TAB_D + tab_r
    tab_cy = EXT_L / 2 + tab_total_d / 2 - tab_r
    screw_cy = EXT_L / 2 + MOUNT_TAB_D / 2
    for tab_x in [-EXT_W / 2 + MOUNT_TAB_W / 2, EXT_W / 2 - MOUNT_TAB_W / 2]:
        with BuildSketch(Plane.XY):
            with Locations([(tab_x, tab_cy)]):
                RectangleRounded(MOUNT_TAB_W, tab_total_d, tab_r)
        extrude(amount=FLOOR)

        with BuildSketch(Plane.XY.offset(-0.1)):
            with Locations([(tab_x, screw_cy)]):
                Circle(MOUNT_SCREW_DIA / 2)
        extrude(amount=FLOOR + 0.2, mode=Mode.SUBTRACT)

    # -- Thumb scoops --
    for side_x, z_dir in [(-EXT_W / 2, (1, 0, 0)), (EXT_W / 2, (-1, 0, 0))]:
        with BuildSketch(Plane(
            origin=(side_x, 0, BASE_EXT_H),
            x_dir=(0, 1, 0), z_dir=z_dir
        )):
            Circle(THUMB_R)
        extrude(amount=THUMB_DEPTH, mode=Mode.SUBTRACT)

base_part = base.part
bb = base_part.bounding_box()
print(f"Base: {bb.max.X - bb.min.X:.1f} x {bb.max.Y - bb.min.Y:.1f} x {bb.max.Z - bb.min.Z:.1f} mm")
print(f"  (2 mounting tabs extend {MOUNT_TAB_D:.0f}mm beyond back wall)")


# ============================================================
# BUILD LID
# ============================================================
print("Building lid...")
lc = max(CORNER_R - WALL - LID_GAP, 0.3)

with BuildPart() as lid:
    # Main lid body
    with BuildSketch():
        RectangleRounded(LID_EXT_W, LID_EXT_L, lc)
    extrude(amount=LID_TOTAL_H)

    # Hollow interior — all the way through (no thin shelf at opening)
    lw = 2.5  # Lid wall thickness (thicker for strength)
    with BuildSketch(Plane.XY.offset(ROOF)):
        RectangleRounded(LID_EXT_W - 2 * lw, LID_EXT_L - 2 * lw,
                         max(lc - lw, 0.2))
    extrude(amount=LID_INT_H, mode=Mode.SUBTRACT)

    # -- Snap bumps (4 total — 2 per long wall, flanking thumb scoops) --
    bump_z = LID_TOTAL_H - SNAP_BUMP_H - 0.5
    for sx in [-LID_EXT_W / 2 - SNAP_BUMP / 2, LID_EXT_W / 2 + SNAP_BUMP / 2]:
        for sy in [-20.0, 20.0]:
            with BuildSketch(Plane.XY.offset(bump_z)):
                with Locations([(sx, sy)]):
                    Rectangle(SNAP_BUMP, SNAP_TAB_W)
            extrude(amount=SNAP_BUMP_H)

    # -- Engraved "eSpa" text (Z=0 face becomes visible top after flip) --
    text_plane = Plane(
        origin=(0, 0, ENGRAVE_DEPTH),
        x_dir=(1, 0, 0),
        z_dir=(0, 0, -1),
    )
    with BuildSketch(text_plane):
        Text("eSpa", font_size=FONT_SIZE,
             align=(Align.CENTER, Align.CENTER),
             font_style=FontStyle.BOLD)
    extrude(amount=ENGRAVE_DEPTH, mode=Mode.SUBTRACT)

    # -- Bug shield tongue (cable entry protection) --
    # Now spans nearly the full interior width since the Y- ledge is removed.
    CABLE_R = 6.0   # 12mm dia — generous clearance for cable + boot
    tongue_w = CABLE_ENTRY_W + 4.0  # Just wider than cable entry hole
    tongue_t = 2.0
    tongue_r = 3.0
    tongue_hang = BASE_INT_H + LEDGE_H - 0.5  # Compensate: lid sits on ledge top, tongue must still reach floor
    tongue_y = LID_EXT_L / 2 - lw / 2

    with BuildSketch(Plane.XY.offset(LID_TOTAL_H)):
        with Locations([(0, tongue_y)]):
            RectangleRounded(tongue_w, tongue_t, min(tongue_r, tongue_t / 2 - 0.1))
    extrude(amount=tongue_hang)

    # Cable notch — cylinder through tongue thickness only
    notch_z = LID_TOTAL_H + tongue_hang
    with BuildSketch(Plane(
        origin=(0, tongue_y - tongue_t / 2 - 0.1, notch_z),
        x_dir=(1, 0, 0),
        z_dir=(0, 1, 0),
    )):
        Circle(CABLE_R)
    extrude(amount=tongue_t + 0.2, mode=Mode.SUBTRACT)

lid_part = lid.part
bb = lid_part.bounding_box()
print(f"Lid:  {bb.max.X - bb.min.X:.1f} x {bb.max.Y - bb.min.Y:.1f} x {bb.max.Z - bb.min.Z:.1f} mm")


# ============================================================
# EXPORT
# ============================================================
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
os.makedirs(OUT, exist_ok=True)
print("\nExporting...")

pcb = import_step(os.path.join(os.path.dirname(os.path.abspath(__file__)), "espa-mini-v2.step"))

PCB_STEP_XMIN, PCB_STEP_YMIN = 148.95, -121.60
dx = -(PCB_STEP_XMIN + PCB_W / 2)
dy = -(PCB_STEP_YMIN + PCB_L / 2) + PCB_CENTER_Y
dz = FLOOR + STANDOFF_H

pcb_pos = pcb.moved(Location(Vector(dx, dy, dz)))

pcb_bb = pcb_pos.bounding_box()
print(f"  PCB positioned: Z={pcb_bb.min.Z:.1f} to {pcb_bb.max.Z:.1f}")

# Position lid (flip upside down, lower into base)
lid_flip = lid_part.moved(Location(Vector(0, 0, 0), (180, 0, 0)))
lid_pos = lid_flip.moved(Location(Vector(0, 0, LEDGE_Z + LEDGE_H + LID_TOTAL_H)))  # Roof flush with base top

export_stl(base_part, f"{OUT}/assembly_base.stl")
export_stl(pcb_pos, f"{OUT}/assembly_pcb.stl")
export_stl(lid_pos, f"{OUT}/assembly_lid.stl")

# Print-ready lid: already flipped upside down, sitting on Z=0
export_stl(lid_part, f"{OUT}/lid_print.stl")
print("  assembly_base.stl / _pcb.stl / _lid.stl / lid_print.stl")

print(f"""
======= Done! =======

External size:  {EXT_W:.1f} x {EXT_L:.1f} x {BASE_EXT_H:.1f} mm

PCB retention:
  2 freestanding shelves (6mm wide, gap to wall, 1mm under PCB edge)
  Guide lips on each shelf (3mm wide × 3mm tall, outside PCB)
  Gap between lips: {PCB_W + 2*LIP_CLEAR:.1f}mm  (PCB: {PCB_W:.1f}mm = {LIP_CLEAR:.0f}mm clearance/side)
  Y- base ledge: full width, PCB-top height (PCB leans on it)
  Y+ full-width ledge (PCB-top height, 2mm clearance)
  2 hold-down arms on X+ wall (2mm overhang, {HOLD_ARM_CLEAR:.0f}mm clearance)
  Arms at Y=5 (4mm) and Y=44 (6mm) — clear of through-hole pins underneath
  PCB angles in from left, slots under right-side arms
  PCB contained in all 6 directions

Snap fit:
  4 gentle friction bumps (2 per long wall, {SNAP_BUMP}mm)
  3mm thick ledge with support ribs every 25mm — no stringing

Cable path:
  Enter {CABLE_ENTRY_W:.0f}x{CABLE_ENTRY_H:.0f}mm hole in front wall (Y-)
  Cable tie anchor on right wall (zip tie strain relief)
  -> open corridor ({CORRIDOR_DEPTH:.0f}mm) to RJ45
  Bug shield tongue on lid covers cable entry

Mounting (2 corner tabs):
  Each tab: {MOUNT_TAB_W}x{MOUNT_TAB_D}mm, {MOUNT_SCREW_DIA}mm screw hole

Files:
  assembly_base.stl   - base (print right-side up)
  assembly_pcb.stl    - PCB in position (viewer only)
  assembly_lid.stl    - lid in position (viewer only)
  lid_print.stl       - lid ready to print (already flipped, Z=0 on plate)
""")
