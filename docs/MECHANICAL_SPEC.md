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
| **Board Bottom-Left (`BL_BL`)** | `(100.0000, 194.0000)` | Right | **Up** (`ΔY = 194.0000 - Y_pcb`) | Direct Onshape sketch coordinates (Y-up) |

---

## 2. PCB Outline (`Edge.Cuts`) & Board Stack

- **Shape**: Axis-aligned rectangle (`Edge.Cuts`, stroke width `0.05 mm`)
- **Width (X)**: `90.0000 mm` (`X = 100.0000` to `190.0000 mm`)
- **Height (Y)**: `144.0000 mm` (`Y_pcb = 50.0000` to `194.0000 mm`; `Y_pos = -194.0000` to `-50.0000 mm`)
- **Board Thickness (Z)**: `1.6000 mm`
- **STEP Model**: `exports/lastlink_board.step` (`2,926,795` bytes, generated via `kicad-cli pcb export step --subst-models`)

| Corner | KiCad PCB `(X, Y)` | Drill/Place `.pos` `(X, Y)` | Board Bottom-Left `(X, Y)` |
| :--- | :--- | :--- | :--- |
| **Bottom-Left** | `(100.0000, 194.0000)` | `(100.0000, -194.0000)` | `(0.0000, 0.0000)` |
| **Bottom-Right** | `(190.0000, 194.0000)` | `(190.0000, -194.0000)` | `(90.0000, 0.0000)` |
| **Top-Left** | `(100.0000, 50.0000)` | `(100.0000, -50.0000)` | `(0.0000, 144.0000)` |
| **Top-Right** | `(190.0000, 50.0000)` | `(190.0000, -50.0000)` | `(90.0000, 144.0000)` |
| **Board Center** | `(145.0000, 122.0000)` | `(145.0000, -122.0000)` | `(45.0000, 72.0000)` |

---

## 3. Enclosure Design Rules & Tolerances (`GEMINI.md`)

- **3D-Printed Wall Thickness**: `>= 2.00 mm`
- **PCB Edge Clearance**: `>= 0.40 mm` per side
  - Minimum internal cavity: `90.80 mm (W) × 144.80 mm (H)`
  - Minimum outer enclosure footprint (with `2.00 mm` walls): `94.80 mm (W) × 148.80 mm (H)`
- **Heat-Set Insert Bosses**: `4 × M2.5` (`H1`–`H4`, `Ø2.70 mm` drill, `Ø5.00 mm` pad; use nylon M2.5 standoff/screw at `H1` near `ANT1`)
- **Laser-Cut Acrylic Lid Kerf Offset**: `0.15 mm`

### Mounting Holes (`H1`–`H4`) & Top Antenna Tie-Down (`ANT1`)

| Ref | Spec | KiCad PCB `(X, Y)` | Drill/Place `.pos` `(X, Y)` | Board Bottom-Left `(X, Y)` |
| :--- | :--- | :--- | :--- | :--- |
| **H1** | M2.5 (`Ø2.70 mm`, nylon standoff) | `(104.5000, 54.5000)` | `(104.5000, -54.5000)` | `(4.5000, 139.5000)` |
| **H2** | M2.5 (`Ø2.70 mm`) | `(185.5000, 54.5000)` | `(185.5000, -54.5000)` | `(85.5000, 139.5000)` |
| **H3** | M2.5 (`Ø2.70 mm`) | `(104.5000, 189.5000)` | `(104.5000, -189.5000)` | `(4.5000, 4.5000)` |
| **H4** | M2.5 (`Ø2.70 mm`) | `(185.5000, 189.5000)` | `(185.5000, -189.5000)` | `(85.5000, 4.5000)` |
| **ANT1** | `2 × Ø2.00 mm` NPTH tie-down (`±3.2 mm`) | `(120.5000, 54.0000)` | `(120.5000, -54.0000)` | `(20.5000, 140.0000)` |

---

