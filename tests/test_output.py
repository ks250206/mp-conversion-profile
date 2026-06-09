from __future__ import annotations

import csv
import json

import pytest

from mp_conversion_profile.models import ConversionProfile, ProfileStep
from mp_conversion_profile.output import (
    AXIS_LABEL_FONT_SIZE,
    TICK_LABEL_FONT_SIZE,
    format_percent,
    print_report,
    save_csv,
    save_json,
    save_voltage_plot,
    save_volume_plot,
    style_plot_axes,
    working_ion_reference_label,
)


def test_working_ion_reference_label() -> None:
    assert working_ion_reference_label("Li") == "Li/Li+"
    assert working_ion_reference_label("Mg") == "Mg/Mg2+"
    assert working_ion_reference_label("Al") == "Al/Al3+"


def test_save_csv_and_json(tmp_path, sample_profile: ConversionProfile) -> None:
    csv_path = tmp_path / "nested" / "profile.csv"
    json_path = tmp_path / "nested" / "profile.json"

    save_csv(csv_path, sample_profile)
    save_json(json_path, sample_profile)

    with csv_path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    payload = json.loads(json_path.read_text(encoding="utf-8"))

    assert rows[0]["step_volume_change_percent"] == "20.0"
    assert "volume_change_percent" not in rows[0]
    assert payload["summary"]["initial_volume_change_max_percent"] == 20.0
    assert payload["steps"][1]["step_volume_change_percent"] == -25.0


def test_save_plots_create_files(tmp_path, sample_steps: tuple[ProfileStep, ...]) -> None:
    voltage_path = tmp_path / "voltage.png"
    volume_path = tmp_path / "volume.png"

    save_voltage_plot(voltage_path, sample_steps, "Mg")
    save_volume_plot(volume_path, sample_steps, "Li")

    assert voltage_path.stat().st_size > 0
    assert volume_path.stat().st_size > 0


def test_style_plot_axes_uses_large_labels_and_inward_ticks() -> None:
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots()
    try:
        style_plot_axes(ax)

        assert ax.xaxis.label.get_size() == AXIS_LABEL_FONT_SIZE
        assert ax.yaxis.label.get_size() == AXIS_LABEL_FONT_SIZE
        assert ax.xaxis.get_ticklabels()[0].get_size() == TICK_LABEL_FONT_SIZE
        assert ax.yaxis.get_ticklabels()[0].get_size() == TICK_LABEL_FONT_SIZE
        assert ax.xaxis.majorTicks[0]._tickdir == "in"
        assert ax.yaxis.majorTicks[0]._tickdir == "in"
    finally:
        plt.close(fig)


def test_save_volume_plot_rejects_zero_initial_volume(tmp_path) -> None:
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

    with pytest.raises(ValueError, match="initial volume is zero"):
        save_volume_plot(tmp_path / "volume.png", (step,), "Li")


def test_print_report_and_format_percent(
    capsys: pytest.CaptureFixture[str], sample_profile: ConversionProfile
) -> None:
    assert format_percent(None) == "nan"
    assert format_percent(-1.234) == "-1.23%"

    print_report(sample_profile)

    output = capsys.readouterr().out
    assert "initial ΔVsolid range: -10.00% - +20.00%" in output
    assert "step ΔVsolid=+20.00%" in output
    assert "作動イオン挿入方向" in output
