from __future__ import annotations

import pytest

from mp_conversion_profile.models import ConversionProfile, ProfileStep, ProfileSummary


@pytest.fixture
def sample_steps() -> tuple[ProfileStep, ...]:
    return (
        ProfileStep(
            step=1,
            x_charge=0.0,
            x_discharge=1.0,
            delta_x_working_ion=1.0,
            voltage_v=2.5,
            reaction="A + Li -> LiA",
            charge_entries="A:mp-1, R2SCAN",
            discharge_entries="LiA:mp-2, R2SCAN",
            vol_charge_a3_per_framework=100.0,
            vol_discharge_a3_per_framework=120.0,
            step_volume_change_percent=20.0,
        ),
        ProfileStep(
            step=2,
            x_charge=1.0,
            x_discharge=2.0,
            delta_x_working_ion=1.0,
            voltage_v=1.5,
            reaction="LiA + Li -> Li2A",
            charge_entries="LiA:mp-2, R2SCAN",
            discharge_entries="Li2A:mp-3, R2SCAN",
            vol_charge_a3_per_framework=120.0,
            vol_discharge_a3_per_framework=90.0,
            step_volume_change_percent=-25.0,
        ),
    )


@pytest.fixture
def sample_profile(sample_steps: tuple[ProfileStep, ...]) -> ConversionProfile:
    return ConversionProfile(
        summary=ProfileSummary(
            formula="A",
            framework_formula="A",
            chemsys="A-Li",
            thermo_type="R2SCAN",
            n_entries=3,
            n_steps=2,
            average_voltage_v=2.0,
            min_voltage_v=1.5,
            max_voltage_v=2.5,
            max_delta_volume_percent=33.33333333333333,
            initial_volume_change_min_percent=-10.0,
            initial_volume_change_max_percent=20.0,
            capacity_grav_mah_g=100.0,
            capacity_vol_ah_l=200.0,
        ),
        steps=sample_steps,
    )
