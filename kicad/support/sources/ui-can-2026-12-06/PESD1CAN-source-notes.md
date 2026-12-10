# Nexperia PESD1CAN source access

2026-12-06: Read the [official PDF](https://assets.nexperia.com/documents/data-sheet/PESD1CAN.pdf) using the web PDF reader. Direct curl download returned HTTP403; no local PDF is present. Rev04,15 February2008; Nexperia2017 copyright footer.

Verified p2: SOT23; pin1 cathode1, pin2 cathode2, pin3 common cathode. The bidirectional structure and Fig8 p7 connect pin3 to the CAN-side ground. Page4:24V standoff,40V maximum clamp at1A and70V at3A. Place close to the connector with short ground return. Package SOT23 is shared with the Nexperia manufacturer reflow land already audited in this project. Detailed network transient/EMC validation remains separate.
