from __future__ import annotations

from typing import Any

from pymatgen.analysis.phase_diagram import PhaseDiagram
from pymatgen.apps.battery.conversion_battery import ConversionElectrode
from pymatgen.core import Composition

from .models import CalculationRequest, ConversionProfile, ProfileStep, ProfileSummary


def get_elements(formula: str, working_ion: str) -> list[str]:
    elems = {el.symbol for el in Composition(formula).elements}
    elems.add(working_ion)
    return sorted(elems)


def pct_change(v0: float, v1: float) -> float | None:
    if abs(v0) < 1e-12:
        return None
    return 100.0 * (v1 / v0 - 1.0)


def volume_points_from_steps(steps: tuple[ProfileStep, ...]) -> list[tuple[float, float]]:
    points: list[tuple[float, float]] = []

    for step in steps:
        for x, volume in (
            (step.x_charge, step.vol_charge_a3_per_framework),
            (step.x_discharge, step.vol_discharge_a3_per_framework),
        ):
            if points and abs(points[-1][0] - x) < 1e-12:
                points[-1] = (x, volume)
            else:
                points.append((x, volume))

    return points


def initial_volume_change_range(
    steps: tuple[ProfileStep, ...],
) -> tuple[float | None, float | None]:
    points = volume_points_from_steps(steps)
    if not points or abs(points[0][1]) < 1e-12:
        return None, None

    initial_volume = points[0][1]
    changes = [100.0 * (volume / initial_volume - 1.0) for _, volume in points]
    return min(changes), max(changes)


def entry_label(entry: Any) -> str:
    thermo_type = entry.data.get("thermo_type", "")
    if thermo_type:
        thermo_type = f", {thermo_type}"
    return f"{entry.reduced_formula}:{entry.entry_id}{thermo_type}"


def entries_label(entries: Any, working_ion: str) -> str:
    labels: list[str] = []
    seen: set[str] = set()

    for entry in entries:
        if entry.reduced_formula == working_ion:
            continue
        label = entry_label(entry)
        if label not in seen:
            labels.append(label)
            seen.add(label)

    return " | ".join(labels)


def steps_from_electrode(
    electrode: ConversionElectrode, working_ion: str
) -> tuple[ProfileStep, ...]:
    steps: list[ProfileStep] = []

    for i, pair in enumerate(electrode.voltage_pairs, start=1):
        steps.append(
            ProfileStep(
                step=i,
                x_charge=pair.x_charge,
                x_discharge=pair.x_discharge,
                delta_x_working_ion=pair.x_discharge - pair.x_charge,
                voltage_v=pair.voltage,
                reaction=str(pair.rxn),
                charge_entries=entries_label(pair.entries_charge, working_ion),
                discharge_entries=entries_label(pair.entries_discharge, working_ion),
                vol_charge_a3_per_framework=pair.vol_charge,
                vol_discharge_a3_per_framework=pair.vol_discharge,
                step_volume_change_percent=pct_change(
                    pair.vol_charge, pair.vol_discharge
                ),
            )
        )

    return tuple(steps)


def build_profile(request: CalculationRequest, entries: Any) -> ConversionProfile:
    comp = Composition(request.formula)
    elements = get_elements(request.formula, request.working_ion)
    chemsys = "-".join(elements)
    phase_diagram = PhaseDiagram(entries)

    electrode = ConversionElectrode.from_composition_and_pd(
        comp,
        phase_diagram,
        working_ion_symbol=request.working_ion,
        allow_unstable=not request.strict_stable_start,
    )

    if electrode is None:
        raise SystemExit("No conversion profile was generated.")

    steps = steps_from_electrode(electrode, request.working_ion)
    initial_volume_change_min, initial_volume_change_max = initial_volume_change_range(
        steps
    )

    summary = ProfileSummary(
        formula=comp.reduced_formula,
        framework_formula=electrode.framework_formula,
        chemsys=chemsys,
        thermo_type=request.thermo_type,
        n_entries=len(entries),
        n_steps=electrode.num_steps,
        average_voltage_v=electrode.get_average_voltage(),
        min_voltage_v=electrode.min_voltage,
        max_voltage_v=electrode.max_voltage,
        max_delta_volume_percent=100.0 * electrode.max_delta_volume,
        initial_volume_change_min_percent=initial_volume_change_min,
        initial_volume_change_max_percent=initial_volume_change_max,
        capacity_grav_mah_g=electrode.get_capacity_grav(),
        capacity_vol_ah_l=electrode.get_capacity_vol(),
    )

    return ConversionProfile(
        summary=summary,
        steps=steps,
    )
