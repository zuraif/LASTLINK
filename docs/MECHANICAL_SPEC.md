# LASTLINK Mechanical Specification (Onshape Sync — Shield v5.0)

Generated from `hardware/kicad/LASTLINK'.kicad_pcb`, `hardware/kicad/LASTLINK'.kicad_sch`, `exports/lastlink_board.step`, and `GEMINI.md`.  
All linear dimensions are in **millimeters (mm)**.

---

## 1. Coordinate Systems & Drill/Place File Origin

In `LASTLINK'.kicad_pcb`, `useauxorigin` is set to `no`, so the **KiCad Drill/Place File Origin is `(0.0000, 0.0000)`**.

| Reference Frame | Origin `(0, 0)` | +X Direction | +Y Direction | Usage |
| :--- | :--- | :--- | :--- | :--- |
| **KiCad PCB Origin** | `(0.0000, 0.0000)` | Right | **Down** | Raw `.kicad_pcb` coordinates |
| **Drill/Place File (`.pos`)** | `(0.0000, 0.0000)` | Right | **Up** (`Y_pos = -Y_pcb`) | Exact `kicad-cli pcb export pos` values |
| **Board Top-Left (`BL_TL`)** | `(100.0000, 50.0000)` | Right | **Down** (`ΔY = Y_pcb - 50.0000`) | Board-local layout from top-left corner |
| **Board Bottom-Left (`Board BL`)** | `(100.0000, 168.0000)` | Right | **Up** (`Y_BL = 168.0000 - Y_pcb`) | Direct Onshape sketch coordinates (Y-up) |

---

## 2. PCB Outline (`Edge.Cuts`) & Board Stack

- **Shape**: Rounded rectangle (`65.0000 × 118.0000 mm`, `R = 5.00 mm` corners) with milled right-edge GPS coax notch (`Edge.Cuts`, stroke width `0.05 mm`)
- **Width (X)**: `65.0000 mm` (`X = 100.0000` to `165.0000 mm`; `Board BL X = 0.0000` to `65.0000 mm`)
- **Height (Y)**: `118.0000 mm` (`Y_pcb = 50.0000` to `168.0000 mm`; `Board BL Y = 0.0000` to `118.0000 mm`)
- **Board Thickness (Z)**: `1.6000 mm`
- **STEP Model**: `exports/lastlink_board.step` (`3,231,932` bytes, generated via `kicad-cli pcb export step --subst-models`)

| Feature / Corner | KiCad PCB `(X, Y)` | Drill/Place `.pos` `(X, Y)` | Board Bottom-Left `(X, Y)` |
| :--- | :--- | :--- | :--- |
| **Bottom-Left (R5 corner tangent box)** | `(100.0000, 168.0000)` | `(100.0000, -168.0000)` | `(0.0000, 0.0000)` |
| **Bottom-Right (R5 corner tangent box)** | `(165.0000, 168.0000)` | `(165.0000, -168.0000)` | `(65.0000, 0.0000)` |
| **Top-Left (R5 corner tangent box)** | `(100.0000, 50.0000)` | `(100.0000, -50.0000)` | `(0.0000, 118.0000)` |
| **Top-Right (R5 corner tangent box)** | `(165.0000, 50.0000)` | `(165.0000, -50.0000)` | `(65.0000, 118.0000)` |
| **Board Center** | `(132.5000, 109.0000)` | `(132.5000, -109.0000)` | `(32.5000, 59.0000)` |
| **GPS Coax Notch (`NOTCH_GPS`)** | `X = 162.0..165.0, Y = 90.0..98.0` | `X = 162.0..165.0, Y = -98.0..-90.0` | `X = 62.00..65.00, Y = 70.00..78.00` (`R1.5` inner fillets) |

---

## 3. Enclosure Design Rules & Tolerances (`GEMINI.md`)

- **3D-Printed Wall Thickness**: `>= 2.00 mm`
- **PCB Edge Clearance**: `>= 0.40 mm` per side
  - Minimum internal cavity: `65.80 mm (W) × 118.80 mm (H)` (w/ `R5.4 mm` internal corner fillets)
  - Minimum outer enclosure footprint (with `2.00 mm` walls): `69.80 mm (W) × 122.80 mm (H)`
