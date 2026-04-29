# eSpa Mini v2 — 3D Printable Enclosure

Water-resistant enclosure for the eSpa Mini v2 ESP32 PCB, designed for outdoor/sheltered mounting on timber.

![Assembly overview](images/assembly-overview.png)

## Files

| File | Description |
|------|-------------|
| `output/assembly_base.stl` | Enclosure base with mounting tabs and PCB supports — **print this** |
| `output/assembly_lid.stl` | Snap-fit lid with seal lip, bug shield, and engraved "eSpa" text — **print this** (flip first!) |
| `output/assembly_pcb.stl` | PCB model positioned inside base (viewer reference only) |
| `output/lid_print.stl` | Lid pre-flipped for printing (flat face on build plate) — **alternative: print this instead** |
| `generate_enclosure.py` | Parametric source — regenerate STLs if you change parameters |
| `espa-mini-v2.step` | PCB STEP model (used by the generator script) |
| `view.sh` | Launch the 3D viewer — `./view.sh` |
| `viewer.html` | Interactive 3D viewer (loaded by `view.py`) |

## Dimensions

- **External:** 44.4 × 102.9 × 25.1 mm (base)
- **Mounting tabs:** 14 × 10 mm, extend 10 mm beyond back wall (2 tabs, bottom corners)
- **Cable entry:** 22 × 22 mm opening on connector-end wall

## Print Settings

### Base (`assembly_base.stl`)

- **Orientation:** Print as-is (right-side up, flat bottom on bed)
- **Layer height:** 0.2 mm
- **Walls/perimeters:** 3
- **Infill:** 20%
- **Supports:** None needed
- **Material:** PLA, PETG, or ASA (ASA recommended for outdoor/UV exposure)

### Lid (`assembly_lid.stl`)

> ⚠️ **Important:** `output/assembly_lid.stl` is in assembled orientation (upside down relative to print). **Flip it 180° around the X axis** in your slicer so the flat outer face is on the build plate. Alternatively, use `output/lid_print.stl` which is already flipped and ready to print.

- **Orientation:** Flip upside down — flat "eSpa" face on the build plate
- **Layer height:** 0.2 mm
- **Walls/perimeters:** 3
- **Infill:** 15%
- **Supports:** None needed
- **Material:** Same as base

## Optional: Two-Colour "eSpa" Text

The "eSpa" engraving is 0.8 mm deep. When printing the lid upside down, the engraving is on the first 4 layers (at 0.2 mm layer height). You can use a filament swap to make the text a contrasting colour:

1. Slice the lid (flipped upside down)
2. Add a **filament change pause at layer 5** (after 0.8 mm / 4 layers)
3. Print layers 1–4 in your accent colour (e.g. blue)
4. Swap to white (or your main lid colour) and continue

### Slicer-specific instructions

- **PrusaSlicer / Bambu Studio:** Right-click the layer bar → "Add color change" at 0.8 mm
- **Cura:** Extensions → Post Processing → Add "Filament Change" at layer 5
- **OrcaSlicer:** Right-click layer slider → "Add color change" at 0.8 mm

If you have a multi-material system (Bambu AMS, Prusa MMU), you can paint the engraving region as a separate filament in the slicer.

Alternatively, print in one colour and fill the engraving with acrylic paint or epoxy for a quick contrast effect.

## Assembly

![Exploded view](images/assembly-exploded.png)

1. **Insert PCB** — Drop the board onto the corner support rails. The 4 edge guides on the long walls gently hold it in place — no force required. USB and RJ45 connectors remain fully accessible.
2. **Route cable** — Feed the Ethernet cable through the entry hole, through the cable corridor, and plug into the RJ45 connector. Secure with a zip tie through the cable tie anchor on the right wall.
3. **Attach lid** — Press the lid gently down into the base. The 2 friction bumps provide a light hold. The seal lip seats into the groove for water resistance. The bug shield tongue drops down behind the cable entry.
4. **Mount to timber** — Use two screws (4.5 mm or smaller) through the mounting tabs at the back wall corners. The tabs are coplanar with the base floor for flush mounting.

## Design Features

![Base interior](images/base-interior.png)
![PCB installed](images/pcb-installed.png)

- **Water resistance:** Seal lip/groove system on lid, full-height bug shield at cable entry
- **Gentle friction-fit lid:** 2 small bumps (1 per long wall, 0.3 mm) — easy on/off, no excessive force
- **Ergonomic removal:** Semicircular thumb scoops on both long walls
- **PCB retention:** 4 corner support rails + 4 edge guides on long walls (drop-in, connectors clear)
- **Cable protection:** Bug shield tongue with 6 mm cable notch sized for standard Cat5e/Cat6 cable
- **Print-friendly:** 3.5 mm lid roof, 2.5 mm walls/floor, 3 mm ledge — no thin sections or difficult overhangs

## Regenerating STLs

If you need to adjust parameters (wall thickness, clearances, etc.):

```bash
pip install -r requirements.txt
python generate_enclosure.py
```

Output files are written to the `output/` directory.

Requires Python 3.10+ with [build123d](https://github.com/gumyr/build123d).

## Viewer

To use the interactive 3D assembly viewer:

```bash
./view.sh
```

This starts a local server and opens the viewer in your browser. Features explode view, layer toggling, opacity controls, and collision detection.

## License

MIT — see [LICENSE](LICENSE).
