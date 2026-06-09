from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class CalculationRequest:
    formula: str
    working_ion: str
    thermo_type: str
    strict_stable_start: bool
    api_key: str | None


@dataclass(frozen=True, slots=True)
class ProfileStep:
    step: int
    x_charge: float
    x_discharge: float
    delta_x_working_ion: float
    voltage_v: float
    reaction: str
    charge_entries: str
    discharge_entries: str
    vol_charge_a3_per_framework: float
    vol_discharge_a3_per_framework: float
    step_volume_change_percent: float | None

    def to_row(self) -> dict[str, Any]:
        return {
            "step": self.step,
            "x_charge": self.x_charge,
            "x_discharge": self.x_discharge,
            "delta_x_working_ion": self.delta_x_working_ion,
            "voltage_V": self.voltage_v,
            "reaction": self.reaction,
            "charge_entries": self.charge_entries,
            "discharge_entries": self.discharge_entries,
            "vol_charge_A3_per_framework": self.vol_charge_a3_per_framework,
            "vol_discharge_A3_per_framework": self.vol_discharge_a3_per_framework,
            "step_volume_change_percent": self.step_volume_change_percent,
        }


@dataclass(frozen=True, slots=True)
class ProfileSummary:
    formula: str
    framework_formula: str
    chemsys: str
    thermo_type: str
    n_entries: int
    n_steps: int
    average_voltage_v: float
    min_voltage_v: float
    max_voltage_v: float
    max_delta_volume_percent: float
    initial_volume_change_min_percent: float | None
    initial_volume_change_max_percent: float | None
    capacity_grav_mah_g: float
    capacity_vol_ah_l: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "formula": self.formula,
            "framework_formula": self.framework_formula,
            "chemsys": self.chemsys,
            "thermo_type": self.thermo_type,
            "n_entries": self.n_entries,
            "n_steps": self.n_steps,
            "average_voltage_V": self.average_voltage_v,
            "min_voltage_V": self.min_voltage_v,
            "max_voltage_V": self.max_voltage_v,
            "max_delta_volume_percent": self.max_delta_volume_percent,
            "initial_volume_change_min_percent": self.initial_volume_change_min_percent,
            "initial_volume_change_max_percent": self.initial_volume_change_max_percent,
            "capacity_grav_mAh_g": self.capacity_grav_mah_g,
            "capacity_vol_Ah_L": self.capacity_vol_ah_l,
        }


@dataclass(frozen=True, slots=True)
class ConversionProfile:
    summary: ProfileSummary
    steps: tuple[ProfileStep, ...]

    def rows(self) -> list[dict[str, Any]]:
        return [step.to_row() for step in self.steps]
