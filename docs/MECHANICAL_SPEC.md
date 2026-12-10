# LASTLINK Mechanical Specification (Onshape Sync)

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
| **Board Bottom-Left (`BL_BL`)** | `(100.0000, 184.0000)` | Right | **Up** (`ΔY = 184.0000 - Y_pcb`) | Direct Onshape sketch coordinates (Y-up) |

---

## 2. PCB Outline (`Edge.Cuts`) & Board Stack

- **Shape**: Axis-aligned rectangle (`Edge.Cuts`, stroke width `0.05 mm`)
- **Width (X)**: `82.0000 mm` (`X = 100.0000` to `182.0000 mm`)
- **Height (Y)**: `134.0000 mm` (`Y_pcb = 50.0000` to `184.0000 mm`; `Y_pos = -184.0000` to `-50.0000 mm`)
- **Board Thickness (Z)**: `1.6000 mm`
- **STEP Model**: `exports/lastlink_board.step` (`2,440,273` bytes, generated via `kicad-cli pcb export step --subst-models`)

| Corner | KiCad PCB `(X, Y)` | Drill/Place `.pos` `(X, Y)` | Board Bottom-Left `(X, Y)` |
| :--- | :--- | :--- | :--- |
| **Bottom-Left** | `(100.0000, 184.0000)` | `(100.0000, -184.0000)` | `(0.0000, 0.0000)` |
| **Bottom-Right** | `(182.0000, 184.0000)` | `(182.0000, -184.0000)` | `(82.0000, 0.0000)` |
| **Top-Left** | `(100.0000, 50.0000)` | `(100.0000, -50.0000)` | `(0.0000, 134.0000)` |
| **Top-Right** | `(182.0000, 50.0000)` | `(182.0000, -50.0000)` | `(82.0000, 134.0000)` |
| **Board Center** | `(141.0000, 117.0000)` | `(141.0000, -117.0000)` | `(41.0000, 67.0000)` |

---

## 3. Enclosure Design Rules & Tolerances (`GEMINI.md`)

- **3D-Printed Wall Thickness**: `>= 2.00 mm`
- **PCB Edge Clearance**: `>= 0.40 mm` per side
  - Minimum internal cavity: `82.80 mm (W) × 134.80 mm (H)`
  - Minimum outer enclosure footprint (with `2.00 mm` walls): `86.80 mm (W) × 138.80 mm (H)`
- **Heat-Set Insert Bosses**: `4 × M2.5` (`H1`–`H4`, `Ø2.70 mm` drill, `Ø5.00 mm` pad)
- **Laser-Cut Acrylic Lid Kerf Offset**: `0.15 mm`

### Mounting Holes (`H1`–`H4`) & Top Antenna Tie-Down (`ANT1`)

| Ref | Spec | KiCad PCB `(X, Y)` | Drill/Place `.pos` `(X, Y)` | Board Bottom-Left `(X, Y)` |
| :--- | :--- | :--- | :--- | :--- |
| **H1** | M2.5 (`Ø2.70 mm`) | `(104.5000, 54.5000)` | `(104.5000, -54.5000)` | `(4.5000, 129.5000)` |
| **H2** | M2.5 (`Ø2.70 mm`) | `(177.5000, 54.5000)` | `(177.5000, -54.5000)` | `(77.5000, 129.5000)` |
| **H3** | M2.5 (`Ø2.70 mm`) | `(104.5000, 179.5000)` | `(104.5000, -179.5000)` | `(4.5000, 4.5000)` |
| **H4** | M2.5 (`Ø2.70 mm`) | `(177.5000, 179.5000)` | `(177.5000, -179.5000)` | `(77.5000, 4.5000)` |
| **ANT1** | `2 × Ø2.00 mm` NPTH tie-down (`±3.2 mm`) | `(116.0000, 54.0000)` | `(116.0000, -54.0000)` | `(16.0000, 130.0000)` |

---

## 4. Front Face (`F.Cu`) — Centered Stack & Edge Buttons

### 4.1 Centered Vertical Stack (`Board BL X = 41.0000 mm`)
- **`D1` (`LED_D5.0mm`, Status LED)**: PCB `(141.0000, 57.5000)` | `.pos` `(141.0000, -57.5000)` | Board BL `(41.0000, 126.5000)` (top-middle above OLED)
- **`J3` (`OLED_096_I2C_1x04`, Centered Screen)**:
  - Module Center: PCB `(141.0000, 76.5000)` | `.pos` `(141.0000, -76.5000)` | Board BL `(41.0000, 107.5000)`
  - Envelope (`27.0 × 27.0 mm`): `Board BL X = 27.50..54.50 mm`, `Y = 94.00..121.00 mm`
  - `1×04` Female Header Pins (`GND, +3V3, SCL, SDA`): `Board BL X = 37.19, 39.73, 42.27, 44.81 mm` at `Board BL Y = 119.00 mm` (3D socket aligned directly over pads)
- **`ANT_GPS1` (`GPS_Patch_25x25`, Front Middle)**:
  - Landing Zone Center: PCB `(141.0000, 106.0000)` | Board BL `(41.0000, 78.0000)`
  - Landing Box (`26.0 × 26.0 mm`): `Board BL X = 28.00..54.00 mm`, `Y = 65.00..91.00 mm` (zero pins inside)