## 4. Front Face (`F.Cu`) — Centered Stack & Edge Controls

### 4.1 Centered Vertical Stack (`Board BL X = 45.0000 mm`)
- **`D1` (`LED_D5.0mm`, Status LED)**: PCB `(145.0000, 55.5000)` | `.pos` `(145.0000, -55.5000)` | Board BL `(45.0000, 138.5000)` (`8.0 mm` clear above OLED)
- **`J3` (`OLED_096_I2C_1x04`, Centered Screen)**:
  - Module Center: PCB `(145.0000, 77.0000)` | `.pos` `(145.0000, -77.0000)` | Board BL `(45.0000, 117.0000)`
  - Envelope (`27.0 × 27.0 mm`): `Board BL X = 31.50..58.50 mm`, `Y = 103.50..130.50 mm` (zero `U2` pins inside OLED box)
  - `1×04` Female Header Pins (`GND, +3V3, SCL, SDA`): `Board BL X = 41.19, 43.73, 46.27, 48.81 mm` at `Board BL Y = 128.50 mm`
- **`ANT_GPS1` (`GPS_Patch_25x25`, Front Middle)**:
  - Landing Zone Center: PCB `(145.0000, 107.5000)` | Board BL `(45.0000, 86.5000)`
  - Landing Box (`26.0 × 26.0 mm`): `Board BL X = 32.00..58.00 mm`, `Y = 73.50..99.50 mm` (unbroken `B.Cu` `GND` plane underneath)
- **`BZ1` (`Buzzer_12x9.5RM7.6`, `rot = -90°`, Lower Center)**:
  - Pin 1: PCB `(141.0000, 150.0000)` | `.pos` `(141.0000, -150.0000)` | Board BL `(41.0000, 44.0000)`
  - Body Center (`Ø12.0 mm`): Board BL `(41.0000, 40.2000)` (`>= 7.0 mm` clear of `U1` left pins)

### 4.2 Edge Tactile Buttons (`12×12 mm`, `SW_PUSH-12mm`)
*(Note: `SW_PUSH-12mm` footprint origin is Pad 1; body center is offset `(+6.25, -2.50)` in Board BL.)*

| Ref | Function | Edge | `.pos` Origin `(X, Y)` [mm] | Body Center Board BL `(X, Y)` [mm] |
| :--- | :--- | :--- | :--- | :--- |
| **SW2** | Select (`BTN_SELECT_4`) | Left (Top) | `(104.5000, -97.0000)` | `(10.7500, 94.5000)` |
| **SW3** | Next (`BTN_NEXT_15`) | Left (Bottom) | `(104.5000, -114.0000)` | `(10.7500, 77.5000)` |
| **SW1** | SOS (`BTN_SOS_32`) | Right | `(173.0000, -102.0000)` | `(79.2500, 89.5000)` |

---

## 5. Back Face (`B.Cu`) — Modules, LiPo Bay, Power Stage & Passives

### 5.1 Dedicated `103450` LiPo Battery Bay (`BAT_BAY1`)
- **Landing Zone (`34.0 × 50.0 mm`, pin-free)**: Center PCB `(135.4200, 121.0000)` | Board BL `(35.4200, 73.0000)`
- **Bounds**: `Board BL X = 18.42..52.42 mm`, `Y = 48.00..98.00 mm` (zero through-hole pins inside; sits over `B.Cu` `GND` plane)

### 5.2 Bottom-Edge USB Modules & External Power Switch (`U1`, `U3`, `U4`, `SW4`)
- **`U1` (`ESP32_DevKitC_38P`)**:
  - Center: `.pos` `(167.0000, -164.0000)` | Board BL `(67.0000, 30.0000)`
  - Envelope (`27.90 × 54.40 mm`): `Board BL X = 53.05..80.95 mm`, `Y = 2.80..57.20 mm`
  - **USB Port Cutout**: Bottom wall at **`Board BL X = 67.0000 mm, Y = 2.80 mm`**
  - **Antenna Keep-Out (`F.Cu` & `B.Cu`)**: `Board BL X = 58.00..76.00 mm`, `Y = 50.00..57.50 mm`
