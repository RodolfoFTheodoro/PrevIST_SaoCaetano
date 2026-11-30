from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor


@dataclass
class ForecastResult:
    predictions: pd.DataFrame
    source: str
    is_demo: bool


def build_demo_forecast() -> ForecastResult:
    weeks = pd.date_range("2027-01-25", periods=8, freq="W-MON")
    base = np.array([38, 44, 52, 68, 61, 49, 42, 36], dtype=float)
    frame = pd.DataFrame(
        {
            "week": weeks,
            "rapid_tests": base,
            "condoms": base * 4.2,
            "pep": base * 0.32,
            "status": "Dados sintéticos",
        }
    )
    return ForecastResult(frame, "Dados sintéticos demonstrativos", True)


def train_aggregate_forecast(frame: pd.DataFrame) -> RandomForestRegressor:
    required = {"week_number", "year", "rapid_tests"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"Base preditiva incompleta. Campos ausentes: {sorted(missing)}")
    X = frame[["week_number", "year"]].copy()
    y = frame["rapid_tests"].astype(float)
    model = RandomForestRegressor(n_estimators=200, random_state=42)
    model.fit(X, y)
    return model