- **Heat-Set Insert Bosses**: `4 × M2.5` (`H1`–`H4`, `Ø2.70 mm` drill, `Ø5.00 mm` pad, concentric with the `R5.00 mm` board corners)
- **Laser-Cut Acrylic Lid Kerf Offset**: `0.15 mm`
- **Rear LiPo Compartment**: `103450` (`34.0 × 50.0 × 10.0 mm`) LiPo sits in the Onshape rear enclosure bay behind a printed separator shelf (omitted from PCB footprint `v5.0`), plugging into `J1` (`JST-PH 2.0 mm`)

### Mounting Holes (`H1`–`H4`) & LoRa Coax Zip-Tie Anchors (`ANT_TIE1`–`ANT_TIE3`)

| Ref | Spec | KiCad PCB `(X, Y)` | Drill/Place `.pos` `(X, Y)` | Board Bottom-Left `(X, Y)` |
| :--- | :--- | :--- | :--- | :--- |
| **H1** | M2.5 (`Ø2.70 mm`, TL, `GND`) | `(105.0000, 55.0000)` | `(105.0000, -55.0000)` | `(5.0000, 113.0000)` |
| **H2** | M2.5 (`Ø2.70 mm`, TR, `GND`) | `(160.0000, 55.0000)` | `(160.0000, -55.0000)` | `(60.0000, 113.0000)` |
| **H3** | M2.5 (`Ø2.70 mm`, BL, `GND`) | `(105.0000, 163.0000)` | `(105.0000, -163.0000)` | `(5.0000, 5.0000)` |
| **H4** | M2.5 (`Ø2.70 mm`, BR, `GND`) | `(160.0000, 163.0000)` | `(160.0000, -163.0000)` | `(60.0000, 5.0000)` |
| **ANT_TIE1** | `2 × Ø2.20 mm` NPTH (`±2.75 mm` horiz) | `(110.0000, 65.5000)` | `(110.0000, -65.5000)` | `(10.0000, 102.5000)` |
| **ANT_TIE2** | `2 × Ø2.20 mm` NPTH (`±2.75 mm` horiz) | `(118.0000, 54.5000)` | `(118.0000, -54.5000)` | `(18.0000, 113.5000)` |
| **ANT_TIE3** | `2 × Ø2.20 mm` NPTH (`±2.75 mm` horiz) | `(147.0000, 54.5000)` | `(147.0000, -54.5000)` | `(47.0000, 113.5000)` |

---

## 4. Front Face (`F.Cu`) — Centered Stack & Tactile Controls

### 4.1 Centered Vertical UI (`Board BL X = 32.5000 mm`) & Lower Piezo (`X = 43.0000 mm`)
- **`D1` (`LED_D5.0mm`, Status LED)**:
  - Body Center: `Board BL (32.5000, 114.0000)` (`4.0 mm` clear above OLED body edge)
  - Footprint Pin 1 (`K`) Origin: `.pos` `(131.2300, -54.0000)` (`Pin 2 A` at `X = 133.7700`)
- **`J3` (`OLED_096_I2C_1x04`, Centered Screen)**:
  - Module Center: PCB `(132.5000, 71.5000)` | `.pos` `(132.5000, -71.5000)` | `Board BL (32.5000, 96.5000)`
  - Envelope (`27.0 × 27.0 mm`): `Board BL X = 19.00..46.00 mm`, `Y = 83.00..110.00 mm` (zero Back-side pins inside OLED envelope)
  - `1×04` Header Pins (`GND, VCC, SCL, SDA`): `Board BL X = 28.69, 31.23, 33.77, 36.31 mm` at `Board BL Y = 108.5000 mm`
- **`ANT_GPS1` (`GPS_Patch_25x25`, Front Middle)**:
  - Landing Zone Center: PCB `(132.5000, 99.5000)` | `Board BL (32.5000, 68.5000)`
  - Landing Box (`26.0 × 26.0 mm`): `Board BL X = 19.50..45.50 mm`, `Y = 55.50..81.50 mm` (solid `B.Cu` `GND` counterpoise; zero tracks/vias beneath)
- **`BZ1` (`Buzzer_12x9.5RM7.6`, `rot = -90°`)**:
  - Pin 1 (`+`) Origin: `.pos` `(143.0000, -137.2000)` | `Board BL (43.0000, 30.8000)`
  - Pin 2 (`-`): `Board BL (43.0000, 23.2000)`
  - Body Center (`Ø12.0 mm`): `Board BL (43.0000, 27.0000)` (centered inside `U1` pin corridor)

