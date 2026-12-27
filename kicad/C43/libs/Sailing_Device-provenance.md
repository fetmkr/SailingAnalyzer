# Sailing_Device source and rights record

Created 2026-12-06 for this project. Symbols, footprints, simplified STEP solids,
and their generators were authored from manufacturer dimensional and pin facts.
No third-party KiCad symbol, footprint or STEP file was imported for this library.
The existing `Sailing_GNSS` upstream KiCad attribution remains unchanged.

Manufacturer PDFs, diagrams and website snapshots retain their respective rights;
keeping engineering references locally does not grant a right to redistribute the
manufacturer documents. No new public distribution licence is assigned to this
project's original design files by this task. KiCad KLC is a design convention,
not a certification or a substitute for an asset licence.

The `sources/selected-parts-2026-12-06` manifest records URLs, revisions, roles and
SHA-256 checksums. SparkFun Eagle files and their `LICENSE.md` were retrieved during
the earlier board-based investigation; they are historical reference only and
were **not** used to generate a carrier-board footprint. The latest user decision
is bare BNO086 chip assembly.

The 3D source uses OpenCascade through the installed Python binding only to build
original geometric solids; the STEP files have no runtime dependency on it.
Geometry limitations and the unresolved PAM8904E exposed-pad connection are in
`../support/docs/selected-parts-library.md`.


KLC refinement, 2026-12-06: RAK footprints and original STEP solids were rotated
90 degrees counterclockwise in PCB coordinates and renamed to `_15x23mm`.
Official kicad-library-utils checks were run without changing their rules or
importing their code into these CAD assets. The tool revision and original
reports are recorded in `../support/reports/klc`. Portable project paths, BOM fields and
the unselected generic battery are explicitly documented project exceptions.


Manufacturer-manual recheck on the same date removed two unsupported 8MB Flash
RAK3112 symbols. The documented module is 16MB Flash + 8MB PSRAM; only RF/IPEX
options for that memory configuration remain. No footprint or STEP geometry was
changed by this correction. The current library has six symbols.

Subsequent full manufacturer audit on 2026-12-06 removed unsupported STEP details
(markings, assumed shield/connector shapes, buzzer sound hole and cell terminals).
Only cited dimensional envelopes and dimensioned Mallory parts remain. See
`../support/docs/manufacturer-audit-2026-12-06.md` for nominal/tolerance limitations.
