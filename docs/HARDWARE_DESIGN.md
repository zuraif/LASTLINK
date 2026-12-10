# LASTLINK Shield v4 — Hardware & PCB Design Documentation

This document records the hardware architecture, schematic changes, pinout mappings, bill of materials (BOM), custom KiCad landing-zone libraries, and verification status for the **LASTLINK Centered All-THT Shield** (`hardware/kicad/LASTLINK'.kicad_sch` and `hardware/kicad/LASTLINK'.kicad_pcb`).

For enclosure dimensions, Onshape sketch coordinates, and 3D CAD sync, see [`MECHANICAL_SPEC.md`](./MECHANICAL_SPEC.md).  
For firmware architecture, mesh protocol, and software pin usage, see [`LASTLINK.md`](./LASTLINK.md).

---

## 1. Shield Architecture Overview

The PCB is a **double-sided, lab-friendly all-through-hole handheld shield** (`82.0 × 134.0 mm`, `1.60 mm` FR-4, 2-layer) with centered front UI, edge-mounted `12×12 mm` buttons, a dedicated pin-free LiPo bay on the back, and female `PinSocket` daughter-module mounting:

| Side | Subsystem | Components | Placement & Mechanical Notes |
| :--- | :--- | :--- | :--- |
| **Front (`F.Cu`)** | Status LED | `D1` (`5 mm` THT LED) | Top-middle centered above the OLED (`GPIO 33`) |
| **Front (`F.Cu`)** | Display | `J3` (0.96" I2C OLED `1×04` female header) | Centered horizontally (`27 × 27 mm` landing box; 3D socket aligned to pins) |
| **Front (`F.Cu`)** | GPS Antenna | `ANT_GPS1` (`26 × 26 mm` ceramic patch landing box) | Centered below OLED; coax routes from `J4` on Back (zero pins inside) |
| **Front (`F.Cu`)** | Audio | `BZ1` (Passive Buzzer) | Centered below GPS patch (`90°`/`270°` vertical orientation) |
| **Front (`F.Cu`)** | Edge Buttons | `SW2` (`SELECT`) & `SW3` (`NEXT`), `SW1` (`SOS`) | `12×12 mm` THT buttons: `SELECT`/`NEXT` vertical on left edge; `SOS` on right edge |
| **Top Edge** | LoRa Antenna | `ANT1` (`2 × Ø2.0 mm` NPTH tie-down holes) | Straps coax helical spring antenna pointing straight up in copper-free keep-out |
| **Back (`B.Cu`)** | Microcontroller | `U1` (38-pin ESP32-DevKitC / NodeMCU-32S) | Bottom-right (`2×19` female sockets, `25.4 mm` spacing); USB at bottom edge |
| **Back (`B.Cu`)** | Charger Daughter | `U3` (TP4056 USB-C w/ DW01A Protection) | Bottom-left (`2 × 1×02` female headers at `OUT+/B+` & `B-/OUT-` + 2 front `IN+/IN-` support sockets); USB-C at bottom edge |
| **Back (`B.Cu`)** | LiPo Battery Bay | `BAT_BAY1` (`34 × 50 mm` pin-free zone) | Middle-left (`103450` 1800–2000 mAh pouch space, zero pins inside) |
| **Back (`B.Cu`)** | LoRa Radio | `U2` (Ai-Thinker Ra-02 / SX1278 breakout) | Upper-center/left (`2×8` female sockets, `22.86 mm` spacing); IPEX facing top |
| **Back (`B.Cu`)** | GNSS Receiver | `J4` (u-blox NEO-6M `GPS6MV2` `1×04` header) | Middle-right (`26 × 36 mm` landing box, `VCC / RX / TX / GND`) |
| **Back (`B.Cu`)** | Battery & Passives | `J1` (`2.54 mm` 2-pin), `C1` (`220 µF`), `C2`/`C3` (`100 nF`), `R1`/`R2`/`R4` | All lab THT electrolytic, ceramic disc, and 1/4 W axial resistors |
| **All Layers** | Mounting | `H1`–`H4` (`4 × M2.5`, `Ø2.70 mm` drill) | Corner mounting holes tied to `GND` |

### RF Keep-Out Zones (`F.Cu` & `B.Cu` `rule_area`)
1. **ESP32 DevKit Antenna:** `Board BL X = 51.00..69.00 mm`, `Y = 48.00..55.50 mm` (no copper pour).
2. **LoRa Spring Antenna Anchor (`ANT1`):** `Board BL X = 9.00..23.00 mm`, `Y = 126.50..133.50 mm` (no copper pour).

---

## 2. Key Hardware Fixes & Lab Component Updates

1. **OLED & Module 3D Pin Alignment Fixed:** Corrected `PinSocket_1x04` 3D model rotation (`-90°`) in `OLED_096_I2C_1x04` and `GPS6MV2_Module_1x04`, and `PinSocket_1x02` (`-90°`) + `1×01` alignment pins in `TP4056_USBC_Module`, so 3D socket pins align directly with PCB drill pads.
2. **TP4056 Female-Header Daughter Mount (`U3`):** Mounted via two `1×02` female `PinSocket` headers at `OUT+/B+` and `B-/OUT-` plus two unpowered mechanical `1×01` support sockets at the front `IN+/IN-` corners flanking the USB-C port. `OUT+` feeds `U1` Pin 19 (`5V`/`VIN`). *(Note: Without a boost stage, `U1`'s AMS1117 3.3 V LDO drops ~1.1 V, limiting battery runtime above ~4.0 V unless a low-dropout 3.3 V regulator or boost stage is added.)*
3. **GPS Pinout Corrected (`J4` `GPS6MV2`):** Matches the physical module header **`VCC | RX | TX | GND`** (`GPIO 27 TX2 → RX`, `GPIO 26 RX2 ← TX`).
4. **100% Through-Hole Lab Components:**
   - `SW1`–`SW3`: `Button_Switch_THT:SW_PUSH-12mm` (`12×12 mm` THT tactile buttons).
   - `D1`: `LED_THT:LED_D5.0mm` (`5 mm` THT LED, cathode fixed to `GND`).
   - `R1`, `R2`, `R4`: `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` (`1/4 W` axial).
   - `C1`: `Capacitor_THT:CP_Radial_D8.0mm_P3.50mm` (`220 µF` electrolytic); `C2`, `C3`: `Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm` (`100 nF` ceramic disc).
   - `J1`: `PinHeader_1x02_P2.54mm_Vertical` (`2.54 mm` 2-pin header for LiPo / 3.7 V battery leads).

---

## 3. Complete Bill of Materials (24 Footprints)

| Ref | Value / Part | Footprint | Qty | Side | Purpose |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `U1` | `ESP32-DevKitC-38P` | `LASTLINK_Custom:ESP32_DevKitC_38P` | 1 | Back | 38-pin ESP32 DevKit (`2×19` female sockets) |
| `U2` | `Ra02_Breakout_2x8` | `LASTLINK_Custom:Ra02_Breakout_2x8` | 1 | Back | Ai-Thinker Ra-02 SX1278 433 MHz (`2×8` female sockets) |
| `U3` | `TP4056_USBC` | `LASTLINK_Custom:TP4056_USBC_Module` | 1 | Back | TP4056 USB-C daughter module (`2×1×02` + `2×1×01` sockets) |
| `J3` | `OLED_I2C` | `LASTLINK_Custom:OLED_096_I2C_1x04` | 1 | Front | 0.96" SSD1306 OLED (`GND, +3V3, SCL, SDA`) |
| `J4` | `GPS6MV2` | `LASTLINK_Custom:GPS6MV2_Module_1x04` | 1 | Back | NEO-6M GPS (`VCC, RX, TX, GND`) |
| `J1` | `BATT_2P` | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | 1 | Back | Battery power input (`VBAT, B-`) |
| `SW1`–`SW3` | `BTN_SOS`, `BTN_SELECT`, `BTN_NEXT` | `Button_Switch_THT:SW_PUSH-12mm` | 3 | Front | `12×12 mm` THT tactile push buttons |
| `D1` | `STATUS_LED` | `LED_THT:LED_D5.0mm` | 1 | Front | 5 mm status LED (`GPIO 33`) |
| `BZ1` | `Buzzer` | `Buzzer_Beeper:Buzzer_12x9.5RM7.6` | 1 | Front | Passive piezo buzzer (`GPIO 13`) |
| `C1` | `220uF` | `Capacitor_THT:CP_Radial_D8.0mm_P3.50mm` | 1 | Back | Electrolytic bulk decoupling (`+3V3` / `GND`) |
| `C2`, `C3` | `100nF` | `Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm` | 2 | Back | Ceramic disc decoupling (`+3V3` & `BAT_ADC_34`) |
| `R1`, `R2` | `100k` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | 2 | Back | Battery voltage divider (`VBAT` → `GPIO 34`) |
| `R4` | `220` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | 1 | Back | Current-limiting resistor for `D1` |
| `H1`–`H4` | `M2.5` | `MountingHole:MountingHole_2.7mm_M2.5_Pad_Via` | 4 | All | Corner M2.5 mounting holes (`GND`) |
| `ANT1` | `LORA_ANT_MOUNT` | `LASTLINK_Custom:LoRa_Spring_Ant_Mount` | 1 | Top | `2 × Ø2.0 mm` NPTH tie-down holes for spring antenna |
| `ANT_GPS1` | `GPS_PATCH_25x25` | `LASTLINK_Custom:GPS_Patch_25x25` | 1 | Front | `26 × 26 mm` ceramic GPS patch landing zone |
| `BAT_BAY1` | `LIPO_BAY_103450` | `LASTLINK_Custom:LiPo_Bay_103450` | 1 | Back | `34 × 50 mm` pin-free LiPo battery landing zone |

---

## 4. Verified Signal & Header Pinouts

### `U1` — 38-Pin ESP32-DevKitC Mapping
| ESP32 Pin | Pin Name | Net Name | Connected To |
| :---: | :--- | :--- | :--- |
| `1` | `3V3` | `+3V3` | `U2` Pin 3, `C1` (+), `C2`, `J3` Pin 2, `J4` Pin 1 |
| `5` | `IO34` | `/BAT_ADC_34` | `R1` Pin 2 / `R2` Pin 1 / `C3` |
| `7` | `IO32` | `/BTN_SOS_32` | `SW1` Pin 1 |
| `8` | `IO33` | `/STATUS_LED_33` | `R4` Pin 1 → `D1` (`A`) |
| `10` | `IO26` | `/GPS_RX2_26` | `J4` Pin 3 (`TX`) |
| `11` | `IO27` | `/GPS_TX2_27` | `J4` Pin 2 (`RX`) |
| `12` | `IO14` | `/LORA_RST_14` | `U2` Pin 4 (`RESET`) |
| `14, 20, 38` | `GND` | `GND` | Common ground |
| `15` | `IO13` | `/BUZZER_13` | `BZ1` Pin 1 (`+`) |
| `19` | `5V` | `/VBAT_OUT` | `U3` Pin 1 (`OUT+`) |
| `24` | `IO15` | `/BTN_NEXT_15` | `SW3` Pin 1 |
| `25` | `IO2` | `/LORA_DIO0_2` | `U2` Pin 5 (`DIO0`) |
| `27` | `IO4` | `/BTN_SELECT_4` | `SW2` Pin 1 |
| `30` | `IO5` | `/LORA_NSS_5` | `U2` Pin 15 (`NSS`) |
| `31` | `IO18` | `/LORA_SCK_18` | `U2` Pin 12 (`SCK`) |
| `32` | `IO19` | `/LORA_MISO_19` | `U2` Pin 13 (`MISO`) |
| `33` | `IO21` | `/OLED_SDA_21` | `J3` Pin 4 (`SDA`) |
| `36` | `IO22` | `/OLED_SCL_22` | `J3` Pin 3 (`SCL`) |
| `37` | `IO23` | `/LORA_MOSI_23` | `U2` Pin 14 (`MOSI`) |

---

## 5. Verification Status (`kicad-cli`)

* **ERC (`kicad-cli sch erc`):** `0` errors, `0` warnings.
* **DRC (`kicad-cli pcb drc --schematic-parity`):** `0` DRC violations, `0` footprint errors, `0` schematic parity issues (`56` unrouted pads ready for routing).
* **STEP Export (`kicad-cli pcb export step --subst-models`):** `exports/lastlink_board.step` exported (`2,440,273` bytes, `exit 0`).

---

## 6. Next Steps Before Fabrication
1. Route all `56` unrouted connections (manually or via FreeRouting) and optionally add `GND` copper pours (both antenna keep-out zones automatically block pour).
2. Re-run `kicad-cli pcb drc --schematic-parity` to verify `0` unconnected items, then export Gerbers & drill files.
