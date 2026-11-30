from io import BytesIO

import pandas as pd
import pytest

from src.public_data import (
    load_monthly_notifications,
    seasonal_backtest_mae,
    seasonal_naive_forecast,
)


def test_load_monthly_notifications_and_make_seasonal_reference():
    months = pd.date_range("2022-01-01", periods=36, freq="MS")
    values = list(range(10, 22)) + list(range(11, 23)) + list(range(12, 24))
    data = pd.DataFrame(
        {"periodo": months.strftime("%Y-%m"), "notificacoes": values}
    )
    csv = BytesIO(data.to_csv(index=False).encode())
    series = load_monthly_notifications(csv)

    forecast = seasonal_naive_forecast(series, horizon=2)

    assert forecast["estimativa_notificacoes"].tolist() == [12.0, 13.0]
    assert seasonal_backtest_mae(series) == 1.0


def test_rejects_missing_months():
    months = pd.date_range("2022-01-01", periods=36, freq="MS").delete(5)
    data = pd.DataFrame(
        {"periodo": months.strftime("%Y-%m"), "notificacoes": [1] * len(months)}
    )
    csv = BytesIO(data.to_csv(index=False).encode())
    with pytest.raises(ValueError, match="sem lacunas"):
        load_monthly_notifications(csv)


def test_rejects_duplicate_months():
    rows = pd.DataFrame(
        {
            "periodo": pd.date_range("2022-01-01", periods=24, freq="MS").strftime("%Y-%m"),
            "notificacoes": [1] * 24,
        }
    )
    rows = pd.concat([rows, rows.iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError, match="mais de uma linha"):
        load_monthly_notifications(BytesIO(rows.to_csv(index=False).encode()))
