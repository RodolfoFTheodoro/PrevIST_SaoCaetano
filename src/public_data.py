from io import BytesIO

import pandas as pd


def load_monthly_notifications(file: BytesIO) -> pd.Series:
    frame = pd.read_csv(file, encoding="utf-8-sig")
    required = {"periodo", "notificacoes"}
    missing = required - {str(column).strip().lower() for column in frame.columns}
    if missing:
        raise ValueError(
            "O arquivo deve conter as colunas 'periodo' e 'notificacoes', "
            "com período no formato AAAA-MM."
        )

    frame.columns = [str(column).strip().lower() for column in frame.columns]
    try:
        periods = pd.to_datetime(frame["periodo"], format="%Y-%m", errors="raise")
        counts = pd.to_numeric(frame["notificacoes"], errors="raise")
    except (ValueError, TypeError) as error:
        raise ValueError(
            "Não foi possível ler os períodos ou as notificações. "
            "Use período AAAA-MM e contagens numéricas."
        ) from error

    if periods.isna().any() or counts.isna().any() or (counts < 0).any():
        raise ValueError("O arquivo contém período ou contagem inválida.")

    series = pd.Series(counts.to_numpy(), index=periods.dt.to_period("M"), name="notificacoes")
    if series.index.has_duplicates:
        raise ValueError("Há mais de uma linha para o mesmo mês. Consolide os valores antes.")

    series = series.sort_index()
    expected = pd.period_range(series.index.min(), series.index.max(), freq="M")
    if not series.index.equals(expected):
        raise ValueError("A série precisa conter todos os meses, sem lacunas.")
    if len(series) < 24:
        raise ValueError("São necessários pelo menos 24 meses para a previsão sazonal exploratória.")
    return series


def seasonal_naive_forecast(series: pd.Series, horizon: int = 6) -> pd.DataFrame:
    if horizon < 1 or horizon > 12:
        raise ValueError("O horizonte deve ser de 1 a 12 meses.")
    if len(series) < 24:
        raise ValueError("São necessários pelo menos 24 meses para a previsão sazonal exploratória.")

    last_period = series.index.max()
    forecast_periods = pd.period_range(last_period + 1, periods=horizon, freq="M")
    predictions = []
    for period in forecast_periods:
        reference_period = period - 12
        if reference_period not in series.index:
            raise ValueError("Não há histórico suficiente para comparar o mesmo mês do ano anterior.")
        predictions.append(float(series.loc[reference_period]))

    return pd.DataFrame(
        {
            "periodo": forecast_periods.to_timestamp(),
            "estimativa_notificacoes": predictions,
            "metodo": "Referência sazonal: mesmo mês do ano anterior",
        }
    )


def seasonal_backtest_mae(series: pd.Series) -> float | None:
    if len(series) < 36:
        return None
    observed = series.iloc[-12:].to_numpy(dtype=float)
    reference = series.iloc[-24:-12].to_numpy(dtype=float)
    return float(abs(observed - reference).mean())
