# LASTLINK Shield v4.1 — Hardware & PCB Design Documentation

This document records the final routed hardware design, power safeguards, BOM, pinout mappings, RF/grounding implementation, and verification results for **LASTLINK Shield v4.1** (`hardware/kicad/LASTLINK'.kicad_sch` and `hardware/kicad/LASTLINK'.kicad_pcb`).

For enclosure dimensions, Onshape sketch coordinates, and 3D CAD sync, see [`MECHANICAL_SPEC.md`](./MECHANICAL_SPEC.md).  
For firmware architecture, mesh protocol, and software pin usage, see [`LASTLINK.md`](./LASTLINK.md).

---

## 1. Power Architecture & Electrical Safeguards (`P0`)

```text
[103450 LiPo] ──► [J1: Keyed JST-PH 2.0mm]
                         │
                         ▼
              [U3: TP4056 + DW01A] ──(USB-C Charge Only)
                         │
                    OUT+ (/VBAT_RAW)
                         │
                         ▼
               [SW4: SPDT Slide Switch] ──► /VBAT_SW
                         │
                         ├──► [R1/R2 100k Divider + C3] ──► ESP32 GPIO 34 (BAT_ADC)
                         ├──► [BZ1 (+) → Q1 (BC547) + R5 (1k) ← GPIO 13]
                         ▼
              [U4: 5V Boost Daughter Module] ──► [D2: 1N5819 Schottky] ──► U1 (5V/VIN)
                         │
                         ▼
         [U1 3V3 LDO] ──► [C1: 220µF + C2: 100nF near U2] ──► U2 (Ra-02) + J3 (OLED) + J4 (GPS6MV2)
```

* **LDO Brownout Elimination (`U4`):** A `5 V` boost daughter module (`LASTLINK_Custom:Boost_5V_Module`) steps `/VBAT_SW` (`3.0–4.2 V`) up to `5.0 V` before feeding `U1` Pin 19 (`5V`/`VIN`), preventing AMS1117 brownouts during LoRa `+20 dBm` + Wi-Fi TX bursts.
* **USB Back-Feed Isolation (`D2`):** A `1N5819` Schottky diode in series between `U4` `VOUT+` and `U1` `5V` prevents `U1`'s USB `5 V` from driving current backward into `U4`/`U3` during firmware flashing.
* **External Power Switch (`SW4`):** Edge-mounted right-angle `SS-12D00G3` SPDT switch isolates `/VBAT_RAW` from `/VBAT_SW` (so neither `U4` nor the `R1/R2` divider draws current when switched off).
* **Reverse-Polarity Protection (`J1`):** Keyed `JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` header replaces the unkeyed `2.54 mm` header.

---

## 2. Mechanical & RF Layout Improvements (`P1` / `P2` / `P3`)

* **Zero Front/Back Header Collisions:** `U2` (`Ra-02`) sits on the upper-left Back (`B.Cu`), completely clear of the centered `J3` OLED (`27 × 27 mm`) box on `F.Cu`.
* **Flush Bottom USB-C (`U3`):** `U3` (`TP4056_USBC_Module`) is shifted north so its front `1×01` alignment sockets sit cleanly inside `Edge.Cuts` with the USB-C port flush at the bottom wall.
* **LED & Buzzer Clearances:** `D1` (`5 mm` LED) sits `8.0 mm` north above `J3`; `BZ1` (`Ø12 mm` buzzer) sits west of `U1` (`>= 7.0 mm` clear of `U1` pins) and is driven low-side from `/VBAT_SW` via `Q1` (`BC547`) + `R5` (`1 kΩ`) on `GPIO 13`.
* **Decoupling & Antenna Rules:**
  * `C1` (`220 µF` electrolytic) and `C2` (`100 nF` ceramic) sit directly below `U2` Pin 3 (`+3V3`) & `GND`; `C3` (`100 nF` ceramic) sits adjacent to `U1` Pin 5 (`IO34`).
  * `ANT1` (`LoRa_Spring_Ant_Mount`) is shifted east (`16.0 mm` from `H1`; use a nylon M2.5 standoff at `H1`).
  * Both `rule_area` keep-out zones (`ESP32 ANT` and `LoRa ANT1`) block copper pours, tracks, and vias on `F.Cu` and `B.Cu`.
  * `F.Cu` and `B.Cu` `GND` copper pours + `22` stitching vias provide an unbroken `B.Cu` ground counterpoise under `ANT_GPS1` (`25 × 25 mm` ceramic GPS patch).

---

## 3. Complete Bill of Materials (29 Footprints)

