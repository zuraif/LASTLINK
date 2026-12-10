# LASTLINK Shield v2 — Hardware & PCB Design Documentation

This document records the complete hardware architecture, schematic changes, pinout mappings, bill of materials (BOM), custom KiCad libraries, verification results, and assembly/routing guide for the **LASTLINK Shield v2** (`LASTLINK'.kicad_sch` and `LASTLINK'.kicad_pcb`).

For enclosure dimensions, Onshape sketch coordinates, and 3D CAD sync, see [`MECHANICAL_SPEC.md`](./MECHANICAL_SPEC.md).  
For firmware architecture, mesh protocol, and software pin usage, see [`LASTLINK.md`](./LASTLINK.md).

---

## 1. Shield Architecture Overview (Front UI / Back Modules)

The PCB is designed as a **double-sided handheld shield** (`60.0 × 100.0 mm`, `1.60 mm` FR-4, 2-layer) where user-facing controls sit on the **Front (`F.Cu`)** and all pluggable modules and support electronics mount on the **Back (`B.Cu`)** via `2.54 mm` female `PinSocket` headers:

| Side | Subsystem | Components | Notes |
| :--- | :--- | :--- | :--- |
| **Front (`F.Cu`)** | Display | `J3` (0.96" I2C OLED `1×04` female header) | OLED hangs down below `J3` (`~8.5 mm` above `F.Cu`) |
| **Front (`F.Cu`)** | User Inputs | `SW1` (SOS), `SW2` (Select), `SW3` (Next) | `6×6 mm` SMD tactile switches (`H = 9.5 mm`) centered below OLED |
| **Front (`F.Cu`)** | Status Indicator | `D1` (`0805` LED) | Top-right next to OLED, driven by `GPIO 33` |
| **Back (`B.Cu`)** | Microcontroller | `U1` (38-pin ESP32-DevKitC / NodeMCU-32S) | Plugs into `2×19` female headers (`25.4 mm` spacing); USB at bottom edge |
| **Back (`B.Cu`)** | LoRa Radio | `U2` (Ai-Thinker Ra-02 / SX1278 breakout) | Plugs into two `1×8` female headers (`22.86 mm` spacing); IPEX facing top |
| **Back (`B.Cu`)** | GNSS | `J4` (NEO-6M GPS `1×04` female header) | Upper-right edge (`+3V3, GND, RX2, TX2`) |
| **Back (`B.Cu`)** | Power & Charger | `J5` (TP4056 + Boost `1×04` female header), `J1` (JST-PH 2-pin battery) | Lower-left flank |
| **Back (`B.Cu`)** | Audio & Passives | `BZ1` (Passive buzzer), `C1` (`220 µF` cap), `R1`/`R2` (`100 kΩ` divider), `R4` (`220 Ω`) | `C1` placed right next to `U2` `+3V3`/`GND` |
| **All Layers** | Mounting | `H1`–`H4` (`4 × M2.5`, `Ø2.70 mm` drill) | Corner mounting pads tied to `GND` |

### Key Mechanical Separation Rules
- **No Front/Back Through-Hole Collisions:** `SW1`–`SW3` (`F.Cu` SMD) sit at `Board BL Y = 60.5 mm` (pads `Y = 55.88..65.13 mm`), leaving clearance above `U1`'s top header pins (`Y = 50.36 mm`) and below `U2`'s bottom edge (`Y = 65.50 mm`).
- **RF Keep-Out Zone:** A `rule_area` no-copper-pour zone (`F.Cu` & `B.Cu`) is placed directly under `U1`'s ESP32 PCB antenna (`Board BL X = 19.00..41.00 mm`, `Y = 47.20..54.80 mm`) per `GEMINI.md`.

---

## 2. Migration Changes & Schematic Bug Fixes

### Hardware & Component Changes
1. **ESP32 Bare Module → 38-Pin ESP32-DevKitC (`U1`)**
   - Replaced `RF_Module:ESP32-WROOM-32` with `LASTLINK_Custom:ESP32-DevKitC-38P`.
   - Removed redundant bare-module support parts (`R3` `10 kΩ` EN pull-up, `C2` `1 µF` EN cap, `C3` `100 nF` decoupling, and old `C1` `100 nF` ADC cap) since the DevKit provides USB, USB-UART, 3.3 V LDO, and `EN` RC reset.
2. **RFM95W Bare SMD + Edge SMA → Ra-02 Breakout (`U2`)**
   - Replaced `RF_Module:HOPERF_RFM9XW_SMD` and `J2` (`SMA_Amphenol_132289_EdgeMount`) with `LASTLINK_Custom:Ra02_Breakout_2x8` (the Ra-02 module provides an onboard IPEX/u.FL connector for an external 433 MHz antenna pigtail).
   - Added `C1` (`220 µF` radial electrolytic capacitor, `CP_Radial_D8.0mm_P3.50mm`) across `+3V3` and `GND` near `U2` to suppress Wi-Fi/LoRa TX brownouts.
3. **Mounting Holes Added (`H1`–`H4`)**
   - Added four M2.5 mounting holes (`MountingHole_2.7mm_M2.5_Pad_Via`) at the board corners, tied to `GND`.

### Schematic Wiring Fixes Applied
1. **Button Grounding (`SW1`–`SW3`):** Previously pin 2 of `SW1`–`SW3` (along with `BZ1` pin 1 and `R4` pin 1) were shorted into an ungrounded `Net-(BZ1-+)` net. All `SW1`–`SW3` pin 2 connections are now properly wired to `GND`.
2. **Buzzer Pin Assignment (`BZ1`):** Previously `BZ1` was wired to `RXD0/IO3`. It is now wired to **`GPIO 13` (`/BUZZER_13`)** on pin 1 (`+`) and **`GND`** on pin 2 (`-`), matching firmware `BUZZER_PIN = 13`.
3. **Status LED Polarity & Pin (`D1`, `R4`):** Now wired as **`GPIO 33` (`/STATUS_LED_33`) → `R4` (`220 Ω`) → `D1` Anode (`A`) → `D1` Cathode (`K`) → `GND`**, matching the active-HIGH firmware specification.
4. **Power Path (`J1`, `J5`, `U1`):** `J1` (Battery JST) connects `VBAT` (Pin 1) and `B-` (Pin 2) to `J5` (TP4056+Boost Pins 1 & 2); `J5` Pin 3 (`OUT+`) feeds `+5V` to `U1` Pin 19 (`5V`), while `U1` Pin 1 (`3V3`) supplies `+3V3` to `U2`, `J3`, `J4`, and `C1`. `R1`/`R2` (`100 kΩ / 100 kΩ`) divide `/VBAT` into `/BAT_ADC_34` (`GPIO 34`).

---

## 3. Complete Bill of Materials (19 Footprints)

| Ref | Value / Part | Footprint | Qty | Side | Purpose |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `U1` | `ESP32-DevKitC-38P` | `LASTLINK_Custom:ESP32_DevKitC_38P` | 1 | Back | 38-pin ESP32 DevKit (`2×19` female headers, `25.4 mm`) |
| `U2` | `Ra02_Breakout_2x8` | `LASTLINK_Custom:Ra02_Breakout_2x8` | 1 | Back | Ai-Thinker Ra-02 SX1278 433 MHz (`2×8` female headers, `22.86 mm`) |
| `J3` | `OLED_I2C` | `Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical` | 1 | Front | 0.96" SSD1306 OLED (`GND, +3V3, SCL, SDA`) |
| `J4` | `GPS_NEO6M` | `Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical` | 1 | Back | NEO-6M GPS (`+3V3, GND, RX2, TX2`) |
| `J5` | `TP4056_BOOST` | `Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical` | 1 | Back | Charger/Boost (`VBAT, B-, +5V, GND`) |
| `J1` | `BATT_JST` | `Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` | 1 | Back | 18650 Li-Ion battery JST-PH 2-pin (`VBAT, B-`) |
| `SW1`–`SW3` | `BTN_SOS`, `BTN_SELECT`, `BTN_NEXT` | `Button_Switch_SMD:SW_Push_1P1T_NO_6x6mm_H9.5mm` | 3 | Front | Tactile push buttons (`6×6 mm`, `H = 9.5 mm`) |
| `D1` | `STATUS_LED` | `LED_SMD:LED_0805_2012Metric` | 1 | Front | Status LED (`GPIO 33`) |
| `BZ1` | `Buzzer` | `Buzzer_Beeper:Buzzer_12x9.5RM7.6` | 1 | Back | Passive piezo buzzer (`GPIO 13`) |
| `C1` | `220uF` | `Capacitor_THT:CP_Radial_D8.0mm_P3.50mm` | 1 | Back | LoRa `+3V3` bulk decoupling capacitor |
| `R1`, `R2` | `100k` | `Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder` | 2 | Back | Battery voltage divider (`VBAT` → `GPIO 34`) |
| `R4` | `220` | `Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder` | 1 | Back | Current-limiting resistor for `D1` |
| `H1`–`H4` | `M2.5` | `MountingHole:MountingHole_2.7mm_M2.5_Pad_Via` | 4 | All | Corner M2.5 mounting holes (`GND`) |

---

## 4. Verified Signal & Header Pinouts

### `U1` — 38-Pin ESP32-DevKitC Mapping
| ESP32 Pin | Pin Name | Net Name | Connected To |
| :---: | :--- | :--- | :--- |
| `1` | `3V3` | `+3V3` | `U2` Pin 3, `C1` (+), `J3` Pin 2, `J4` Pin 1 |
| `5` | `IO34` | `/BAT_ADC_34` | `R1` Pin 2 / `R2` Pin 1 |
| `7` | `IO32` | `/BTN_SOS_32` | `SW1` Pin 1 |
| `8` | `IO33` | `/STATUS_LED_33` | `R4` Pin 1 → `D1` |
| `10` | `IO26` | `/GPS_RX2_26` | `J4` Pin 3 |
| `11` | `IO27` | `/GPS_TX2_27` | `J4` Pin 4 |
| `12` | `IO14` | `/LORA_RST_14` | `U2` Pin 4 (`RESET`) |
| `14, 20, 38` | `GND` | `GND` | Common ground |
| `15` | `IO13` | `/BUZZER_13` | `BZ1` Pin 1 (`+`) |
| `19` | `5V` | `+5V` | `J5` Pin 3 (`OUT+`) |
| `24` | `IO15` | `/BTN_NEXT_15` | `SW3` Pin 1 |
| `25` | `IO2` | `/LORA_DIO0_2` | `U2` Pin 5 (`DIO0`) |
| `27` | `IO4` | `/BTN_SELECT_4` | `SW2` Pin 1 |
| `30` | `IO5` | `/LORA_NSS_5` | `U2` Pin 15 (`NSS`) |
| `31` | `IO18` | `/LORA_SCK_18` | `U2` Pin 12 (`SCK`) |
| `32` | `IO19` | `/LORA_MISO_19` | `U2` Pin 13 (`MISO`) |
| `33` | `IO21` | `/OLED_SDA_21` | `J3` Pin 4 (`SDA`) |
| `36` | `IO22` | `/OLED_SCL_22` | `J3` Pin 3 (`SCL`) |
| `37` | `IO23` | `/LORA_MOSI_23` | `U2` Pin 14 (`MOSI`) |

### Module Headers (`J3`, `J4`, `J5`, `J1`, `U2`)
- **`J3` (OLED, Front):** `1: GND`, `2: +3V3`, `3: OLED_SCL_22`, `4: OLED_SDA_21`
- **`J4` (GPS, Back):** `1: +3V3`, `2: GND`, `3: GPS_RX2_26`, `4: GPS_TX2_27`
- **`J5` (Charger/Boost, Back):** `1: VBAT (B+)`, `2: B-`, `3: +5V (OUT+)`, `4: GND (OUT-)`
- **`J1` (Battery JST, Back):** `1: VBAT`, `2: B-`
- **`U2` (Ra-02 2×8, Back):** Left row `1: GND`, `2: GND`, `3: +3V3`, `4: RESET`, `5: DIO0`, `6–8: NC`; Right row `9: GND`, `10–11: NC`, `12: SCK`, `13: MISO`, `14: MOSI`, `15: NSS`, `16: GND`

---

## 5. Project Files & Verification Status

### Files Added / Updated
- Schematic & PCB: [`hardware/kicad/LASTLINK'.kicad_sch`](../hardware/kicad/LASTLINK'.kicad_sch), [`hardware/kicad/LASTLINK'.kicad_pcb`](../hardware/kicad/LASTLINK'.kicad_pcb)
- Custom Symbol & Footprint Libraries: [`hardware/kicad/LASTLINK_Custom.kicad_sym`](../hardware/kicad/LASTLINK_Custom.kicad_sym), [`hardware/kicad/LASTLINK_Custom.pretty/`](../hardware/kicad/LASTLINK_Custom.pretty), [`hardware/kicad/sym-lib-table`](../hardware/kicad/sym-lib-table), [`hardware/kicad/fp-lib-table`](../hardware/kicad/fp-lib-table)
- Mechanical & 3D Exports: [`docs/MECHANICAL_SPEC.md`](./MECHANICAL_SPEC.md), [`exports/lastlink_board.step`](../exports/lastlink_board.step) (`2,298,565` bytes)

### Automated KiCad 8 CLI Checks (`kicad-cli`)
- **ERC (`kicad-cli sch erc`):** `0` errors, `0` warnings.
- **DRC (`kicad-cli pcb drc --schematic-parity`):** `0` DRC violations, `0` unconnected items, `0` footprint errors, `0` schematic parity issues (`225` track segments, `8` vias, `1` antenna keep-out zone).
- **STEP Export (`kicad-cli pcb export step --subst-models`):** Succeeded (`exit 0`).

---

## 6. Remaining Steps Before Fabrication & Assembly

1. **Optional Ground Pour:** If desired, add `GND` copper pours on `B.Cu`/`F.Cu` (the ESP32 antenna keep-out `rule_area` will automatically block copper pour under the antenna) and re-run `kicad-cli pcb drc --schematic-parity`.
2. **Gerber & Drill Export:** Export Gerbers and Excellon drill files via `kicad-cli pcb export gerbers` / `drill`.
3. **Physical Header Check Before Soldering:** Before soldering the female `PinSocket` headers onto the back (`B.Cu`) and `J3` onto the front (`F.Cu`), dry-fit your physical 38-pin ESP32-DevKitC, Ra-02 breakout, NEO-6M GPS, TP4056+Boost, and 0.96" OLED against the silkscreen pin labels to verify pin-1 orientation and header row spacing.