### 4.2 Edge Tactile Buttons (`6×6 mm`, `SW_PUSH_6mm`)
*(Note: `SW_PUSH_6mm` footprint origin is Pin 1; geometric switch/plunger center is offset `(+3.25, -2.25)` in `Board BL`.)*

| Ref | Function | Edge | `.pos` Origin `(X, Y)` [mm] | Body Center `Board BL (X, Y)` [mm] |
| :--- | :--- | :--- | :--- | :--- |
| **SW2** | Select (`BTN_SELECT_4`) | Left (Top) | `(106.2500, -73.7500)` | `(9.5000, 92.0000)` |
| **SW3** | Next (`BTN_NEXT_15`) | Left (Bottom) | `(106.2500, -89.7500)` | `(9.5000, 76.0000)` |
| **SW1** | SOS (`BTN_SOS_32`) | Right | `(152.2500, -103.7500)` | `(55.5000, 62.0000)` |

---

## 5. Back Face (`B.Cu`) — Modules, Side Power Switch & Passives

### 5.1 Flush Bottom USB Ports & Edge Power Switch
- **`U1` (`ESP32_DevKitC_38P_P22.86`, `22.86 mm` / `0.9 in` pitch)**:
  - Center: `.pos` `(143.0000, -140.7500)` | `Board BL (43.0000, 27.2500)`
  - Envelope (`25.40 × 54.50 mm`): `Board BL X = 30.30..55.70 mm`, `Y = 0.00..54.50 mm` (`U1` socket rows at `X = 31.57` & `54.43 mm`, pins `Y = 3.50..49.22 mm`)
  - **USB Cutout**: Flush at **`Board BL X = 43.0000 mm, Y = 0.0000 mm`**
  - **Antenna Keep-Out (`F.Cu` & `B.Cu`)**: `Board BL X = 34.00..52.00 mm`, `Y = 48.00..54.50 mm`
- **`U3` (`TP4056_USBC_Module`, daughter sockets)**:
  - Center: `.pos` `(118.0000, -153.2500)` | `Board BL (18.0000, 14.7500)`
  - Envelope (`17.50 × 27.50 mm`): `Board BL X = 9.25..26.75 mm`, `Y = 1.00..28.50 mm`
  - **USB-C Cutout**: Flush at **`Board BL X = 18.0000 mm, Y = 0.0000 mm`**
- **`SW4` (`SW_Slide_SS12D00G3_P2.54mm_Angled`, `2.54 mm` pitch)**:
  - Center: `.pos` `(103.5000, -106.0000)` | `Board BL (3.5000, 62.0000)`
  - Actuator Cutout: West edge flush at **`Board BL X = 0.0000 mm, Y = 60.50..63.50 mm`** (Switch UP = ON, DOWN = OFF)

### 5.2 Complete Back-Side Component Table (`B.Cu`)