| Ref | Value / Part | Footprint | Qty | Side | Purpose |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `U1` | `ESP32-DevKitC-38P` | `LASTLINK_Custom:ESP32_DevKitC_38P` | 1 | Back | 38-pin ESP32 DevKit (`2×19` female sockets) |
| `U2` | `Ra02_Breakout_2x8` | `LASTLINK_Custom:Ra02_Breakout_2x8` | 1 | Back | Ai-Thinker Ra-02 SX1278 433 MHz (`2×8` female sockets) |
| `U3` | `TP4056_USBC` | `LASTLINK_Custom:TP4056_USBC_Module` | 1 | Back | TP4056 USB-C daughter module (`2×1×02` + `2×1×01` sockets) |
| `U4` | `MT3608_5V_BOOST` | `LASTLINK_Custom:Boost_5V_Module` | 1 | Back | 5 V DC-DC boost daughter module (`2×1×02` sockets) |
| `J3` | `OLED_I2C` | `LASTLINK_Custom:OLED_096_I2C_1x04` | 1 | Front | 0.96" SSD1306 OLED (`GND, +3V3, SCL, SDA`) |
| `J4` | `GPS6MV2` | `LASTLINK_Custom:GPS6MV2_Module_1x04` | 1 | Back | NEO-6M GPS (`VCC, RX, TX, GND`) |
| `J1` | `JST_PH_2P` | `Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` | 1 | Back | Keyed LiPo input (`VBAT, B-`) |
| `SW1`–`SW3` | `BTN_SOS`, `BTN_SELECT`, `BTN_NEXT` | `Button_Switch_THT:SW_PUSH-12mm` | 3 | Front | `12×12 mm` THT tactile push buttons |
| `SW4` | `SS-12D00G3` | `Button_Switch_THT:SW_Slide_SPDT_Angled_CK_OS102011MA1Q` | 1 | Back | Edge-mounted main battery power switch |
| `D1` | `STATUS_LED` | `LED_THT:LED_D5.0mm` | 1 | Front | 5 mm status LED (`GPIO 33`) |
| `D2` | `1N5819` | `Diode_THT:D_DO-41_SOD81_P7.62mm_Horizontal` | 1 | Back | Schottky diode isolating `U1` USB from `U4`/`U3` |
| `BZ1` | `Buzzer` | `Buzzer_Beeper:Buzzer_12x9.5RM7.6` | 1 | Front | Passive piezo buzzer driven from `/VBAT_SW` |
| `Q1` | `BC547` | `Package_TO_SOT_THT:TO-92_Inline` | 1 | Back | Low-side NPN buzzer driver (`GPIO 13`) |
| `C1` | `220uF` | `Capacitor_THT:CP_Radial_D8.0mm_P3.50mm` | 1 | Back | Electrolytic bulk decoupling (`+3V3` / `GND` at `U2`) |
| `C2`, `C3` | `100nF` | `Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm` | 2 | Back | Ceramic disc decoupling (`+3V3` at `U2` & `BAT_ADC_34` at `U1`) |
| `R1`, `R2` | `100k` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | 2 | Back | Battery voltage divider (`VBAT_SW` → `GPIO 34`) |
| `R4` | `220` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | 1 | Back | Current-limiting resistor for `D1` |
| `R5` | `1k` | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | 1 | Back | Base resistor for `Q1` (`GPIO 13`) |
| `H1`–`H4` | `M2.5` | `MountingHole:MountingHole_2.7mm_M2.5_Pad_Via` | 4 | All | Corner M2.5 mounting holes (`GND`; nylon standoff at `H1`) |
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
| `14, 20, 38` | `GND` | `GND` | Common ground (`F.Cu` & `B.Cu` pours) |
| `15` | `IO13` | `/BUZZER_13` | `R5` → `Q1` Base (`B`) |
| `19` | `5V` | `/5V_SYS` | `D2` (`K`) ← `U4` (`VOUT+`) |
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

## 5. Fabrication & Verification Status (`kicad-cli` + FreeRouting v2.6.0)

* **ERC (`kicad-cli sch erc`):** `0` errors, `0` warnings.
* **Routing & Copper Pours:** `100%` routed via FreeRouting v2.6.0 (`0.55 mm` Power nets, `0.25 mm` Signal nets, `13` routing vias) + `F.Cu`/`B.Cu` `GND` copper pours + `22` `GND` stitching vias.
* **DRC (`kicad-cli pcb drc --schematic-parity`):** `0` DRC violations, `0` unconnected items, `0` footprint errors, `0` schematic parity issues (`exit 0`).
* **Fabrication Outputs (`exports/gerbers/`):** Complete Gerber set + Excellon drill file (`LASTLINK'.drl`) exported.
* **3D CAD Sync (`exports/lastlink_board.step`):** Exported (`2,926,795` bytes, `exit 0`).
