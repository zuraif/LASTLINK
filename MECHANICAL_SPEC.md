# LASTLINK Mechanical Specification (Onshape Sync)

Generated from `LASTLINK'.kicad_pcb`, `LASTLINK'.kicad_sch`, `exports/lastlink_board.step`, and `GEMINI.md`.  
All linear dimensions are in **millimeters (mm)**.

---

## 1. Coordinate Systems & Drill/Place File Origin

In `LASTLINK'.kicad_pcb`, `useauxorigin` is set to `no`, so the **KiCad Drill/Place File Origin is `(0.0000, 0.0000)`**.

| Reference Frame | Origin `(0, 0)` | +X Direction | +Y Direction | Usage |
| :--- | :--- | :--- | :--- | :--- |
| **KiCad PCB Origin** | `(0.0000, 0.0000)` | Right | **Down** | Raw `.kicad_pcb` coordinates |
| **Drill/Place File (`.pos`)** | `(0.0000, 0.0000)` | Right | **Up** (`Y_pos = -Y_pcb`) | Exact `kicad-cli pcb export pos` values |
| **Board Top-Left (`BL_TL`)** | `(100.0000, 50.0000)` | Right | **Down** (`ΔY = Y_pcb - 50.0000`) | Board-local layout from top-left corner |
| **Board Bottom-Left (`BL_BL`)** | `(100.0000, 150.0000)` | Right | **Up** (`ΔY = 150.0000 - Y_pcb`) | Direct Onshape sketch coordinates (Y-up) |

---

## 2. PCB Outline (`Edge.Cuts`) & Board Stack

- **Shape**: Axis-aligned rectangle (`Edge.Cuts`, stroke width `0.05 mm`)
- **Width (X)**: `60.0000 mm` (`X = 100.0000` to `160.0000 mm`)
- **Height (Y)**: `100.0000 mm` (`Y_pcb = 50.0000` to `150.0000 mm`; `Y_pos = -150.0000` to `-50.0000 mm`)
- **Board Thickness (Z)**: `1.6000 mm`
- **STEP Model**: `exports/lastlink_board.step` (generated via `kicad-cli pcb export step --subst-models`)

| Corner | KiCad PCB `(X, Y)` | Drill/Place `.pos` `(X, Y)` | Board Bottom-Left `(X, Y)` |
| :--- | :--- | :--- | :--- |
| **Bottom-Left** | `(100.0000, 150.0000)` | `(100.0000, -150.0000)` | `(0.0000, 0.0000)` |
| **Bottom-Right** | `(160.0000, 150.0000)` | `(160.0000, -150.0000)` | `(60.0000, 0.0000)` |
| **Top-Left** | `(100.0000, 50.0000)` | `(100.0000, -50.0000)` | `(0.0000, 100.0000)` |
| **Top-Right** | `(160.0000, 50.0000)` | `(160.0000, -50.0000)` | `(60.0000, 100.0000)` |
| **Board Center** | `(130.0000, 100.0000)` | `(130.0000, -100.0000)` | `(30.0000, 50.0000)` |

---

## 3. Enclosure Design Rules & Tolerances (`GEMINI.md`)

- **3D-Printed Wall Thickness**: `>= 2.00 mm`
- **PCB Edge Clearance**: `>= 0.40 mm` per side
  - Minimum internal cavity: `60.80 mm (W) × 100.80 mm (H)`
  - Minimum outer enclosure footprint (with `2.00 mm` walls): `64.80 mm (W) × 104.80 mm (H)`
- **Heat-Set Insert Bosses**: `4 × M2.5` (`H1`–`H4`, `Ø2.70 mm` drill, `Ø5.00 mm` pad)
- **Laser-Cut Acrylic Lid Kerf Offset**: `0.15 mm`

### Mounting Holes (`H1`–`H4`)

| Ref | Spec | KiCad PCB `(X, Y)` | Drill/Place `.pos` `(X, Y)` | Board Bottom-Left `(X, Y)` |
| :--- | :--- | :--- | :--- | :--- |
| **H1** | M2.5 (`Ø2.70 mm`) | `(104.5000, 55.5000)` | `(104.5000, -55.5000)` | `(4.5000, 94.5000)` |
| **H2** | M2.5 (`Ø2.70 mm`) | `(155.5000, 55.5000)` | `(155.5000, -55.5000)` | `(55.5000, 94.5000)` |
| **H3** | M2.5 (`Ø2.70 mm`) | `(104.5000, 144.5000)` | `(104.5000, -144.5000)` | `(4.5000, 5.5000)` |
| **H4** | M2.5 (`Ø2.70 mm`) | `(155.5000, 144.5000)` | `(155.5000, -144.5000)` | `(55.5000, 5.5000)` |

---

## 4. Front Face (`F.Cu`) — User Interface

