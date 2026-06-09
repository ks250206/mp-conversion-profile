from __future__ import annotations

from mp_conversion_profile.models import ConversionProfile, ProfileStep, ProfileSummary


def test_profile_step_to_row_uses_explicit_step_volume_name() -> None:
    step = ProfileStep(
        step=1,
        x_charge=0.0,
        x_discharge=2.0,
        delta_x_working_ion=2.0,
        voltage_v=1.25,
        reaction="A + 2 Li -> Li2A",
        charge_entries="A:mp-1",
        discharge_entries="Li2A:mp-2",
        vol_charge_a3_per_framework=10.0,
        vol_discharge_a3_per_framework=15.0,
        step_volume_change_percent=50.0,
    )

    row = step.to_row()

    assert row["step_volume_change_percent"] == 50.0
    assert "volume_change_percent" not in row
    assert row["voltage_V"] == 1.25


def test_summary_to_dict_uses_output_keys() -> None:
    summary = ProfileSummary(
        formula="BiCl3",
        framework_formula="BiCl3",
        chemsys="Bi-Cl-Li",
        thermo_type="R2SCAN",
        n_entries=21,
        n_steps=2,
        average_voltage_v=1.7,
        min_voltage_v=0.8,
        max_voltage_v=2.6,
        max_delta_volume_percent=58.0,
        initial_volume_change_min_percent=0.0,
        initial_volume_change_max_percent=58.0,
        capacity_grav_mah_g=450.0,
        capacity_vol_ah_l=1539.0,
    )

    payload = summary.to_dict()

    assert payload["average_voltage_V"] == 1.7
    assert payload["initial_volume_change_min_percent"] == 0.0
    assert payload["initial_volume_change_max_percent"] == 58.0
    assert payload["capacity_grav_mAh_g"] == 450.0
    assert payload["capacity_vol_Ah_L"] == 1539.0


def test_conversion_profile_rows(sample_profile: ConversionProfile) -> None:
    rows = sample_profile.rows()

    assert len(rows) == 2
    assert rows[0]["reaction"] == "A + Li -> LiA"
