import pytest

from src.ubs import (
    geocode_address,
    haversine_km,
    load_cnes_ubs,
    load_ubs,
    nearest_ubs,
)


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self.payload


def test_haversine_same_point():
    assert haversine_km(-23.62, -46.55, -23.62, -46.55) == 0


def test_example_ubs_load():
    frame = load_ubs()
    assert len(frame) == 2
    assert {"name", "latitude", "longitude"} <= set(frame.columns)


def test_nearest_ubs_sorted():
    frame = load_ubs()
    nearest = nearest_ubs(frame, -23.6237, -46.5543)
    assert nearest.iloc[0]["distance_km"] <= nearest.iloc[-1]["distance_km"]


def test_load_cnes_ubs_maps_only_municipal_primary_care_units(monkeypatch):
    payload = {
        "estabelecimentos": [
            {
                "codigo_cnes": 123,
                "codigo_municipio": 354880,
                "codigo_tipo_unidade": 2,
                "descricao_esfera_administrativa": "MUNICIPAL",
                "codigo_motivo_desabilitacao_estabelecimento": None,
                "nome_fantasia": "UBS Central",
                "endereco_estabelecimento": "Rua Um",
                "numero_estabelecimento": "10",
                "bairro_estabelecimento": "Centro",
                "codigo_cep_estabelecimento": "09500-000",
                "numero_telefone_estabelecimento": "11 1234-5678",
                "latitude_estabelecimento_decimo_grau": "-23.6",
                "longitude_estabelecimento_decimo_grau": "-46.5",
                "data_atualizacao": "2025-09-03",
            },
            {
                "codigo_cnes": 456,
                "codigo_municipio": 354880,
                "codigo_tipo_unidade": 2,
                "descricao_esfera_administrativa": "PRIVADA",
                "codigo_motivo_desabilitacao_estabelecimento": None,
                "nome_fantasia": "Unidade privada",
                "endereco_estabelecimento": "Rua Dois",
            },
            {
                "codigo_cnes": 789,
                "codigo_municipio": 354880,
                "codigo_tipo_unidade": 36,
                "descricao_esfera_administrativa": "MUNICIPAL",
                "codigo_motivo_desabilitacao_estabelecimento": None,
                "nome_fantasia": "Clínica municipal",
                "endereco_estabelecimento": "Rua Três",
            },
            {
                "codigo_cnes": 987,
                "codigo_municipio": 354880,
                "codigo_tipo_unidade": 2,
                "descricao_esfera_administrativa": "MUNICIPAL",
                "codigo_motivo_desabilitacao_estabelecimento": "04",
                "nome_fantasia": "Unidade desativada",
                "endereco_estabelecimento": "Rua Quatro",
            },
        ]
    }
    request = {}

    def fake_get(url, *, params, headers, timeout):
        request["url"] = url
        request["params"] = params
        return FakeResponse(payload)

    monkeypatch.setattr("src.ubs.requests.get", fake_get)

    frame = load_cnes_ubs()

    assert len(frame) == 1
    assert frame.iloc[0]["name"] == "UBS Central"
    assert frame.iloc[0]["address"] == "Rua Um, 10 - Centro - CEP 09500-000"
    assert frame.iloc[0]["validation_status"] == "Pendente de revisão municipal"
    assert frame.iloc[0]["latitude"] == -23.6
    assert request["params"]["codigo_municipio"] == 354880
    assert request["params"]["codigo_tipo_unidade"] == 2


def test_geocode_address_appends_city_and_returns_approximate_point(monkeypatch):
    request = {}

    def fake_get(url, *, params, headers, timeout):
        request["url"] = url
        request["params"] = params
        request["headers"] = headers
        return FakeResponse([{"lat": "-23.61", "lon": "-46.57"}])

    monkeypatch.setattr("src.ubs.requests.get", fake_get)
    monkeypatch.setattr("src.ubs._LAST_NOMINATIM_REQUEST", 0.0)

    result = geocode_address("Rua Um, 10")

    assert result == (-23.61, -46.57)
    assert "São Caetano do Sul" in request["params"]["q"]
    assert request["params"]["limit"] == 1
    assert "PrevIST" in request["headers"]["User-Agent"]


def test_geocode_address_rejects_empty_address():
    with pytest.raises(ValueError, match="Informe um endereço"):
        geocode_address("  ")
