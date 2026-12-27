#!/usr/bin/env python3
"""Extract range-test events from existing session TXT logs. No third-party packages."""
import argparse
import csv
import io
import json
from pathlib import Path

COLUMNS = "boot_id test_session event local_ms utc_ms time_quality fix lat_e7 lon_e7 gps_age_ms role sf bw_khz power_dbm antenna_gain_dbi sequence peer_node rssi_dbm snr_db peer_rssi_dbm peer_snr_db peer_lat_e7 peer_lon_e7 sent acked ack_timeouts log_drops".split()


def read_events(paths):
    rows = []
    for path in paths:
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if "RANGE," not in line:
                continue
            values = next(csv.reader(io.StringIO(line.split("RANGE,", 1)[1])))
            if len(values) != len(COLUMNS):
                raise ValueError(f"{path}:{number}: incomplete range row ({len(values)} columns)")
            row = dict(zip(COLUMNS, values))
            for key in COLUMNS:
                if key not in {"boot_id", "test_session", "event", "role"}:
                    row[key] = int(row[key])
            row["source"] = path.name
            row["source_line"] = number
            row["latitude"] = row["lat_e7"] / 1e7 if row["fix"] and row["gps_age_ms"] < 3000 else ""
            row["longitude"] = row["lon_e7"] / 1e7 if row["latitude"] != "" else ""
            if row["latitude"] != "" and not (-90 <= row["latitude"] <= 90 and -180 <= row["longitude"] <= 180):
                raise ValueError(f"{path}:{number}: invalid GPS coordinate")
            rows.append(row)
    # Absence is not proof of loss: the other board's file may not be among the inputs.
    heard = {(r["test_session"], r["sequence"]) for r in rows if r["event"] == "RX"}
    for row in rows:
        row["peer_rx_seen_in_inputs"] = int((row["test_session"], row["sequence"]) in heard) if row["event"] in {"TX", "ACK_TIMEOUT"} else ""
    return rows


def export(rows, prefix):
    csv_path = Path(str(prefix) + ".csv")
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS + ["source", "source_line", "latitude", "longitude", "peer_rx_seen_in_inputs"])
        writer.writeheader()
        writer.writerows(rows)
    features = []
    for row in rows:
        if row["latitude"] == "":
            continue
        features.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [row["longitude"], row["latitude"]]}, "properties": row})
    geo_path = Path(str(prefix) + ".geojson")
    geo_path.write_text(json.dumps({"type": "FeatureCollection", "features": features}, ensure_ascii=False), encoding="utf-8")
    return csv_path, geo_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, default=Path("range-test"))
    args = parser.parse_args()
    rows = read_events(args.logs)
    if not rows:
        parser.error("No RANGE rows found; provide session .TXT logs from range mode.")
    paths = export(rows, args.output)
    print(f"{len(rows)} events -> {paths[0]} / {paths[1]}")


if __name__ == "__main__":
    main()
