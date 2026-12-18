# Security Policy

## Supported Versions

| Component | Version | Supported |
| :--- | :--- | :--- |
| Firmware (`firmware/LASTLINK.cpp`) | v3.0 (SSOT) | :white_check_mark: |
| Hardware (`hardware/kicad/`) | Shield v5.0 | :white_check_mark: |
| Earlier prototypes | < v3.0 / < v5.0 | :x: |

## Reporting a Vulnerability

**Do not open a public GitHub issue for security vulnerabilities.**

Please report security issues privately by emailing `[INSERT_EMAIL]` with:
- A clear description of the vulnerability and affected component (firmware, 44-byte binary LoRa protocol, Wi-Fi triage portal, or hardware).
- Steps to reproduce or a proof-of-concept payload.
- Any suggested remediation, if available.

You will receive an acknowledgment within **48 hours** of your report.

## Scope

### In Scope
- **Packet Parsing:** Bounds checking, malformed frame handling, and deduplication ring-buffer behavior in the 44-byte binary LoRa protocol.
- **Authentication & Key Handling:** Issues affecting `MESH_SECRET` handling, the keyed 16-bit FNV-1a MAC verification, or replay/spoofing protections.
- **Firmware Memory Safety:** Buffer overflows, integer overflows, or crash vectors in `firmware/LASTLINK.cpp` (including the `192.168.4.1` Wi-Fi triage portal).

### Out of Scope
- Physical RF jamming or denial-of-service against the 433 MHz ISM band.
- Physical tampering or side-channel attacks requiring physical access to an unlocked device.