| Ref | Function / Value | Package | `.pos` Origin `(X, Y)` [mm] | Body Center `Board BL (X, Y)` [mm] | `.pos` Rot | Side |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `U1` | `ESP32-DevKitC-38P` (`22.86 mm`) | `ESP32_DevKitC_38P_P22.86` | `(143.0000, -140.7500)` | `(43.0000, 27.2500)` | `180°` | bottom |
| `U2` | LoRa `Ra-02` (`2×8`, `22.86 mm`) | `Ra02_Breakout_2x8` | `(115.5000, -126.0000)` | `(15.5000, 42.0000)` | `180°` | bottom |
| `U3` | `TP4056_USBC` Charger | `TP4056_USBC_Module` | `(118.0000, -153.2500)` | `(18.0000, 14.7500)` | `180°` | bottom |
| `J4` | GPS `GPS6MV2` (`1×04`) | `GPS6MV2_Module_1x04` | `(151.5000, -77.0000)` | `(51.5000, 91.0000)` | `180°` | bottom |
| `J1` | Keyed LiPo (`BATT_POS / NEG`) | `JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` | `(105.0000, -144.0000)` | `(5.0000, 23.0000)` | `-90°` | bottom |
| `SW4` | `SS-12D00G3` Slide Switch | `SW_Slide_SS12D00G3_P2.54mm_Angled` | `(103.5000, -106.0000)` | `(3.5000, 62.0000)` | `180°` | bottom |
| `C1` | `220uF` Electrolytic (`U2` `+3V3`) | `CP_Radial_D8.0mm_P3.50mm` | `(113.0000, -106.7500)` | `(13.0000, 59.5000)` | `-90°` | bottom |
| `C2` | `100nF` Ceramic Disc (`U2` `+3V3`) | `C_Disc_D5.0mm_W2.5mm_P5.00mm` | `(115.5000, -100.5000)` | `(13.0000, 67.5000)` | `180°` | bottom |
| `JP1` | `D2_BYPASS` (`1×02` Jumper) | `PinHeader_1x02_P2.54mm_Vertical` | `(160.5000, -153.2300)` | `(60.5000, 13.5000)` | `180°` | bottom |
| `D2` | `1N5819` Schottky Isolation | `D_DO-41_SOD81_P7.62mm_Horizontal` | `(160.5000, -148.8100)` | `(60.5000, 23.0000)` | `90°` | bottom |
| `R1` | `100k` Axial (Divider Top) | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | `(160.5000, -137.3100)` | `(60.5000, 34.5000)` | `90°` | bottom |
| `R2` | `100k` Axial (Divider Bot) | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | `(160.5000, -126.3100)` | `(60.0000, 45.5000)` | `90°` | bottom |
| `C3` | `100nF` Ceramic Disc (`BAT_ADC`) | `C_Disc_D5.0mm_W2.5mm_P5.00mm` | `(163.0000, -114.5000)` | `(60.5000, 53.5000)` | `180°` | bottom |
| `Q1` | `BC547` Buzzer NPN Driver | `TO-92_Inline_Wide` | `(145.5400, -157.5000)` | `(43.0000, 10.5000)` | `180°` | bottom |
| `R5` | `1k` Axial (`Q1` Base, `U1` cavity) | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | `(146.8100, -151.5000)` | `(43.0000, 16.5000)` | `180°` | bottom |
| `R6` | `1k` Axial (`BZ1` Bleed, `U1` cavity) | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | `(146.8100, -130.0000)` | `(43.0000, 38.0000)` | `180°` | bottom |
| `R4` | `220` Axial (`D1` LED, `U1` cavity) | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | `(146.8100, -125.0000)` | `(43.0000, 43.0000)` | `180°` | bottom |

---

## 6. Dual-Clear Magnetic Sandwich Enclosure — Slim 31.60 mm Rev (`enclosure/`)

Parametric CAD & spec source: [`enclosure/build_lastlink_enclosure_slim.py`](../enclosure/build_lastlink_enclosure_slim.py), [`enclosure/enclosure_spec.json`](../enclosure/enclosure_spec.json), and [`enclosure/lastlink_enclosure_slim_stackup.png`](../enclosure/lastlink_enclosure_slim_stackup.png).

### 6.1 Overall Dimensions & Z-Stackup (`71.50 × 124.50 × 31.60 mm`)
- **Outer Envelope**: `71.50 mm (W) × 124.50 mm (H) × 31.60 mm (T)`, `R = 8.25 mm` outer corners (`0.80 mm` front/back perimeter chamfer; `2.80 mm` main side walls).
- **PCB Clearance Cavity**: `65.90 × 118.90 mm`, `R = 5.45 mm` (`0.45 mm` clearance per side).
- **Acrylic Pockets (`Z = 0..3.00` & `Z = 28.60..31.60`)**: `67.10 × 120.10 mm`, `R = 6.05 mm` (`0.60 mm` perimeter seating ledge, `2.20 mm` outer bezel wall).
- **Clear Cast Acrylic Plates**: `66.70 × 119.70 × 3.00 mm`, `R = 5.85 mm` (`0.20 mm` drop-in clearance, `±0.075 mm` radial / `0.15 mm` total laser kerf compensated in R12 DXFs).

