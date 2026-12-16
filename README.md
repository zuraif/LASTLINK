# LASTLINK — Decentralized 433 MHz LoRa Mesh Handheld Transceiver

![Shield](https://img.shields.io/badge/Hardware-Shield%20v5.0%20(65%C3%97118mm)-EDBD2E?style=flat-square)
![Enclosure](https://img.shields.io/badge/Enclosure-Slim%2031.6mm%20Dual--Clear-1D1C20?style=flat-square)
![Firmware](https://img.shields.io/badge/Firmware-ESP32%20Arduino%203.x%20SSOT%20v3.0-blue?style=flat-square)

**Symmetric, zero-infrastructure 433 MHz LoRa emergency mesh communication & triage system built around an ESP32-DevKitC shield and all-through-hole lab hardware.**

> **[Launch Interactive Browser Digital Twin](https://sites.google.com/view/lastlinkdt/full-page-embed)**  
> *Simulate 433 MHz obstacle attenuation, multi-hop `[SENT] → [RELAY] → [ACK]` routing, the 13-state OLED handset UI, and the `192.168.4.1` Wi-Fi triage portal directly in your browser.*

## Hardware Showcase (Shield v5.0 & Slim 31.6 mm Enclosure)

| Assembled Node (Dual-Clear Enclosure) | Front PCB (`F.Cu` UI & GPS Patch) | Rear PCB (`B.Cu` RF, MCU & Power) |
| :---: | :---: | :---: |
| ![Assembled LASTLINK v5.0](./docs/images/lastlink_enclosure_assembled.png) | ![Front PCB](./docs/images/lastlink_pcb_front.png) | ![Rear PCB](./docs/images/lastlink_pcb_rear.png) |

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| **[Interactive Digital Twin](https://sites.google.com/view/lastlinkdt/full-page-embed)** | Live web-based 433 MHz RF terrain & OLED firmware simulator |
| [`firmware/LASTLINK.cpp`](./firmware/LASTLINK.cpp) | Unified C++ firmware (`Arduino-ESP32 Core 3.x`) shared across all handheld nodes |
| [`platformio.ini`](./platformio.ini) | PlatformIO build & library dependency configuration (`pio run -t upload`) |
| [`hardware/kicad/`](./hardware/kicad/) | KiCad 8 schematic, PCB (`LASTLINK'.kicad_pro` / `.kicad_pcb`), and `LASTLINK_Custom` libraries |
| [`exports/lastlink_board.step`](./exports/lastlink_board.step) | 3D STEP assembly of Shield v5.0 for CAD collision checks & enclosure sync |
| [`exports/gerbers/`](./exports/gerbers/) | 2-layer fabrication Gerbers and Excellon drill file (`LASTLINK'.drl`) |
| [`hardware/`](./hardware/) | Slim `31.60 mm` enclosure CAD (`params.json`, `.step`/`.stl`, laser `.dxf`, `LASTLINK_TechPack.pdf`) & KiCad 8 files |
| [`docs/LASTLINK.md`](./docs/LASTLINK.md) | System Architecture, 44-byte Binary Protocol, Mesh Routing & UI Spec (SSOT v3.0) |
| [`docs/HARDWARE_DESIGN.md`](./docs/HARDWARE_DESIGN.md) | Shield v5.0 (`65 × 118 mm`) PCB floorplan, custom footprints, netlist & RF keep-out spec |
| [`docs/MECHANICAL_SPEC.md`](./docs/MECHANICAL_SPEC.md) | Coordinates (`Board BL`, KiCad `.pos`), STEP bounds & Slim `31.60 mm` enclosure stackup |
| [`docs/LASTLINK_research.md`](./docs/LASTLINK_research.md) | Background survey of decentralized LoRa mesh protocols (Meshtastic, MeshCore, etc.) |

---

## Core System Highlights

* **100% Symmetric Peer-to-Peer Topology:** Every handheld unit runs identical firmware and operates simultaneously as a field communicator, autonomous multi-hop relay, and on-demand `192.168.4.1` Wi-Fi triage portal.
* **44-Byte Authenticated Binary Protocol:** Packs fixed-point `latE7`/`lonE7` GPS coordinates (`~1.1 cm` resolution), hop tracking, and a keyed 16-bit FNV-1a MAC (`0xA55A9C39`) into a strict 44-byte frame.
* **Controlled Flooding & Light Sleep:** Uses a 32-entry duplicate ring buffer, randomized anti-collision relay backoff, and Light Sleep with hardware `DIO0` (`GPIO 2`) wakeup.
* **Dual-Mode Rescue Radar:** Automatically switches between outdoor GPS Haversine distance/bearing and an indoor 28-sample RSSI oscilloscope sparkline for RF-only nodes.

---

## Hardware Stack (Shield v5.0 + Slim 31.6 mm Enclosure)

* **Board Form Factor:** `65.0 × 118.0 mm` (`R5` corners, `1.6 mm` 2-layer FR-4, 100% THT lab assembly, milled right-edge GPS coax notch `NOTCH_GPS`, and 3 coax zip-tie anchors `ANT_TIE1`–`ANT_TIE3`).
* **MCU:** 38-pin `ESP32-DevKitC` (`22.86 mm` / `0.9 in` row pitch) mounted on rear female PinSockets with bottom USB flush at `Y = 0`.
* **RF Transceiver:** `Ai-Thinker Ra-02` (`SX1278`, `433 MHz` ISM, `+20 dBm`) on rear `2×8` female PinSockets + IPEX-to-SMA coax to top-left bulkhead (`X = 18 mm`).
* **GNSS & Display:** Front centered `0.96"` `SSD1306` I2C OLED (`GPIO 21/22`), front `25 × 25 mm` ceramic GPS patch (`ANT_GPS1`) over an unbroken `GND` counterpoise, connected via rear `GPS6MV2` (`NEO-6M`, `GPIO 26/27`).
* **UI, Audio & Power:** 3× `6×6 mm` tactile switches (`SEL`, `NXT`, `SOS` on `GPIO 4/15/32`), `BC547` low-side driven passive piezo buzzer (`GPIO 13`) w/ `1 kΩ` parallel bleed resistor, status LED (`GPIO 33`), `TP4056 USB-C` charger (`DW01A` isolated `/BATT_NEG`), `SS-12D00G3` side power switch, `1N5819` back-feed Schottky + `JP1` field bypass jumper, and `100k/100k` battery ADC divider (`GPIO 34`).
* **Enclosure (`71.5 × 124.5 × 31.6 mm`):** Front-down 3D-printed side perimeter frame + dual `3 mm` laser-cut clear cast acrylic plates (magnetic screw-head detachable front + `M2.5 × 14 mm` brass-standoff bolted back) + `3×` captive plunger keycaps.

---

## Build & Verification Quickstart

1. **Firmware:** Build and flash via PlatformIO (`pio run -t upload`) or Arduino IDE (`Arduino-ESP32 Core 3.x`), setting a unique `MY_NODE_ID` (`1..4`) per unit (`JP1` OPEN when USB is connected alongside a battery, or turn `SW4` OFF if `JP1` is shunted).
2. **PCB Verification & Fab (`kicad-cli`):**
   ```powershell
   kicad-cli sch erc --exit-code-violations "hardware/kicad/LASTLINK'.kicad_sch"
   kicad-cli pcb drc --schematic-parity --exit-code-violations "hardware/kicad/LASTLINK'.kicad_pcb"
   ```
   *(Standard 2-layer fab files in `exports/gerbers/`: `F_Cu.gtl`, `B_Cu.gbl`, `F_Mask.gts`, `B_Mask.gbs`, `F_Silkscreen.gto`, `B_Silkscreen.gbo`, `F_Paste.gtp`, `B_Paste.gbp`, `Edge_Cuts.gm1`, and `LASTLINK'.drl`.)*
3. **Enclosure:** Follow [`hardware/README.md`](./hardware/README.md) to print [`chassis_midframe.stl`](./hardware/exports/stl/chassis_midframe.stl) + `3×` [`button_keycap.stl`](./hardware/exports/stl/button_keycap.stl), laser-cut [`front_acrylic_3mm.dxf`](./hardware/exports/dxf/front_acrylic_3mm.dxf) & [`back_acrylic_3mm.dxf`](./hardware/exports/dxf/back_acrylic_3mm.dxf), or inspect [`LASTLINK_TechPack.pdf`](./hardware/exports/LASTLINK_TechPack.pdf).
