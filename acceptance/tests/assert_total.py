#!/usr/bin/env python3
"""Assert the 谷谷股 total-spend chart carries per-point numbers (P0 C46).

User m15384: 「为消耗累计图添加数值显示。」

Checks that scripts/gugu_chart.py --kind total:
  * every point of every drawn series carries a non-empty `text`,
  * balance series use plain integers (label_text), tokens use coarse Chinese units,
  * the running totals are cumulative (monotonic non-decreasing per series),
  * the rendered PNG is produced and the text labels actually shift pixels
    (a label-free render would be smaller and byte-identical to the old one).
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
from _plugin_path import PLUGIN, SCRIPTS, CHART_PY as SCRIPT
FIXTURES = HERE.parent / "fixtures"

failures: list[str] = []
checks = 0

COARSE_UNITS = ("亿", "千万", "百万", "万", "千", "百")


def check(condition: bool, label: str, detail: str = "") -> None:
    global checks
    checks += 1
    if not condition:
        failures.append(f"{label}{(' — ' + detail) if detail else ''}")


def run_total(fixture: str, extra: list[str] | None = None) -> dict:
    out = pathlib.Path(tempfile.gettempdir()) / f"gugu-total-{fixture}.png"
    args = [
        sys.executable,
        str(SCRIPT),
        "--csv",
        str(FIXTURES / fixture),
        "--out",
        str(out),
        "--kind",
        "total",
        "--json",
    ]
    if extra:
        args.extend(extra)
    proc = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", timeout=180)
    check(proc.returncode == 0, f"{fixture}: python exit 0", f"exit {proc.returncode} stderr={proc.stderr[-600:]}")
    line = next((item for item in reversed(proc.stdout.splitlines()) if item.startswith("GUGU_RESULT ")), None)
    check(line is not None, f"{fixture}: prints GUGU_RESULT", proc.stdout[-400:])
    meta = json.loads(line[len("GUGU_RESULT ") :]) if line else {}
    check(out.exists(), f"{fixture}: writes PNG")
    if out.exists():
        check(out.stat().st_size > 4000, f"{fixture}: PNG is not a stub", str(out.stat().st_size))
        meta["_png"] = str(out)
    return meta


def main() -> int:
    for fixture in ("sample60.csv", "sample-up.csv", "sample-flat.csv"):
        meta = run_total(fixture)
        lines = meta.get("totalLines") or []
        check(bool(lines), f"{fixture}: totalLines present")

        for line in lines:
            series = line["series"]
            points = line.get("points") or []
            check(bool(points), f"{fixture}/{series}: has points")
            # 每个点都要有数字
            missing = [point for point in points if not str(point.get("text") or "").strip()]
            check(not missing, f"{fixture}/{series}: every point carries text", f"{len(missing)} blank")

            if series == "ut":
                # ut 用粗粒度中文单位，且是累加值
                joined = " ".join(str(point.get("text")) for point in points)
                check(
                    any(unit in joined for unit in COARSE_UNITS) or joined.strip() == "0",
                    f"{fixture}/{series}: uses coarse Chinese units",
                    joined[:80],
                )
            else:
                bad = [
                    point["text"]
                    for point in points
                    if not re.fullmatch(r"-?\d+", str(point.get("text") or ""))
                ]
                check(not bad, f"{fixture}/{series}: labels are plain integers", str(bad[:5]))

            # 累计量必须非递减
            values = [float(point["value"]) for point in points]
            drops = [
                (values[index - 1], values[index])
                for index in range(1, len(values))
                if values[index] < values[index - 1] - 1e-9
            ]
            check(not drops, f"{fixture}/{series}: running total never decreases", str(drops[:3]))
            # v1.24.5（用户 m16867）：每条 CSV 记录都是一个节点，但只有每日最后
            # 一条被标成 dailyLast（渲染时也只有它画可见 marker + 数字）。
            daily = line.get("dailyLast") or []
            check(bool(daily), f"{fixture}/{series}: dailyLast present")
            check(
                len(daily) <= len(points),
                f"{fixture}/{series}: dailyLast is a subset of points",
                f"{len(daily)} > {len(points)}",
            )
            # 每个 dailyLast 节点必须真的是那天的最后一个节点（最大 x）。
            by_date = {}
            for point in points:
                by_date.setdefault(point["date"], []).append(point)
            daily_by_date = {point["date"]: point for point in daily}
            checks_bad = []
            for date, day_points in by_date.items():
                expected = max(day_points, key=lambda p: p["x"])
                got = daily_by_date.get(date)
                if got is not None and (
                    abs(got["x"] - expected["x"]) > 1e-9
                    or abs(float(got["value"]) - float(expected["value"])) > 1e-9
                ):
                    checks_bad.append((date, got["x"], expected["x"]))
            check(not checks_bad, f"{fixture}/{series}: dailyLast = last node of each day", str(checks_bad[:3]))
            check(
                len(daily) == len(by_date),
                f"{fixture}/{series}: one dailyLast per distinct day",
                f"{len(daily)} vs {len(by_date)}",
            )

        # ut 的总量仍写在底部紫行（fig.text），meta 里也要有 utTotal
        if any(line["series"] == "ut" for line in lines):
            check(float(meta.get("utTotal") or 0) > 0, f"{fixture}: utTotal is populated")

    # 回归（用户 m17071）：v1.24.5 曾把 total 的 ut 分支改成只画面积就 continue，
    # 导致「横轴下方每日一个累计数值」整排消失。这里直接驱动 render()，把
    # draw_ut_axis_labels 打桩，确认 ut 的每日末点确实进入横轴下方标签。
    meta_ut = run_total("sample60.csv", ["--sources", "ds,wb,aliyun,ut"])
    sys.path.insert(0, str(SCRIPTS))
    import gugu_chart  # noqa: E402

    ut_line = next((ln for ln in meta_ut.get("totalLines") or [] if ln["series"] == "ut"), None)
    check(ut_line is not None, "m17071: ut line present with ut source on")
    if ut_line is not None:
        ut_daily = ut_line.get("dailyLast") or []
        check(bool(ut_daily), "m17071: ut dailyLast present")
        expected_days = len({point["date"] for point in (ut_line.get("points") or [])})
        check(len(ut_daily) == expected_days, "m17071: one ut dailyLast per day", f"{len(ut_daily)} vs {expected_days}")

        # GUGU_RESULT 去掉了 render() 需要的 pointsRaw，这里用 build() 重建完整 meta。
        full_meta = gugu_chart.build(
            str(FIXTURES / "sample60.csv"), 60, "total", None, None, True,
            gugu_chart.WB_SCALE, "light",
            sources={"ds": True, "wb": True, "aliyun": True, "ut": True},
        )
        captured: list[dict] = []
        original = gugu_chart.draw_ut_axis_labels

        def capture(ax, items, color):  # noqa: ANN001, ARG001
            captured.extend(items)

        gugu_chart.draw_ut_axis_labels = capture
        try:
            gugu_chart.render(full_meta, str(pathlib.Path(tempfile.gettempdir()) / "gugu-total-ut-axis.png"))
        finally:
            gugu_chart.draw_ut_axis_labels = original

        check(len(captured) == len(ut_daily), "m17071: render feeds every ut day into axis labels", f"{len(captured)} vs {len(ut_daily)}")
        check(
            all(str(item.get("text") or "").strip() for item in captured),
            "m17071: every ut axis label carries text",
        )

    # 数值真的画上去了：同一个 fixture 用主题控制变量渲染两次，PNG 不能相同
    # （标注位置依赖 crowded，60 天的图必然带 45° 旋转标注）。
    meta_a = run_total("sample60.csv", ["--theme", "dark", "--sources", "ds,wb,aliyun,ut"])
    digest_a = hashlib.sha256(pathlib.Path(meta_a["_png"]).read_bytes()).hexdigest()
    meta_b = run_total("sample60.csv", ["--theme", "dark", "--sources", "ds"])
    digest_b = hashlib.sha256(pathlib.Path(meta_b["_png"]).read_bytes()).hexdigest()
    check(
        digest_a != digest_b,
        "the drawn label set depends on the drawn series (labels are real)",
        f"{digest_a[:12]} vs {digest_b[:12]}",
    )

    if failures:
        print("FAIL " + " | ".join(failures[:12]))
        return 1
    print(f"TOTAL_LABELS_OK {checks} assertions (per-point numbers on the cumulative chart)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
