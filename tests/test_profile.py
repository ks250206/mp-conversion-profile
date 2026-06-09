from __future__ import annotations

from types import SimpleNamespace

import pytest

from mp_conversion_profile.models import CalculationRequest, ConversionProfile, ProfileStep
from mp_conversion_profile import profile as profile_module
from mp_conversion_profile.profile import (
    entries_label,
    entry_label,
    get_elements,
    initial_volume_change_range,
    pct_change,
    steps_from_electrode,
    volume_points_from_steps,
)


def test_get_elements_adds_working_ion_and_sorts() -> None:
    assert get_elements("BiCl3", "Li") == ["Bi", "Cl", "Li"]
    assert get_elements("LiFePO4", "Li") == ["Fe", "Li", "O", "P"]


def test_pct_change_handles_zero_and_regular_values() -> None:
    assert pct_change(100.0, 125.0) == 25.0
    assert pct_change(0.0, 125.0) is None


def test_volume_points_and_initial_range(sample_steps: tuple[ProfileStep, ...]) -> None:
    assert volume_points_from_steps(sample_steps) == [
        (0.0, 100.0),
        (1.0, 120.0),
        (2.0, 90.0),
    ]
    assert initial_volume_change_range(sample_steps) == pytest.approx((-10.0, 20.0))


def test_initial_range_returns_none_for_missing_or_zero_volume() -> None:
    assert initial_volume_change_range(()) == (None, None)
    step = ProfileStep(
        step=1,
        x_charge=0.0,
        x_discharge=1.0,
        delta_x_working_ion=1.0,
        voltage_v=1.0,
        reaction="A -> B",
        charge_entries="A:mp-1",
        discharge_entries="B:mp-2",
        vol_charge_a3_per_framework=0.0,
        vol_discharge_a3_per_framework=1.0,
        step_volume_change_percent=None,
    )
    assert initial_volume_change_range((step,)) == (None, None)


def test_entry_labels_skip_working_ion_and_deduplicate() -> None:
    entry_a = SimpleNamespace(
        reduced_formula="BiCl3", entry_id="mp-1", data={"thermo_type": "R2SCAN"}
    )
    entry_li = SimpleNamespace(reduced_formula="Li", entry_id="mp-2", data={})

    assert entry_label(entry_a) == "BiCl3:mp-1, R2SCAN"
    assert entries_label([entry_a, entry_li, entry_a], "Li") == "BiCl3:mp-1, R2SCAN"


def test_steps_from_electrode_maps_voltage_pairs() -> None:
    pair = SimpleNamespace(
        x_charge=0.0,
        x_discharge=3.0,
        voltage=2.5,
        rxn="A + 3 Li -> Li3A",
        entries_charge=[
            SimpleNamespace(reduced_formula="A", entry_id="mp-1", data={}),
            SimpleNamespace(reduced_formula="Li", entry_id="mp-li", data={}),
        ],
        entries_discharge=[
            SimpleNamespace(reduced_formula="Li3A", entry_id="mp-2", data={}),
        ],
        vol_charge=10.0,
        vol_discharge=15.0,
    )
    electrode = SimpleNamespace(voltage_pairs=[pair])

    steps = steps_from_electrode(electrode, "Li")

    assert len(steps) == 1
    assert steps[0].delta_x_working_ion == 3.0
    assert steps[0].step_volume_change_percent == 50.0
    assert steps[0].charge_entries == "A:mp-1"
    assert steps[0].discharge_entries == "Li3A:mp-2"


def test_build_profile_uses_pymatgen_objects(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakePhaseDiagram:
        def __init__(self, entries: list[object]) -> None:
            self.entries = entries

    fake_pair = SimpleNamespace(
        x_charge=0.0,
        x_discharge=1.0,
        voltage=2.0,
        rxn="A + Li -> LiA",
        entries_charge=[SimpleNamespace(reduced_formula="A", entry_id="mp-1", data={})],
        entries_discharge=[
            SimpleNamespace(reduced_formula="LiA", entry_id="mp-2", data={})
        ],
        vol_charge=100.0,
        vol_discharge=150.0,
    )
    fake_electrode = SimpleNamespace(
        voltage_pairs=[fake_pair],
        framework_formula="A",
        num_steps=1,
        min_voltage=2.0,
        max_voltage=2.0,
        max_delta_volume=0.5,
        get_average_voltage=lambda: 2.0,
        get_capacity_grav=lambda: 10.0,
        get_capacity_vol=lambda: 20.0,
    )
    captured: dict[str, object] = {}

    def fake_from_composition_and_pd(*args: object, **kwargs: object) -> object:
        captured["args"] = args
        captured["kwargs"] = kwargs
        return fake_electrode

    monkeypatch.setattr(profile_module, "PhaseDiagram", FakePhaseDiagram)
    monkeypatch.setattr(
        profile_module.ConversionElectrode,
        "from_composition_and_pd",
        fake_from_composition_and_pd,
    )

    request = CalculationRequest(
        formula="A",
        working_ion="Li",
        thermo_type="R2SCAN",
        strict_stable_start=True,
        api_key=None,
    )
    result = profile_module.build_profile(request, [object(), object()])

    assert isinstance(result, ConversionProfile)
    assert captured["kwargs"] == {
        "working_ion_symbol": "Li",
        "allow_unstable": False,
    }
    assert result.summary.initial_volume_change_min_percent == 0.0
    assert result.summary.initial_volume_change_max_percent == 50.0
    assert result.summary.n_entries == 2


def test_build_profile_raises_when_no_profile(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(profile_module, "PhaseDiagram", lambda entries: object())
    monkeypatch.setattr(
        profile_module.ConversionElectrode,
        "from_composition_and_pd",
        lambda *args, **kwargs: None,
    )
    request = CalculationRequest(
        formula="Li",
        working_ion="Li",
        thermo_type="R2SCAN",
        strict_stable_start=False,
        api_key=None,
    )

    with pytest.raises(SystemExit, match="No conversion profile"):
        profile_module.build_profile(request, [object()])