| Z Range (`mm`) | Layer / Component | Mechanical Details |
| :--- | :--- | :--- |
| `0.00 .. 3.00` | **Front Clear Acrylic** ([`front_acrylic_3mm.dxf`](../enclosure/laser/front_acrylic_3mm.dxf)) | Solid clear face (no magnet holes) seated in front pocket w/ dual fingernail pry notches (`Y = 36..44 mm`, `Z = 0..2.2 mm`); `4 × Ø6 × 2 mm` N52 magnets glued onto inner `ENGRAVE_ALIGN` circles; `3 × Ø5.15 mm` button guide holes (`SW2, SW3, SW1`); `7 × Ø2.0 mm` `BZ1` acoustic rosette |
| `3.00 .. 13.00` | **Front UI Cavity (`10.00 mm`)** | Keep `D1` soldered flush and `J3` OLED (`83..110`) low-profile (`≤ 9.5 mm` height) to clear Front Acrylic; `4 ×` `Ø9.40 mm` (`R=4.70`) corner pillars w/ `Ø6.50 × 4.10 mm` magnet + screw-head counterbores (`Z = 3.00..7.10`) & `Ø2.80 mm` M2.5 bores |
| `13.00 .. 14.60` | **PCB (`1.60 mm` FR-4)** | Mounted onto corner pillars via `4 × M2.5 × 12 mm` **carbon-steel** (magnetic) pan-head screws threading into `14 mm` brass standoffs |
| `14.60 .. 28.60` | **Rear Cavity (`14.00 mm`)** | `4 × M2.5 × 14 mm` female–female brass hex standoffs at `H1`–`H4`; socketed modules + slim parallel LiPo taped directly to `B.Cu` (trim leads flush + Kapton tape underneath) |
| `28.60 .. 31.60` | **Back Clear Acrylic** ([`back_acrylic_3mm.dxf`](../enclosure/laser/back_acrylic_3mm.dxf)) | Seated flush in rear pocket; bolted to the `14 mm` brass standoffs via `4 × M2.5 × 6 mm` button-head screws + nylon washers (`Ø2.80 mm` holes) |

### 6.2 Perimeter Chassis Wall Cutouts ([`chassis_midframe.stl`](../enclosure/stl/chassis_midframe.stl))
- **Print Orientation**: Front bezel down (`Z = 0` on build plate) — support-free printing.
- **Bottom Wall (`Y = 0`)**:
  - `TP4056` USB-C slot: `13.0 × 8.0 mm` (`R = 2.0 mm`), centered at `X = 18.00 mm, Z = 24.00 mm`
  - `ESP32` Micro-USB slot: `13.0 × 8.0 mm` (`R = 2.0 mm`), centered at `X = 43.00 mm, Z = 24.00 mm`
- **Left Wall (`X = 0`)**:
  - `SW4` slide switch slot: `9.0 × 4.9 mm`, centered at `Y = 62.00 mm, Z = 17.25 mm` w/ `15.0 × 9.5 mm` (`1.8–2.0 mm` deep) lofted thumb scoop
- **Top Wall (`Y = 118`)**:
  - `433 MHz` SMA bulkhead bore: `Ø6.50 mm`, centered at `X = 18.00 mm, Z = 22.50 mm`

### 6.3 Hardware BOM & Canonical Files
- **3D Prints (`PETG` / `PLA+`):** [`chassis_midframe.stl`](../enclosure/stl/chassis_midframe.stl) (`1×`), [`button_keycap.stl`](../enclosure/stl/button_keycap.stl) (`3×`, `9.50 mm` tall for `4.30 mm` `SW_PUSH_6mm` switch -> `0.80 mm` proud above `Z = 0`).
- **Laser-Cut `3 mm` Clear Cast Acrylic (`.dxf` + `.stl` preview):** [`front_acrylic_3mm.dxf`](../enclosure/laser/front_acrylic_3mm.dxf) / [`.stl`](../enclosure/stl/front_acrylic_3mm.stl), [`back_acrylic_3mm.dxf`](../enclosure/laser/back_acrylic_3mm.dxf) / [`.stl`](../enclosure/stl/back_acrylic_3mm.stl).
- **Hardware Fasteners & Magnets:** `4 × M2.5 × 14 mm` female–female brass hex standoffs, `4 × M2.5 × 12 mm` carbon-steel (magnetic, non-stainless) pan-head screws, `4 × M2.5 × 6 mm` button-head screws + `4 × M2.5` nylon washers, `4 × Ø6 × 2 mm` N52 neodymium magnets (CA-glued onto `ENGRAVE_ALIGN` circles on inner Front Acrylic).
