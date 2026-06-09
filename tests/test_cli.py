from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from mp_conversion_profile import cli
from mp_conversion_profile.models import CalculationRequest, ConversionProfile


def test_parse_args_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.argv", ["mp-conversion-profile"])

    args = cli.parse_args()
    request = cli.request_from_args(args)

    assert request == CalculationRequest(
        formula="BiCl3",
        working_ion="Li",
        thermo_type="R2SCAN",
        strict_stable_start=False,
        api_key=None,
    )


def test_parse_args_with_outputs(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "sys.argv",
        [
            "mp-conversion-profile",
            "FeF3",
            "--working-ion",
            "Na",
            "--thermo-type",
            "GGA_GGA+U",
            "--strict-stable-start",
            "--api-key",
            "key",
            "--csv",
            "out/profile.csv",
            "--json",
            "out/profile.json",
            "--plot",
            "out/profile.png",
            "--volume-plot",
            "out/volume.png",
        ],
    )

    args = cli.parse_args()
    request = cli.request_from_args(args)

    assert request.formula == "FeF3"
    assert request.working_ion == "Na"
    assert request.thermo_type == "GGA_GGA+U"
    assert request.strict_stable_start is True
    assert request.api_key == "key"
    assert args.csv == Path("out/profile.csv")
    assert args.volume_plot == Path("out/volume.png")


def test_main_exits_when_no_entries(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeMPRester:
        def __init__(self, api_key: str | None) -> None:
            self.api_key = api_key

        def __enter__(self) -> "FakeMPRester":
            return self

        def __exit__(self, *args: object) -> None:
            return None

    monkeypatch.setattr("sys.argv", ["mp-conversion-profile", "BiCl3"])
    monkeypatch.setattr(cli, "MPRester", FakeMPRester)
    monkeypatch.setattr(cli, "fetch_entries", lambda *args, **kwargs: [])

    with pytest.raises(SystemExit, match="No entries found for Bi-Cl-Li"):
        cli.main()


def test_main_writes_requested_outputs(
    monkeypatch: pytest.MonkeyPatch, tmp_path, sample_profile: ConversionProfile
) -> None:
    class FakeMPRester:
        def __init__(self, api_key: str | None) -> None:
            self.api_key = api_key

        def __enter__(self) -> "FakeMPRester":
            return self

        def __exit__(self, *args: object) -> None:
            return None

    calls: list[tuple[str, object]] = []

    monkeypatch.setattr(
        "sys.argv",
        [
            "mp-conversion-profile",
            "BiCl3",
            "--csv",
            str(tmp_path / "profile.csv"),
            "--json",
            str(tmp_path / "profile.json"),
            "--plot",
            str(tmp_path / "profile.png"),
            "--volume-plot",
            str(tmp_path / "volume.png"),
        ],
    )
    monkeypatch.setattr(cli, "MPRester", FakeMPRester)
    monkeypatch.setattr(cli, "fetch_entries", lambda *args, **kwargs: ["entry"])
    monkeypatch.setattr(cli, "build_profile", lambda *args, **kwargs: sample_profile)
    monkeypatch.setattr(cli, "print_report", lambda profile: calls.append(("report", profile)))
    monkeypatch.setattr(
        cli, "save_csv", lambda path, profile: calls.append(("csv", path))
    )
    monkeypatch.setattr(
        cli, "save_json", lambda path, profile: calls.append(("json", path))
    )
    monkeypatch.setattr(
        cli, "save_voltage_plot", lambda path, steps, ion: calls.append(("plot", ion))
    )
    monkeypatch.setattr(
        cli,
        "save_volume_plot",
        lambda path, steps, ion: calls.append(("volume_plot", ion)),
    )

    cli.main()

    assert calls == [
        ("report", sample_profile),
        ("csv", tmp_path / "profile.csv"),
        ("json", tmp_path / "profile.json"),
        ("plot", "Li"),
        ("volume_plot", "Li"),
    ]
