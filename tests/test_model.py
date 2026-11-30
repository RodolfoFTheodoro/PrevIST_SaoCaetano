import pandas as pd

from src.model import build_demo_forecast, train_aggregate_forecast


def test_demo_forecast_is_explicitly_not_real():
    result = build_demo_forecast()
    assert result.is_demo
    assert "sint" in result.source.lower()
    assert len(result.predictions) == 8


def test_train_forecast_accepts_aggregate_input():
    frame = pd.DataFrame({
        "year": [2024, 2024, 2025, 2025],
        "week_number": [1, 2, 1, 2],
        "rapid_tests": [10, 12, 14, 16],
    })
    model = train_aggregate_forecast(frame)
    assert hasattr(model, "predict")
