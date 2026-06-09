from __future__ import annotations

from mp_conversion_profile.mp import fetch_entries


class KeywordMPRester:
    def __init__(self) -> None:
        self.calls: list[tuple[tuple[object, ...], dict[str, object]]] = []

    def get_entries_in_chemsys(self, *args: object, **kwargs: object) -> list[str]:
        self.calls.append((args, kwargs))
        return ["keyword"]


class PositionalMPRester:
    def __init__(self) -> None:
        self.calls: list[tuple[tuple[object, ...], dict[str, object]]] = []

    def get_entries_in_chemsys(self, *args: object, **kwargs: object) -> list[str]:
        self.calls.append((args, kwargs))
        if "elements" in kwargs:
            raise TypeError("old signature")
        return ["positional"]


class LegacyMPRester:
    def __init__(self) -> None:
        self.calls: list[tuple[tuple[object, ...], dict[str, object]]] = []

    def get_entries(self, *args: object, **kwargs: object) -> list[str]:
        self.calls.append((args, kwargs))
        return ["legacy"]


def test_fetch_entries_uses_keyword_chemsys_api() -> None:
    mpr = KeywordMPRester()

    assert fetch_entries(mpr, ["Bi", "Cl", "Li"], "R2SCAN") == ["keyword"]
    assert mpr.calls == [
        (
            (),
            {
                "elements": ["Bi", "Cl", "Li"],
                "additional_criteria": {"thermo_types": ["R2SCAN"]},
            },
        )
    ]


def test_fetch_entries_falls_back_to_positional_chemsys_api() -> None:
    mpr = PositionalMPRester()

    assert fetch_entries(mpr, ["Bi", "Cl", "Li"], "R2SCAN") == ["positional"]
    assert mpr.calls[-1] == (
        (["Bi", "Cl", "Li"],),
        {"additional_criteria": {"thermo_types": ["R2SCAN"]}},
    )


def test_fetch_entries_uses_legacy_get_entries() -> None:
    mpr = LegacyMPRester()

    assert fetch_entries(mpr, ["Bi", "Cl", "Li"], "R2SCAN") == ["legacy"]
    assert mpr.calls == [
        (
            ("Bi-Cl-Li",),
            {"additional_criteria": {"thermo_types": ["R2SCAN"]}},
        )
    ]
