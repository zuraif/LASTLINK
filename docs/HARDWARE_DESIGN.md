# LASTLINK Shield v5.0 — Mini-Phone Hardware & PCB Specification

![Revision](https://img.shields.io/badge/Revision-Shield%20v5.0%20(Mini--Phone)-EDBD2E?style=flat-square)
![Dimensions](https://img.shields.io/badge/PCB-65.0%20%C3%97%20118.0%20mm%20%7C%20R5%20Corners-1D1C20?style=flat-square)
![Layers](https://img.shields.io/badge/Stackup-2--Layer%20FR--4%20(1.6mm)-1D1C20?style=flat-square)
![Assembly](https://img.shields.io/badge/Build-100%25%20THT%20Lab%20Shield-1D1C20?style=flat-square)
![KiCad](https://img.shields.io/badge/CAD-KiCad%208.0%20%2B%20Onshape%20STEP-1D1C20?style=flat-square)

> **Design Objective:** Pocketable miniature-phone shield (`65.0 × 118.0 mm`, `R5` corners) for the **LASTLINK 433 MHz LoRa Mesh Handheld** (`hardware/kicad/LASTLINK'.kicad_sch` & `hardware/kicad/LASTLINK'.kicad_pcb`). Built for 100% through-hole lab assembly with zero front/back THT pin collisions, dual flush bottom USB ports, right-edge GPS coax pass-through notch, three flexible LoRa coax zip-tie anchors, and the `103450` LiPo relocated into the Onshape rear enclosure bay.

For enclosure CAD dimensions, 3 mm laser-cut acrylic lid tolerances, and rear `103450` LiPo compartment geometry, see [`MECHANICAL_SPEC.md`](./MECHANICAL_SPEC.md).  
For mesh protocol, packet structure, and firmware pin definitions, see [`LASTLINK.md`](./LASTLINK.md).

---

## 1. Coordinate Convention & `Edge.Cuts` Geometry

* **Reference System (`Board BL`):** Origin `(0.00, 0.00)` is the **Bottom-Left corner** viewing the **Front (`F.Cu`)** face (`+X` Right, `+Y` Up).
* **KiCad Internal Conversion:** With `Edge.Cuts` top-left at `(100.00, 50.00)`, convert every coordinate via `X_kicad = 100.00 + X_BL` and `Y_kicad = 50.00 + (118.00 - Y_BL)`.
* **Outer Outline (`Edge.Cuts`):** `65.00 × 118.00 mm` (`X = 0.00..65.00`, `Y = 0.00..118.00`), `1.60 mm` 2-layer FR-4, with **`R = 5.00 mm` fillets** on all four corners.
* **Right-Edge GPS Coax Notch (`NOTCH_GPS`):** Milled rectangular relief cut directly into `Edge.Cuts` on the right edge:
  * Span: **`X = 62.00 .. 65.00 mm`** (`3.00 mm` deep), **`Y = 70.00 .. 78.00 mm`** (`8.00 mm` tall), with `R = 1.50 mm` inner corner fillets.
  * Purpose: Routes the short `GPS6MV2` IPEX coax around the right edge from `J4` (Back) onto `ANT_GPS1` (Front) without pinching against the Onshape wall.
* **Removals vs. v4.1:** Omit `U4` (`MT3608` boost module) and omit `BAT_BAY1` (`103450` LiPo moves to the Onshape rear bay behind a printed divider).

---

## 2. Visual Floorplan (`65.0 × 118.0 mm`)

```text
          FRONT FACE (F.Cu — User UI)                      BACK FACE (B.Cu — Modules, X-Mirrored View)
   ┌─(R5)─────────────────────────────(R5)─┐         ┌─(R5)─────────────────────────────(R5)─┐
   │ (H1) [TIE2]    (D1)    [TIE3]    (H2) │ Y=113   │ (H2)   [TIE3]            [TIE2]  (H1) │ Y=113
   │                                       │         │  ┌──────────────────────┐             │
   │  [TIE1]    ┌─────────────┐            │ Y=100   │  │ J4: GPS6MV2 (36×26)  │   [TIE1]    │ Y=100
   │            │             │            │         │  │ [1×4 pins X=47.7..55]│             │
   │  [SW2]     │  J3: OLED   │            │ Y=88    │  │  (IPEX near Y=76)    │   (SW2 p)   │ Y=88
   │  (SEL)     │  27 × 27 mm │            │         │  └──────────────────────┘             │
   │            └─────────────┘            │ Y=81    │ [NOTCH]                               │ Y=76
   │  [SW3]     ┌─────────────┐    [NOTCH] │ Y=72    │                                       │
   │  (NXT)     │  ANT_GPS1   │            │         │   (SW1 p)   [SOLID GND]    [C1][C2]   │ Y=65
   │            │  25 × 25 mm │     [SW1]  │ Y=65    │             [UNDER GPS]     [SW4]     │ Y=62
   │            └─────────────┘     (SOS)  │ Y=54    │ ┌─────────────────────┐ ┌───────────┐ │ Y=55
   │                                       │         │ │   [ESP32 ANT KO]    │ │           │ │
   │                                       │         │ │                     │ │ U2: Ra-02 │ │ Y=42
   │                        ┌───────────┐  │         │ │   U1: ESP32-38P     │ │  25.5×24  │ │
   │                        │  ( BZ1 )  │  │ Y=26    │ │   (22.86mm pitch)   │ │  (IPEX ↑) │ │
   │                        │  Ø12mm    │  │         │ │  [R1,R2,C3,D2,JP1,  │ └───────────┘ │ Y=29
   │                        │ (inside   │  │         │ │   Q1,R4,R5,R6 strip │ ┌─────────┐   │
   │                        │  U1 pins) │  │         │ │   & cavity]         │ │U3:TP4056│J1 │ Y=15
   │ (H3)  [USB-C]          [ESP32 USB](H4)│ Y=5     │ (H4)[ESP32 USB]       │ │ [USB-C] │H3 │ Y=5
   └─(R5)──[flush]──────────[flush]───(R5)─┘ Y=0     └─(R5)[flush]───────────┴─┴─[flush]─(R5)┘ Y=0
```

---

## 3. Exact Component Placement Table (All 31 Footprints)

All `X`, `Y` coordinates are geometric **center** positions in `Board BL (0,0)` mm. Every front UI component (`J3`, `ANT_GPS1`, `SW1`–`SW3`, `D1`, `BZ1`) is verified for **zero THT pin collisions** with Back (`B.Cu`) daughter modules.

| Ref | Part / Value | Side | `X_BL` (mm) | `Y_BL` (mm) | Rot (°) | Exact KiCad Footprint & Placement Notes |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **`H1`** | `M2.5` (TL) | All | `5.00` | `113.00` | `0` | `MountingHole:MountingHole_2.7mm_M2.5_Pad_Via` (`GND`, concentric w/ `R5`) |
| **`H2`** | `M2.5` (TR) | All | `60.00` | `113.00` | `0` | `MountingHole:MountingHole_2.7mm_M2.5_Pad_Via` (`GND`, concentric w/ `R5`) |
| **`H3`** | `M2.5` (BL) | All | `5.00` | `5.00` | `0` | `MountingHole:MountingHole_2.7mm_M2.5_Pad_Via` (`GND`, concentric w/ `R5`) |
| **`H4`** | `M2.5` (BR) | All | `60.00` | `5.00` | `0` | `MountingHole:MountingHole_2.7mm_M2.5_Pad_Via` (`GND`, concentric w/ `R5`) |
| **`D1`** | `STATUS_LED` (`5 mm`) | `F.Cu` | `32.50` | `114.00` | `0` | `LED_THT:LED_D5.0mm` — Top-center above OLED; cathode (`K`) at `31.23`, anode (`A`) at `33.77` |
| **`J3`** | `OLED_I2C` (`0.96"`) | `F.Cu` | `32.50` | `96.50` | `0` | `LASTLINK_Custom:OLED_096_I2C_1x04` — Body `X=19..46, Y=83..110`; header at `Y=108.5`, L→R: `GND, VCC, SCL, SDA` |
| **`ANT_GPS1`** | `GPS_PATCH_25x25` | `F.Cu` | `32.50` | `68.50` | `0` | `LASTLINK_Custom:GPS_Patch_25x25` — Landing box `X=19.5..45.5, Y=55.5..81.5`; zero pins inside |
| **`SW2`** | `BTN_SELECT` (`6×6`) | `F.Cu` | `9.50` | `92.00` | `0` | `Button_Switch_THT:SW_PUSH_6mm` — Left of OLED |
| **`SW3`** | `BTN_NEXT` (`6×6`) | `F.Cu` | `9.50` | `76.00` | `0` | `Button_Switch_THT:SW_PUSH_6mm` — Left of GPS patch |
| **`SW1`** | `BTN_SOS` (`6×6`) | `F.Cu` | `55.50` | `62.00` | `0` | `Button_Switch_THT:SW_PUSH_6mm` — Isolated right-thumb SOS button |
| **`BZ1`** | `Passive_Piezo_12mm` | `F.Cu` | `43.00` | `27.00` | `270` | `Buzzer_Beeper:Buzzer_12x9.5RM7.6` — Centered inside `U1` pin corridor (`+` at `Y=30.80`, `-` at `Y=23.20`) |
| **`ANT_TIE1`** | `LORA_ZIPTIE_1` | All | `10.00` | `102.50` | `0` | `LASTLINK_Custom:Coax_ZipTie_Pair_2x2.2mm` — Horizontal pair: `(7.25, 102.5)` & `(12.75, 102.5)` |
| **`ANT_TIE2`** | `LORA_ZIPTIE_2` | All | `18.00` | `113.50` | `0` | `LASTLINK_Custom:Coax_ZipTie_Pair_2x2.2mm` — Horizontal pair: `(15.25, 113.5)` & `(20.75, 113.5)` |
| **`ANT_TIE3`** | `LORA_ZIPTIE_3` | All | `47.00` | `113.50` | `0` | `LASTLINK_Custom:Coax_ZipTie_Pair_2x2.2mm` — Horizontal pair: `(44.25, 113.5)` & `(49.75, 113.5)` |
| **`U1`** | `ESP32-DevKitC-38P` | `B.Cu` | `43.00` | `27.25` | `0` | `LASTLINK_Custom:ESP32_DevKitC_38P_P22.86` — **`22.86 mm` (`0.9 in`) pitch**; rows at `X=31.57` & `X=54.43`; pins `Y=3.50..49.22`; USB flush at `Y=0` |
| **`U2`** | `Ra02_Breakout_2x8` | `B.Cu` | `15.50` | `42.00` | `0` | `LASTLINK_Custom:Ra02_Breakout_2x8` — `22.86 mm` pitch; rows at `X=4.07` & `X=26.93`; pins `Y=33.11..50.89`; IPEX facing north (`+Y`) |
| **`U3`** | `TP4056_USBC` | `B.Cu` | `18.00` | `14.75` | `0` | `LASTLINK_Custom:TP4056_USBC_Module` — Body `X=9.25..26.75, Y=1.0..28.5`; USB-C flush at `Y=0`; front `1×01` pins at `Y=3.0`; `OUT+/B+` & `B-/OUT-` at `Y=26.5` |
| **`J4`** | `GPS6MV2` | `B.Cu` | `51.50` | `91.00` | `0` | `LASTLINK_Custom:GPS6MV2_Module_1x04` — Body `X=38.5..64.5, Y=73..109`; `1×04` header at `Y=106.5, X=47.69..55.31` (clear of OLED); IPEX near `Y=76` |
| **`J1`** | `JST_PH_2P` | `B.Cu` | `5.00` | `23.00` | `270` | `Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` — Keyed LiPo plug (`Pin 1 +` at `Y=24.0`, `Pin 2 -` at `Y=22.0`) |
| **`SW4`** | `SS-12D00G3` | `B.Cu` | `3.50` | `62.00` | `0` | `LASTLINK_Custom:SW_Slide_SS12D00G3_P2.54mm_Angled` — **`2.54 mm` pitch**, actuator facing west (`-X`) flush at `X=0` |
| **`C1`** | `220uF` (`10V+`) | `B.Cu` | `13.00` | `59.50` | `270` | `Capacitor_THT:CP_Radial_D8.0mm_P3.50mm` — Directly north of `U2` `+3V3` (`+` at `Y=61.25`, `-` at `Y=57.75`) |
| **`C2`** | `100nF` | `B.Cu` | `13.00` | `67.50` | `0` | `Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm` — High-freq bypass beside `C1`/`U2` |
| **`JP1`** | `D2_BYPASS` (`1×02`) | `B.Cu` | `60.50` | `13.50` | `0` | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` — Accessible right margin (`Pin 1` at `Y=14.77`, `Pin 2` at `Y=12.23`) |
| **`D2`** | `1N5819` (Schottky) | `B.Cu` | `60.50` | `23.00` | `90` | `Diode_THT:D_DO-41_SOD81_P7.62mm_Horizontal` — Right margin (`Anode` at `Y=26.81`, `Cathode` at `Y=19.19`) |
| **`R1`** | `100k` (`1/4 W`) | `B.Cu` | `60.50` | `34.50` | `90` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` — Battery divider upper leg |
| **`R2`** | `100k` (`1/4 W`) | `B.Cu` | `60.50` | `45.50` | `90` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` — Battery divider lower leg |
| **`C3`** | `100nF` | `B.Cu` | `60.50` | `53.50` | `0` | `Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm` — ADC filter cap adjacent to `IO34` |
| **`Q1`** | `BC547` (`TO-92`) | `B.Cu` | `43.00` | `10.50` | `0` | `Package_TO_SOT_THT:TO-92_Inline_Wide` — Inside `U1` socket cavity (`4.8 mm` tall under `8.5 mm` sockets) |
| **`R5`** | `1k` (`1/4 W`) | `B.Cu` | `43.00` | `16.50` | `0` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` — `Q1` base resistor inside `U1` cavity |
| **`R6`** | `1k` (`1/4 W`) | `B.Cu` | `43.00` | `38.00` | `0` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` — Parallel bleed resistor across `BZ1` inside `U1` cavity |
| **`R4`** | `220` (`1/4 W`) | `B.Cu` | `43.00` | `43.00` | `0` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` — `D1` current limiter inside `U1` cavity |

---

## 4. Custom Footprint Specifications (`LASTLINK_Custom.pretty`)

1. **`ESP32_DevKitC_38P_P22.86` (`U1`):**
   * Two vertical `1×19` female socket rows (`Ø1.00 mm` drill, `Ø1.70 mm` pad, `2.54 mm` pin pitch, `45.72 mm` vertical pin span).
   * **Row-to-row spacing:** **`22.86 mm`** (`±11.43 mm` from center X — `25.40 mm` board envelope).
   * Viewing Front (`F.Cu`), Pins `1..19` (`3V3`..`5V`) lie along `X = 54.43 mm` (`Y = 49.22..3.50`) and Pins `20..38` (`GND`..`GND`) lie along `X = 31.57 mm` (`Y = 3.50..49.22`).
2. **`SW_Slide_SS12D00G3_P2.54mm_Angled` (`SW4`):**
   * Three inline signal pads along `X = 3.50 mm` at **`2.54 mm` pitch** (`Ø1.00 mm` drill, `Ø1.80 mm` pad): Pin 1 (`Y = 64.54`, `/VBAT_RAW`), Pin 2 COM (`Y = 62.00`, `/VBAT_SW`), Pin 3 (`Y = 59.46`, `NC`).
   * Two `Ø1.50 mm` `NPTH` mechanical shell holes at `X = 3.50 mm`, `Y = 67.10 mm` & `56.90 mm`; actuator faces west (`-X`) flush at `X = 0.00 mm`.
3. **`Coax_ZipTie_Pair_2x2.2mm` (`ANT_TIE1`–`ANT_TIE3`):**
   * Two `NPTH` holes (`Ø2.20 mm` drill) spaced `5.50 mm` center-to-center horizontally (`±2.75 mm`).

---

## 5. Power, Protection, Buzzer & Signal Wiring

### Power & Battery Isolation Nets (Boost-Free)
* **CRITICAL DW01A Isolation Rule:** Keep `/BATT_NEG` completely isolated from `GND` so the TP4056's onboard DW01A protection MOSFETs remain in circuit.

| Net Name | Connected Pins | Role & Trace Width |
| :--- | :--- | :--- |
| **`/BATT_POS`** | `J1` Pin 1 (`+`) ↔ `U3` (`B+`) | Raw LiPo positive (`0.80 mm`) |
| **`/BATT_NEG`** | `J1` Pin 2 (`-`) ↔ `U3` (`B-`) | Raw LiPo negative — **DO NOT tie to `GND`** (`0.80 mm`) |
| **`/VBAT_RAW`** | `U3` (`OUT+`) ↔ `SW4` Pin 1 | Protected battery output before main switch (`0.80 mm`) |
| **`/VBAT_SW`** | `SW4` Pin 2 (COM) ↔ `D2` Anode (`A`), `JP1` Pin 1, `R1` Pin 1, `BZ1` Pin 1 (`+`), `R6` Pin 1 | Switched battery bus (`0.80 mm`) |
| **`/5V_VIN`** | `D2` Cathode (`K`), `JP1` Pin 2 ↔ `U1` Pin 19 (`5V`) | Feeds ESP32 DevKit LDO (`0.80 mm`) |
| **`/BZ_NEG`** | `Q1` Collector (`C`) ↔ `BZ1` Pin 2 (`-`), `R6` Pin 2 | Low-side switched piezo return (`0.25 mm`) |
| **`+3V3`** | `U1` Pin 1 (`3V3`) ↔ `U2` Pin 3 (`3.3V`), `C1` (`+`), `C2` Pin 1, `J3` Pin 2 (`VCC`), `J4` Pin 1 (`VCC`) | Regulated `3.3 V` system rail (`0.60 mm`) |
| **`GND`** | `U3` (`OUT-`), `U1` Pins `14, 20, 38`, `U2` `GND` pins, `J3` Pin 1 (`GND`), `J4` Pin 4 (`GND`), `D1` Cathode (`K`), `Q1` Emitter (`E`), `SW1`–`SW3` Pin 2, `C1` (`-`), `C2` Pin 2, `C3` Pin 2, `R2` Pin 2, `H1`–`H4` | Full `F.Cu` & `B.Cu` copper pours + `28` stitching vias |

### `JP1` (`D2_BYPASS`) Operating Modes
* **Bench Mode (`JP1` OPEN):** `D2` (`1N5819`) blocks `U1` USB `5 V` from back-feeding into `U3`/LiPo during flashing.
* **Field Mode (`JP1` SHUNTED):** Bypasses `D2`'s forward drop for maximum LiPo runtime through `U1`'s regulator. **Rule:** Always turn `SW4` OFF before plugging USB into `U1` when `JP1` is shunted.

### Signal Pinout (`U1` — 38-Pin ESP32, `22.86 mm`)

| ESP32 Pin | Pin Name | Net Name | Connected To |
| :---: | :--- | :--- | :--- |
| `5` | `IO34` | `/BAT_ADC_34` | `R1` Pin 2, `R2` Pin 1, `C3` Pin 1 |
| `7` | `IO32` | `/BTN_SOS_32` | `SW1` Pin 1 (`SW1` Pin 2 → `GND`) |
| `8` | `IO33` | `/STATUS_LED_33` | `R4` (`220 Ω`) → `D1` Anode (`A`) |
| `10` | `IO26` | `/GPS_RX2_26` | `J4` Pin 3 (`TX`) |
| `11` | `IO27` | `/GPS_TX2_27` | `J4` Pin 2 (`RX`) |
| `12` | `IO14` | `/LORA_RST_14` | `U2` Pin 4 (`RESET`) |
| `15` | `IO13` | `/BUZZER_13` | `R5` (`1 kΩ`) → `Q1` Base (`B`) |
| `24` | `IO15` | `/BTN_NEXT_15` | `SW3` Pin 1 (`SW3` Pin 2 → `GND`) |
| `25` | `IO2` | `/LORA_DIO0_2` | `U2` Pin 5 (`DIO0`) |
| `27` | `IO4` | `/BTN_SELECT_4` | `SW2` Pin 1 (`SW2` Pin 2 → `GND`) |
| `30` | `IO5` | `/LORA_NSS_5` | `U2` Pin 15 (`NSS`) |
| `31` | `IO18` | `/LORA_SCK_18` | `U2` Pin 12 (`SCK`) |
| `32` | `IO19` | `/LORA_MISO_19` | `U2` Pin 13 (`MISO`) |
| `33` | `IO21` | `/OLED_SDA_21` | `J3` Pin 4 (`SDA`) |
| `36` | `IO22` | `/OLED_SCL_22` | `J3` Pin 3 (`SCL`) |
| `37` | `IO23` | `/LORA_MOSI_23` | `U2` Pin 14 (`MOSI`) |

---

## 6. RF Keep-Outs, Routing & Grounding Rules

1. **ESP32 2.4 GHz Antenna Keep-Out (`F.Cu` & `B.Cu`):** `X = 34.00 .. 52.00 mm`, `Y = 48.00 .. 54.50 mm` — blocks copper pours, signal tracks, and vias on both layers.
2. **GPS Ceramic Patch Counterpoise (`ANT_GPS1`, `X = 19.50 .. 45.50`, `Y = 55.50 .. 81.50`):** Solid, unbroken `GND` copper pour on `B.Cu` and `F.Cu`, with tracks and vias excluded across `X = 18.50 .. 46.50, Y = 55.50 .. 81.50`.
3. **Trace Widths & Pour:** `0.80 mm` high-current power nets, `0.60 mm` `+3V3` and `GND` routed segments, `0.25 mm` signal traces, full `F.Cu`/`B.Cu` `GND` zones, and `28` `Ø0.30 / 0.60 mm` stitching vias.

---

## 7. Silkscreen Legends & Pre-Fab Verification (`kicad-cli`)

* **Front (`F.SilkS`):** `LASTLINK v5.0`, `SEL`, `NXT`, `SOS`, `STATUS`, `ANT_GPS1 CERAMIC UP`, `COAX`.
* **Back (`B.SilkS`):** `BAT + / -`, `ON^/OFFv`, `USB-C CHG`, `FLASH USB`, `OPEN=SAFE/SHORT=FLD` (`JP1`).
* **Automated Sign-Off Commands (`0` errors, `0` warnings, `0` parity/unconnected items):**
  ```powershell
  kicad-cli sch erc --exit-code-violations "hardware/kicad/LASTLINK'.kicad_sch"
  kicad-cli pcb drc --schematic-parity --exit-code-violations "hardware/kicad/LASTLINK'.kicad_pcb"
  kicad-cli pcb export step --subst-models --force -o exports/lastlink_board.step "hardware/kicad/LASTLINK'.kicad_pcb"
  ```
* **Enclosure Pairing:** Designed for the **Slim 31.60 mm Dual-Clear Magnetic Enclosure** ([`enclosure/README.md`](../enclosure/README.md) | [`MECHANICAL_SPEC.md`](./MECHANICAL_SPEC.md#6-dual-clear-magnetic-sandwich-enclosure--slim-3160-mm-rev-enclosure)).

