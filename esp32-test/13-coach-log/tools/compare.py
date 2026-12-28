#!/usr/bin/env python3
"""Summarize one C42 outing locally. No coordinates, uploads or third-party modules."""
import argparse
import csv
import math
from collections import Counter
from statistics import median


def wrap(angle):
    return (angle + 180) % 360 - 180


def center(angles):
    """Return None for an ambiguous circular average."""
    x = sum(math.cos(math.radians(a)) for a in angles)
    y = sum(math.sin(math.radians(a)) for a in angles)
    if not angles or math.hypot(x, y) < 1e-6 * len(angles):
        return None
    return wrap(math.degrees(math.atan2(y, x)))


def read_rows(path, stats):
    with open(path, newline="", encoding="ascii", errors="replace") as source:
        header = next(csv.reader(source), [])
        required = {"seq", "boot_ms", "drops", "rmc_seq", "rmc_age_ms", "utc_ms",
                    "fix", "sog_kn", "cog_true_deg", "hdg_mag_deg", "rv_age_ms",
                    "rv_quality", "hdg_error_deg", "mag_age_ms", "mag_quality",
                    "cal_done", "imu_mismatch", "nmea_bad"}
        if not required.issubset(header):
            raise ValueError("코치보트 SD 기록 형식이 아닙니다.")
        for line in source:
            # A power cut can leave a torn final sector, even with a valid header.
            cells = line.rstrip("\r\n").split(",")
            if not line.endswith("\n") or len(cells) != len(header):
                stats["damaged"] += 1
                continue
            try:
                values = [float(s) if s else None for s in cells]
                row = dict(zip(header, values))
                if any(v is not None and not math.isfinite(v) for v in values):
                    raise ValueError
                counts = ("seq", "boot_ms", "drops", "rmc_seq", "fix", "cal_done",
                          "imu_mismatch", "nmea_bad")
                if any(row[k] is None or row[k] < 0 or not row[k].is_integer() for k in counts):
                    raise ValueError
            except ValueError:
                stats["damaged"] += 1
                continue
            yield row


def eligible(sample):
    return (sample["hdg_mag_deg"] is not None and sample["cal_done"] == 1
            and sample["rv_quality"] == 3 and sample["mag_quality"] in (2, 3)
            and sample["hdg_error_deg"] is not None and sample["hdg_error_deg"] <= 10
            and sample["rv_age_ms"] is not None and sample["rv_age_ms"] <= 400
            and sample["mag_age_ms"] is not None and sample["mag_age_ms"] < 500)


def straight_legs(rows, stats, min_kn):
    """Keep unique fixes only. Require three seconds of roughly straight COG.
    Split at gaps and turns using GPS only, never reject a row for large HDG error.
    """
    leg = []
    previous = None
    for row in rows:
        stats["rows"] += 1
        for key in ("drops", "imu_mismatch", "nmea_bad"):
            stats[key] = max(stats[key], int(row[key]))
        if row["hdg_mag_deg"] is not None:
            stats["heading"] += 1
        if row["fix"] == 1:
            stats["fix"] += 1
        if previous and (row["rmc_seq"] == previous["rmc_seq"] or
                         (row["utc_ms"] is not None and row["utc_ms"] == previous["utc_ms"])):
            continue
        previous = row
        moving = (row["fix"] == 1 and row["utc_ms"] is not None and
                  row["rmc_age_ms"] is not None and row["rmc_age_ms"] <= 500 and
                  row["sog_kn"] is not None and row["sog_kn"] >= min_kn and
                  row["cog_true_deg"] is not None and 0 <= row["cog_true_deg"] <= 360)
        if moving:
            stats["moving"] += 1
        if leg:
            elapsed = row["boot_ms"] - leg[-1]["boot_ms"]
            new_leg = (not moving or not 0 < elapsed <= 1600 or
                       not 0 < (row["utc_ms"] - leg[-1]["utc_ms"]) % 86400000 <= 1600 or
                       abs(wrap(row["cog_true_deg"] - leg[0]["cog_true_deg"])) > 12 or
                       abs(wrap(row["cog_true_deg"] - leg[-1]["cog_true_deg"])) > 10)
            if new_leg:
                if len(leg) >= 4 and leg[-1]["boot_ms"] - leg[0]["boot_ms"] >= 3000:
                    yield leg
                leg = []
        if moving:
            leg.append(row)
    if len(leg) >= 4 and leg[-1]["boot_ms"] - leg[0]["boot_ms"] >= 3000:
        yield leg


def summarize(leg, declination):
    usable = [r for r in leg if eligible(r)]
    delta = [wrap(r["hdg_mag_deg"] + (declination or 0) - r["cog_true_deg"]) for r in usable]
    course = center([r["cog_true_deg"] for r in leg]) % 360
    bias = center(delta) if len(delta) >= 3 else None
    scatter = median(abs(wrap(d-bias)) for d in delta) if bias is not None else None
    return course, len(usable), bias, scatter


def main():
    parser = argparse.ArgumentParser(description="코치보트 보행 기록에서 직진 구간의 헤딩과 침로를 비교합니다.")
    parser.add_argument("file")
    parser.add_argument("--declination", type=float, help="현지 편각(도), 동쪽 양수, 서쪽 음수")
    parser.add_argument("--min-kn", type=float, default=2.0, help="최소 대지속력(노트), 기본 2")
    args = parser.parse_args()
    if args.declination is not None and not -180 <= args.declination <= 180:
        parser.error("편각은 -180에서 180 사이입니다.")
    if not math.isfinite(args.min_kn) or args.min_kn <= 0:
        parser.error("속력 기준은 양수여야 합니다.")
    stats = Counter()
    if args.declination is None:
        print("편각 미입력 · 자북 헤딩과 진북 침로의 원시 차이입니다. 절대 방위 오차로 해석하지 마세요.")
    else:
        print(f"편각 {args.declination:+.2f}° 적용 · 진북 환산 헤딩에서 진북 침로를 뺀 값입니다.")
    try:
        for leg in straight_legs(read_rows(args.file, stats), stats, args.min_kn):
            course, count, bias, scatter = summarize(leg, args.declination)
            stats["legs"] += 1
            stats["used"] += count
            result = ("비교할 헤딩 부족 또는 방향 분산이 큼" if bias is None
                      else f"평균차 {bias:+.1f}° · 중심에서 벗어난 각도의 중앙값 {scatter:.1f}°")
            print(f"{leg[0]['boot_ms']/1000:.1f}~{leg[-1]['boot_ms']/1000:.1f}초 · "
                  f"침로 {course:.1f}° · 유효 헤딩 {count}/{len(leg)} · {result}")
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(f"총 {stats['rows']}행 · 위치 확정 {stats['fix']}행 · 헤딩 표시 {stats['heading']}행 · "
          f"이동 관측 {stats['moving']}회 · 직진 {stats['legs']}구간")
    print(f"저장 대기열 누락 {stats['drops']} · 불완전한 행 {stats['damaged']} · "
          f"자세 센서 패킷 불일치 {stats['imu_mismatch']} · GPS 체크섬 오류 {stats['nmea_bad']}")
    if not stats["legs"]:
        print("직진 구간이 부족해 비교를 보류합니다.")


if __name__ == "__main__":
    main()
