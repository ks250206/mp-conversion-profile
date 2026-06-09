from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from pymatgen.core import Element

from .models import ConversionProfile, ProfileStep

STEP_FIELDNAMES = [
    "step",
    "x_charge",
    "x_discharge",
    "delta_x_working_ion",
    "voltage_V",
    "reaction",
    "charge_entries",
    "discharge_entries",
    "vol_charge_A3_per_framework",
    "vol_discharge_A3_per_framework",
    "step_volume_change_percent",
]

AXIS_LABEL_FONT_SIZE = 14
TICK_LABEL_FONT_SIZE = 12
TICK_LENGTH = 5
TICK_WIDTH = 1


def working_ion_reference_label(working_ion: str) -> str:
    element = Element(working_ion)
    positive_states = [
        int(state)
        for state in element.common_oxidation_states
        if float(state).is_integer() and state > 0
    ]
    charge = positive_states[0] if positive_states else 1
    charge_suffix = "+" if charge == 1 else f"{charge}+"
    return f"{working_ion}/{working_ion}{charge_suffix}"


def save_csv(path: Path, profile: ConversionProfile) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=STEP_FIELDNAMES)
        writer.writeheader()
        writer.writerows(profile.rows())


def save_json(path: Path, profile: ConversionProfile) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"summary": profile.summary.to_dict(), "steps": profile.rows()}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def save_voltage_plot(
    path: Path, steps: tuple[ProfileStep, ...], working_ion: str
) -> None:
    import matplotlib.pyplot as plt

    path.parent.mkdir(parents=True, exist_ok=True)

    xs: list[float] = []
    ys: list[float] = []

    for step in steps:
        x0 = step.x_charge
        x1 = step.x_discharge
        voltage = step.voltage_v

        if not xs:
            xs.extend([x0, x1])
            ys.extend([voltage, voltage])
        else:
            xs.extend([x0, x0, x1])
            ys.extend([ys[-1], voltage, voltage])

    fig, ax = plt.subplots()
    ax.plot(xs, ys, marker="o")
    ax.set_xlabel(f"x in {working_ion}_x framework")
    ax.set_ylabel(f"Voltage vs {working_ion_reference_label(working_ion)} / V")
    style_plot_axes(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def save_volume_plot(
    path: Path, steps: tuple[ProfileStep, ...], working_ion: str
) -> None:
    import matplotlib.pyplot as plt

    path.parent.mkdir(parents=True, exist_ok=True)

    xs: list[float] = []
    volumes: list[float] = []

    for step in steps:
        points = [
            (step.x_charge, step.vol_charge_a3_per_framework),
            (step.x_discharge, step.vol_discharge_a3_per_framework),
        ]

        for x, volume in points:
            if xs and abs(xs[-1] - x) < 1e-12:
                xs[-1] = x
                volumes[-1] = volume
            else:
                xs.append(x)
                volumes.append(volume)

    if not volumes or abs(volumes[0]) < 1e-12:
        raise ValueError("Cannot plot volume expansion because the initial volume is zero.")

    v0 = volumes[0]
    expansions = [100.0 * (volume / v0 - 1.0) for volume in volumes]

    fig, ax = plt.subplots()
    ax.plot(xs, expansions, marker="o")
    ax.axhline(0.0, color="0.5", linewidth=0.8)
    ax.set_xlabel(f"x in {working_ion}_x framework")
    ax.set_ylabel("Solid volume expansion from initial state / %")
    style_plot_axes(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def style_plot_axes(ax: Any) -> None:
    ax.xaxis.label.set_size(AXIS_LABEL_FONT_SIZE)
    ax.yaxis.label.set_size(AXIS_LABEL_FONT_SIZE)
    ax.tick_params(
        axis="both",
        which="both",
        direction="in",
        labelsize=TICK_LABEL_FONT_SIZE,
        length=TICK_LENGTH,
        width=TICK_WIDTH,
    )


def print_report(profile: ConversionProfile) -> None:
    summary = profile.summary

    print(f"formula      : {summary.formula}")
    print(f"chemsys      : {summary.chemsys}")
    print(f"thermo_type  : {summary.thermo_type}")
    print(f"entries      : {summary.n_entries}")
    print(f"steps        : {summary.n_steps}")
    print(f"avg voltage  : {summary.average_voltage_v:.4f} V")
    print(f"voltage range: {summary.min_voltage_v:.4f} - {summary.max_voltage_v:.4f} V")
    print(
        "initial ΔVsolid range: "
        f"{format_percent(summary.initial_volume_change_min_percent)} - "
        f"{format_percent(summary.initial_volume_change_max_percent)}"
    )
    print(f"path max/min ΔVsolid: {summary.max_delta_volume_percent:.2f} %")
    print()
    print(
        "Note: charge -> discharge は作動イオン挿入方向。"
        "体積は作動イオン金属を除く固相体積です。"
    )
    print("      step ΔVsolid は各step内の始状態から終状態への体積変化率です。")
    print()

    for step in profile.steps:
        print(
            f"[{step.step}] "
            f"x={step.x_charge:.4f}->{step.x_discharge:.4f}, "
            f"V={step.voltage_v:.4f} V, "
            f"step ΔVsolid={format_percent(step.step_volume_change_percent)}"
        )
        print(f"    {step.reaction}")
        print(f"    charge   : {step.charge_entries}")
        print(f"    discharge: {step.discharge_entries}")
        print()


def format_percent(value: float | None) -> str:
    if value is None:
        return "nan"
    return f"{value:+.2f}%"
