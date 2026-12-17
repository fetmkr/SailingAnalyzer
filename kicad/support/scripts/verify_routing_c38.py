"""Supplement KiCad DRC for the two Sailing Analyzer PCBs after a zone refill.

Usage: python3 verify_routing_c38.py /path/to/kicad
Dependencies: Python 3.10+, shapely 2.x and sexpdata.
Limits: current C38 and C36 stackups and geometry, assigned copper and U20
unused pads. This is a same-layer layout audit, not an insulation rating.
"""
from itertools import pairwise
from math import radians, cos, sin
from pathlib import Path
import sys
from sexpdata import loads
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import linemerge, unary_union

LAYERS = ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu")


def items(expr, name):
    return [e for e in expr if isinstance(e, list) and str(e[0]) == name]


def field(expr, name):
    return next(iter(items(expr, name)), [None, None])[1:]


def val(expr, name):
    return field(expr, name)[0]


def board(path):
    pcb = loads(path.read_text(encoding="utf-8"), nil=None, true=None)
    layers = tuple(e[1] for e in field(pcb, "layers") if e[1].endswith(".Cu"))
    if layers != LAYERS or items(pcb, "arc"):
        raise ValueError("Expected the 4-layer stack and straight tracks")
    return pcb


def pads(pcb):
    for fp in items(pcb, "footprint"):
        ref = next(o[2] for o in items(fp, "property") if o[1] == "Reference")
        x, y, angle = (field(fp, "at") + [0])[:3]
        c, s = cos(radians(angle)), sin(radians(angle))
        for pad in items(fp, "pad"):
            if str(pad[2]) == "np_thru_hole":
                continue
            dx, dy, a = (field(pad, "at") + [0])[:3]
            u, v = x + c*dx + s*dy, y - s*dx + c*dy
            w, h = field(pad, "size")
            if a % 90:
                raise ValueError(f"Review rotated pad {ref}")
            if a % 180:
                w, h = h, w
            shape = str(pad[3])
            if shape == "circle":
                geometry = Point(u, v).buffer(w/2, quad_segs=64)
            elif shape in {"roundrect", "rect"}:
                r = (val(pad, "roundrect_rratio") or 0) * min(w, h)
                geometry = box(u-w/2+r, v-h/2+r, u+w/2-r, v+h/2-r).buffer(r, quad_segs=64)
            else:
                raise ValueError(f"Review pad shape {ref}.{pad[1]}")
            layers = LAYERS if str(pad[2]) == "thru_hole" else [val(fp, "layer")]
            yield f"{ref}.{pad[1]}", val(pad, "net"), layers, geometry


def copper(pcb):
    for zone in items(pcb, "zone"):
        if items(zone, "keepout"):
            continue
        shapes = []
        for filled in items(zone, "filled_polygon"):
            pts = [pt[1:] for pt in items(field(filled, "pts"), "xy")]
            shapes.append(Polygon(pts).buffer(0))
        if not shapes:
            raise ValueError("Refill and save all zones before measuring")
        yield val(zone, "name"), val(zone, "net"), [val(zone, "layer")], unary_union(shapes)
    for track in items(pcb, "segment"):
        line = LineString([field(track, k) for k in ("start", "end")])
        yield "trace", val(track, "net"), [val(track, "layer")], line.buffer(val(track, "width")/2)
    for via in items(pcb, "via"):
        yield "via", val(via, "net"), LAYERS, Point(*field(via, "at")).buffer(val(via, "size")/2)


def isolation(pcb):
    groups = {ly: ([], []) for ly in LAYERS}
    for name, net, layers, geom in [*pads(pcb), *copper(pcb)]:
        if net in ("+3V3", "GND", "NMEA_ISO_5V", "CAN_TX", "CAN_RX") or name in ("U20.5", "U20.8", "J18.MP"):
            side = 1
        elif (net or "").startswith("/N2K_") or name in ("U20.3", "J8.MP"):
            side = 0
        else:
            raise ValueError(f"Unassigned domain {name} {net}")
        for layer in layers:
            groups[layer][side].append((name, net, geom))
    for ly, (left, right) in groups.items():
        for include_nc in (False, True):
            dist, first, second = min(
                (g.distance(h), a, b)
                for a, n, g in left for b, k, h in right
                if include_nc or (n and k and not (n.startswith("unconnected-") or k.startswith("unconnected-")))
            )
            print(f"NMEA {ly} include_NC={include_nc} {dist:.4f} mm {first} / {second}")
            if dist < 3 - 1e-6:
                raise ValueError("Below project layout reserve of 3 mm")


def transitions(pcb):
    # Count changes of underlying L3 net along continuous L4 paths.
    # A gap followed by the same net is not counted as a net change.
    planes = {net: geom for _, net, layers, geom in copper(pcb) if layers == ["In2.Cu"]}
    if set(planes) != {"+3V3", "+1V8_GNSS", "SYS_RAW", "GND"}:
        raise ValueError("Review updated layer 3 layout")
    traces = {}
    for track in items(pcb, "segment"):
        net = val(track, "net")
        if val(track, "layer") == "B.Cu" and net not in planes:
            traces.setdefault(net, []).append(LineString([field(track, k) for k in ("start", "end")]))
    for net, tracks in sorted(traces.items()):
        merged = unary_union(tracks)
        if merged.geom_type != "LineString":
            merged = linemerge(merged)
        for line in getattr(merged, "geoms", [merged]):
            hits = []
            for name, polygon in planes.items():
                intersection = polygon.intersection(line)
                for sub in getattr(intersection, "geoms", [intersection]):
                    if sub.length >= 0.001:
                        lo, hi = sorted(line.project(Point(sub.coords[i])) for i in (0, -1))
                        hits.append((lo, hi, name))
            for (_, end, a), (start, _, b) in pairwise(sorted(hits)):
                if a != b:
                    pt = line.interpolate((start + end)/2)
                    yield net, a, b, pt.x, pt.y


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    isolation(board(folder / "sailing_device_nmea.kicad_pcb"))
    main = board(folder / "sailing_device_main.kicad_pcb")
    changes = list(transitions(main))
    for net, a, b, x, y in changes:
        print(f"L4 {net} {a} -> {b} absolute_mm=({x:.3f}, {y:.3f})")
    print(f"L4 total={len(changes)} nets={len({r[0] for r in changes})}")
    critical = {"SD_SCK", "BNO_SDA", "BNO_SCL", "BNO_INT_N", "UI_SDA", "UI_SCL", "BUZZ_PWM"}
    if critical.intersection(row[0] for row in changes):
        raise ValueError("Inspect a new reference change on the priority routes")