### 4.1 OLED Display Header (`J3`)
- **Footprint**: `Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical` (`rot = 90°`)
- **Pin 1 (`GND`)**: PCB `(126.1900, 56.5000)` | `.pos` `(126.1900, -56.5000)` | Board BL `(26.1900, 93.5000)`
- **Pin 2 (`+3V3`)**: PCB `(128.7300, 56.5000)` | `.pos` `(128.7300, -56.5000)` | Board BL `(28.7300, 93.5000)`
- **Pin 3 (`OLED_SCL_22`)**: PCB `(131.2700, 56.5000)` | `.pos` `(131.2700, -56.5000)` | Board BL `(31.2700, 93.5000)`
- **Pin 4 (`OLED_SDA_21`)**: PCB `(133.8100, 56.5000)` | `.pos` `(133.8100, -56.5000)` | Board BL `(33.8100, 93.5000)`
- **Header Center**: Board BL `(30.0000, 93.5000)` (0.96" OLED module `~27 × 27 mm` hangs downward to `Board BL Y ≈ 66.5 mm`, sitting `~8.5 mm` above `F.Cu` on the female socket).

### 4.2 Tactile Buttons (`SW1`, `SW2`, `SW3`)
- **Footprint**: `Button_Switch_SMD:SW_Push_1P1T_NO_6x6mm_H9.5mm` (`rot = 90°`, `12.50 mm` horizontal pitch)

| Ref | Function | KiCad PCB `(X, Y)` | Drill/Place `.pos` `(X, Y)` | Board Bottom-Left `(X, Y)` |
| :--- | :--- | :--- | :--- | :--- |
| **SW1** | SOS (`BTN_SOS_32`) | `(117.5000, 89.5000)` | `(117.5000, -89.5000)` | `(17.5000, 60.5000)` |
| **SW2** | Select (`BTN_SELECT_4`) | `(130.0000, 89.5000)` | `(130.0000, -89.5000)` | `(30.0000, 60.5000)` |
| **SW3** | Next (`BTN_NEXT_15`) | `(142.5000, 89.5000)` | `(142.5000, -89.5000)` | `(42.5000, 60.5000)` |

### 4.3 Status LED (`D1`)
- **Footprint**: `LED_SMD:LED_0805_2012Metric` (`rot = 0°`)
- **Location**: PCB `(148.5000, 58.0000)` | `.pos` `(148.5000, -58.0000)` | Board BL `(48.5000, 92.0000)`

---

## 5. Back Face (`B.Cu`) — Shield Modules & Electronics

### 5.1 ESP32-DevKitC 38-Pin (`U1`)
- **Footprint**: `LASTLINK_Custom:ESP32_DevKitC_38P` (`2 × 19` female `PinSocket` strips, `25.40 mm` row spacing, `2.54 mm` pitch)
- **Origin / Center**: PCB `(130.0000, 122.5000)` | `.pos` `(130.0000, -122.5000)` | Board BL `(30.0000, 27.5000)`
- **Envelope**: `27.90 × 54.40 mm` (`Board BL X = 16.05..43.95 mm`, `Y = 0.30..54.70 mm`)
- **USB Port Access**: Centered at bottom edge `Board BL X = 30.0000 mm, Y = 0.30 mm` (align enclosure USB cutout at bottom wall center).
- **Antenna Keep-Out Zone (`F.Cu` & `B.Cu` no-pour `rule_area`)**: `Board BL X = 19.00..41.00 mm`, `Y = 47.20..54.80 mm`.

### 5.2 Ai-Thinker Ra-02 / SX1278 LoRa Breakout (`U2`)
- **Footprint**: `LASTLINK_Custom:Ra02_Breakout_2x8` (two `1 × 8` female `PinSocket` strips, `22.86 mm` row spacing, `2.54 mm` pitch)
- **Origin / Center**: PCB `(116.5000, 72.5000)` | `.pos` `(116.5000, -72.5000)` | Board BL `(16.5000, 77.5000)`
- **Envelope**: `26.50 × 24.00 mm` (`Board BL X = 3.25..29.75 mm`, `Y = 65.50..89.50 mm`), with IPEX/u.FL antenna connector facing the top edge (`Board BL Y ≈ 88 mm`).

### 5.3 Back Headers, Buzzer & Passives

| Ref | Function / Value | Package | `.pos` `(X, Y)` [mm] | Board BL `(X, Y)` [mm] | Rot | Side |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `J4` | GPS (`+3V3, GND, RX2, TX2`) | `PinSocket_1x04_P2.54mm_Vertical` | `(153.0000, -72.0000)` | `(53.0000, 78.0000)` | `180°` | bottom |
| `J5` | TP4056+Boost (`VBAT, B-, +5V, GND`) | `PinSocket_1x04_P2.54mm_Vertical` | `(107.5000, -104.0000)` | `(7.5000, 46.0000)` | `180°` | bottom |
| `J1` | Battery JST-PH (`VBAT, B-`) | `JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` | `(107.5000, -122.0000)` | `(7.5000, 28.0000)` | `180°` | bottom |
| `BZ1` | Passive Buzzer (`GPIO 13`) | `Buzzer_12x9.5RM7.6` | `(145.5000, -78.0000)` | `(45.5000, 72.0000)` | `180°` | bottom |
| `C1` | `220uF` LoRa Decoupling | `CP_Radial_D8.0mm_P3.50mm` | `(141.0000, -63.5000)` | `(41.0000, 86.5000)` | `180°` | bottom |
| `R1` | `100k` Divider Top | `R_0805_2012Metric_Pad1.20x1.40mm_HandSolder` | `(151.0000, -104.0000)` | `(51.0000, 46.0000)` | `180°` | bottom |
| `R2` | `100k` Divider Bottom | `R_0805_2012Metric_Pad1.20x1.40mm_HandSolder` | `(151.0000, -108.0000)` | `(51.0000, 42.0000)` | `180°` | bottom |
| `R4` | `220` LED Resistor | `R_0805_2012Metric_Pad1.20x1.40mm_HandSolder` | `(151.0000, -112.0000)` | `(51.0000, 38.0000)` | `180°` | bottom |