- **`U3` (`TP4056_USBC_Module`, daughter headers + front support sockets)**:
  - Center: `.pos` `(121.5000, -176.0000)` | Board BL `(21.5000, 18.0000)`
  - Envelope (`17.30 × 26.20 mm`): `Board BL X = 12.85..30.15 mm`, `Y = 4.90..31.10 mm` (all support pins inside FR-4)
  - **USB-C Port Cutout**: Bottom wall at **`Board BL X = 21.5000 mm, Y = 4.90 mm`**
- **`U4` (`Boost_5V_Module`, daughter sockets)**:
  - Center: `.pos` `(141.5000, -179.0000)` | Board BL `(41.5000, 15.0000)` (`17.50 × 26.00 mm` envelope)
- **`SW4` (`SW_Slide_SPDT_Angled_CK_OS102011MA1Q`, `rot = 90°`, Left-Edge Power Switch)**:
  - Origin: `.pos` `(106.5000, -164.0000)` | Board BL `(6.5000, 30.0000)` (slide actuator accessible at left edge `Board BL X ≈ 0.3 mm, Y = 28.0..32.0 mm`)

### 5.3 Complete Back-Side Component Table (`B.Cu`)

| Ref | Function / Value | Package | `.pos` `(X, Y)` [mm] | Board BL `(X, Y)` [mm] | Rot | Side |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `U2` | LoRa `Ra-02` (`2×8`) | `Ra02_Breakout_2x8` | `(115.5000, -71.5000)` | `(15.5000, 122.5000)` | `180°` | bottom |
| `C1` | `220uF` Electrolytic (`U2` `+3V3`) | `CP_Radial_D8.0mm_P3.50mm` | `(110.0000, -89.5000)` | `(10.0000, 104.5000)` | `180°` | bottom |
| `C2` | `100nF` Ceramic Disc (`U2` `+3V3`) | `C_Disc_D5.0mm_W2.5mm_P5.00mm` | `(121.0000, -89.5000)` | `(21.0000, 104.5000)` | `180°` | bottom |
| `J4` | GPS `GPS6MV2` (`1×04`) | `GPS6MV2_Module_1x04` | `(174.5000, -76.5000)` | `(74.5000, 117.5000)` | `0°` | bottom |
| `J1` | Keyed LiPo (`VBAT, B-`) | `JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` | `(107.5000, -150.0000)` | `(7.5000, 44.0000)` | `180°` | bottom |
| `D2` | `1N5819` Schottky Isolation | `D_DO-41_SOD81_P7.62mm_Horizontal` | `(141.5000, -162.0000)` | `(41.5000, 32.0000)` | `0°` | bottom |
| `C3` | `100nF` Ceramic Disc (`BAT_ADC`) | `C_Disc_D5.0mm_W2.5mm_P5.00mm` | `(150.5000, -153.0000)` | `(50.5000, 41.0000)` | `90°` | bottom |
| `Q1` | `BC547` Buzzer NPN Driver | `TO-92_Inline` | `(131.0000, -160.0000)` | `(31.0000, 34.0000)` | `180°` | bottom |
| `R1` | `100k` Axial (Divider Top) | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | `(120.0000, -150.0000)` | `(20.0000, 44.0000)` | `180°` | bottom |
| `R2` | `100k` Axial (Divider Bot) | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | `(120.0000, -155.0000)` | `(20.0000, 39.0000)` | `180°` | bottom |
| `R4` | `220` Axial (LED) | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | `(130.5000, -150.0000)` | `(30.5000, 44.0000)` | `180°` | bottom |
| `R5` | `1k` Axial (`Q1` Base) | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | `(130.5000, -155.0000)` | `(30.5000, 39.0000)` | `180°` | bottom |
