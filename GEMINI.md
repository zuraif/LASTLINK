# LASTLINK Hardware & Enclosure Rules
- EDA Tool: KiCad (`.kicad_sch`, `.kicad_pcb`). Run all checks and exports via `kicad-cli` in the terminal.
- RF & Signal Integrity: 433 MHz LoRa transceiver (RFM96W) and ESP32-WROOM-DA antenna keep-out zones must have zero copper pour or ground planes underneath. Keep 433 MHz RF trace short and clear of high-speed SPI/UART lines.
- Mechanical Sync (Onshape): Whenever the PCB outline (`Edge.Cuts`), mounting holes, USB-C port, SMA antenna connector, OLED display, or tactile buttons move, regenerate `exports/lastlink_board.step` and update `MECHANICAL_SPEC.md` with exact X/Y coordinates referenced from the Drill/Place File Origin.
- Tolerances: 3D-printed enclosure walls >= 2.0 mm, PCB edge clearance >= 0.4 mm per side, heat-set insert bosses sized to M2.5/M3 datasheet specs, laser-cut acrylic lid kerf offset = 0.15 mm.
