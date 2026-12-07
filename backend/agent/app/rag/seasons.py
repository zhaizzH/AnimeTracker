
from __future__ import annotations

SEASON_QUARTERS: dict[str, int] = {"winter": 1, "spring": 2, "summer": 3, "autumn": 4}

def season_month_range(season: str) -> tuple[int, int]:
    quarter = SEASON_QUARTERS[season]
    return (quarter - 1) * 3 + 1, quarter * 3