- **`BZ1` (`Buzzer_12x9.5RM7.6`, `rot = 270°`, Lower Center)**:
  - Pin 1: PCB `(141.0000, 123.2000)` | `.pos` `(141.0000, -123.2000)` | Board BL `(41.0000, 60.8000)`
  - Body Center (`Ø12.0 mm`): Board BL `(41.0000, 57.0000)` (`X = 35.00..47.00 mm`, `Y = 51.00..63.00 mm`)

### 4.2 Edge Tactile Buttons (`12×12 mm`, `SW_PUSH-12mm`)
*(Note: `SW_PUSH-12mm` footprint origin is Pad 1; body center is offset by `(+6.25, +2.50)` in KiCad PCB coordinates, i.e. `(+6.25, -2.50)` in Board BL.)*

| Ref | Function | Edge | `.pos` Origin `(X, Y)` [mm] | Body Center Board BL `(X, Y)` [mm] |
| :--- | :--- | :--- | :--- | :--- |
| **SW2** | Select (`BTN_SELECT_4`) | Left (Top) | `(104.7500, -69.5000)` | `(11.0000, 112.0000)` |
| **SW3** | Next (`BTN_NEXT_15`) | Left (Bottom) | `(104.7500, -86.5000)` | `(11.0000, 95.0000)` |
| **SW1** | SOS (`BTN_SOS_32`) | Right | `(164.7500, -72.5000)` | `(71.0000, 109.0000)` |

---

## 5. Back Face (`B.Cu`) — Modules, LiPo Bay, Bottom USB Ports & Passives

### 5.1 Dedicated `103450` LiPo Battery Bay (`BAT_BAY1`)
- **Landing Zone (`34.0 × 50.0 mm`, pin-free)**: Center PCB `(120.5000, 124.5000)` | Board BL `(20.5000, 59.5000)`
- **Bounds**: `Board BL X = 3.50..37.50 mm`, `Y = 34.50..84.50 mm` (zero through-hole pins or components inside)

### 5.2 Bottom-Edge USB Modules (`U1` ESP32-DevKitC, `U3` TP4056 Daughter Module)
- **`U1` (`ESP32_DevKitC_38P`)**:
  - Center: PCB `(160.0000, 156.0000)` | `.pos` `(160.0000, -156.0000)` | Board BL `(60.0000, 28.0000)`
  - Envelope (`27.90 × 54.40 mm`): `Board BL X = 46.05..73.95 mm`, `Y = 0.80..55.20 mm`
  - **USB Port Cutout**: Bottom wall at **`Board BL X = 60.0000 mm, Y = 0.80 mm`**
  - **Antenna Keep-Out Zone (`F.Cu` & `B.Cu`)**: `Board BL X = 51.00..69.00 mm`, `Y = 48.00..55.50 mm`
- **`U3` (`TP4056_USBC_Module`, via female `PinSocket` headers)**:
  - Center: PCB `(120.5000, 169.5000)` | `.pos` `(120.5000, -169.5000)` | Board BL `(20.5000, 14.5000)`
  - Envelope (`17.30 × 26.20 mm`): `Board BL X = 11.85..29.15 mm`, `Y = 1.40..27.60 mm`
  - **USB-C Port Cutout**: Bottom wall at **`Board BL X = 20.5000 mm, Y = 1.40 mm`**

### 5.3 Upper Back Modules (`U2` Ra-02, `J4` GPS6MV2) & Lab THT Passives

| Ref | Function / Value | Package | `.pos` `(X, Y)` [mm] | Board BL `(X, Y)` [mm] | Rot | Side |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `U2` | LoRa `Ra-02` (`2×8`) | `Ra02_Breakout_2x8` | `(133.5000, -79.5000)` | `(33.5000, 104.5000)` | `180°` | bottom |
| `J4` | GPS `GPS6MV2` (`1×04`) | `GPS6MV2_Module_1x04` | `(166.0000, -103.0000)` | `(66.0000, 81.0000)` | `180°` | bottom |
| `J1` | Battery Header (`VBAT, B-`) | `PinHeader_1x02_P2.54mm_Vertical` | `(107.0000, -162.0000)` | `(7.0000, 22.0000)` | `180°` | bottom |
| `C1` | `220uF` Electrolytic | `CP_Radial_D8.0mm_P3.50mm` | `(139.5000, -156.5000)` | `(39.5000, 27.5000)` | `180°` | bottom |
| `C2` | `100nF` Ceramic Disc (`+3V3`) | `C_Disc_D5.0mm_W2.5mm_P5.00mm` | `(139.5000, -164.5000)` | `(39.5000, 19.5000)` | `180°` | bottom |
| `C3` | `100nF` Ceramic Disc (`ADC`) | `C_Disc_D5.0mm_W2.5mm_P5.00mm` | `(139.5000, -171.0000)` | `(39.5000, 13.0000)` | `180°` | bottom |
| `R1` | `100k` Axial (Divider Top) | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | `(141.5000, -177.0000)` | `(41.5000, 7.0000)` | `180°` | bottom |
| `R2` | `100k` Axial (Divider Bot) | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | `(141.5000, -181.0000)` | `(41.5000, 3.0000)` | `180°` | bottom |
| `R4` | `220` Axial (LED) | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | `(131.5000, -153.5000)` | `(31.5000, 30.5000)` | `-90°` | bottom |
