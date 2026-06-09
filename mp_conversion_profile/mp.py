from __future__ import annotations

from typing import Any

from mp_api.client import MPRester


def fetch_entries(mpr: MPRester, elements: list[str], thermo_type: str) -> Any:
    criteria = {"thermo_types": [thermo_type]}

    # mp-api / pymatgen のバージョン差を吸収する
    if hasattr(mpr, "get_entries_in_chemsys"):
        try:
            return mpr.get_entries_in_chemsys(
                elements=elements,
                additional_criteria=criteria,
            )
        except TypeError:
            return mpr.get_entries_in_chemsys(
                elements,
                additional_criteria=criteria,
            )

    chemsys = "-".join(elements)
    return mpr.get_entries(
        chemsys,
        additional_criteria=criteria,
    )

