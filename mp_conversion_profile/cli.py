from __future__ import annotations

import argparse
from pathlib import Path

from mp_api.client import MPRester

from .models import CalculationRequest
from .mp import fetch_entries
from .output import (
    print_report,
    save_csv,
    save_json,
    save_voltage_plot,
    save_volume_plot,
)
from .profile import build_profile, get_elements


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Materials Project entriesからconversion電位プロファイルと体積変化を計算するCLI"
    )
    p.add_argument("formula", nargs="?", default="BiCl3", help="開始組成。例: BiCl3")
    p.add_argument("--working-ion", default="Li", help="作動イオン。通常は Li")
    p.add_argument(
        "--thermo-type",
        default="R2SCAN",
        choices=["R2SCAN", "GGA_GGA+U_R2SCAN", "GGA_GGA+U"],
        help="Materials Project thermo_type",
    )
    p.add_argument(
        "--strict-stable-start",
        action="store_true",
        help="開始組成がhull上で安定でない場合に停止する。指定しない場合はallow_unstable=True。",
    )
    p.add_argument(
        "--api-key", default=None, help="MP API key。未指定ならMP_API_KEYを使用。"
    )
    p.add_argument("--csv", type=Path, help="stepごとの結果をCSV保存")
    p.add_argument("--json", type=Path, help="結果をJSON保存")
    p.add_argument(
        "--plot", type=Path, help="電位プロファイルをPNG保存。matplotlibが必要。"
    )
    p.add_argument(
        "--volume-plot",
        type=Path,
        help="固相体積膨張率プロファイルをPNG保存。matplotlibが必要。",
    )
    return p.parse_args()


def request_from_args(args: argparse.Namespace) -> CalculationRequest:
    return CalculationRequest(
        formula=args.formula,
        working_ion=args.working_ion,
        thermo_type=args.thermo_type,
        strict_stable_start=args.strict_stable_start,
        api_key=args.api_key,
    )


def main() -> None:
    args = parse_args()
    request = request_from_args(args)
    elements = get_elements(request.formula, request.working_ion)
    chemsys = "-".join(elements)

    with MPRester(request.api_key) as mpr:
        entries = fetch_entries(mpr, elements, request.thermo_type)

    if not entries:
        raise SystemExit(
            f"No entries found for {chemsys} with thermo_type={request.thermo_type}"
        )

    profile = build_profile(request, entries)
    print_report(profile)

    if args.csv:
        save_csv(args.csv, profile)
        print(f"CSV written : {args.csv}")

    if args.json:
        save_json(args.json, profile)
        print(f"JSON written: {args.json}")

    if args.plot:
        save_voltage_plot(args.plot, profile.steps, request.working_ion)
        print(f"Plot written: {args.plot}")

    if args.volume_plot:
        save_volume_plot(args.volume_plot, profile.steps, request.working_ion)
        print(f"Volume plot written: {args.volume_plot}")

