from pathlib import Path
from threading import Lock
from time import monotonic, sleep

import pandas as pd
import requests


EXAMPLE_PATH = Path(__file__).resolve().parents[1] / "data" / "ubs_saocaetano_example.csv"
CNES_API_URL = "https://apidadosabertos.saude.gov.br/cnes/estabelecimentos"
NOMINATIM_SEARCH_URL = "https://nominatim.openstreetmap.org/search"
CNES_MUNICIPALITY_CODE = 354880
CNES_PRIMARY_CARE_TYPE_CODE = 2
_NOMINATIM_LOCK = Lock()
_LAST_NOMINATIM_REQUEST = 0.0


def load_ubs(path: Path | str = EXAMPLE_PATH) -> pd.DataFrame:
    frame = pd.read_csv(path)
    required = {"name", "address", "latitude", "longitude", "rapid_test", "pep", "condoms", "source", "updated_at"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"Cadastro de UBS incompleto. Campos ausentes: {sorted(missing)}")
    frame["distance_km"] = 0.0
    return frame


def load_cnes_ubs() -> pd.DataFrame:
    response = requests.get(
        CNES_API_URL,
        params={
            "codigo_municipio": CNES_MUNICIPALITY_CODE,
            "codigo_tipo_unidade": CNES_PRIMARY_CARE_TYPE_CODE,
            "limit": 1000,
        },
        headers={"Accept": "application/json"},
        timeout=15,
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict) or not isinstance(payload.get("estabelecimentos"), list):
        raise ValueError("A resposta do CNES não contém a lista esperada de estabelecimentos.")

    records = payload["estabelecimentos"]
    if not records:
        raise ValueError("O CNES não retornou unidades candidatas para o município.")

    frame = pd.DataFrame(records)
    required = {
        "codigo_cnes",
        "codigo_municipio",
        "codigo_tipo_unidade",
        "descricao_esfera_administrativa",
        "codigo_motivo_desabilitacao_estabelecimento",
        "nome_fantasia",
        "endereco_estabelecimento",
    }
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"Resposta do CNES incompleta. Campos ausentes: {sorted(missing)}")

    municipality_codes = pd.to_numeric(frame["codigo_municipio"], errors="coerce")
    unit_type_codes = pd.to_numeric(frame["codigo_tipo_unidade"], errors="coerce")
    municipal_units = frame["descricao_esfera_administrativa"].astype(str).str.upper().str.strip()
    disable_reasons = (
        frame["codigo_motivo_desabilitacao_estabelecimento"]
        .fillna("")
        .astype(str)
        .str.strip()
    )
    frame = frame.loc[
        (municipality_codes == CNES_MUNICIPALITY_CODE)
        & (unit_type_codes == CNES_PRIMARY_CARE_TYPE_CODE)
        & (municipal_units == "MUNICIPAL")
        & disable_reasons.eq("")
    ].copy()
    if frame.empty:
        raise ValueError("O CNES não retornou unidades municipais candidatas para revisão.")

    names = frame["nome_fantasia"].fillna("").astype(str).str.strip()
    codes = frame["codigo_cnes"].astype(str)
    frame["name"] = names.where(names.ne(""), "Estabelecimento CNES " + codes)

    def field_text(value: object) -> str:
        if value is None:
            return ""
        text = str(value).strip()
        return "" if text in {"nan", "<NA>", "NaT"} else text

    def compose_address(row: pd.Series) -> str:
        street = field_text(row.get("endereco_estabelecimento"))
        number = field_text(row.get("numero_estabelecimento"))
        district = field_text(row.get("bairro_estabelecimento"))
        postal_code = field_text(row.get("codigo_cep_estabelecimento"))
        address = f"{street}, {number}" if number else street
        parts = [part for part in (address, district, f"CEP {postal_code}" if postal_code else "") if part]
        return " - ".join(parts)

    frame["address"] = frame.apply(compose_address, axis=1)
    frame["cnes_code"] = codes
    frame["phone"] = frame.get("numero_telefone_estabelecimento", pd.Series(index=frame.index, dtype="object"))
    frame["latitude"] = pd.to_numeric(
        frame.get("latitude_estabelecimento_decimo_grau", pd.Series(index=frame.index, dtype="object")),
        errors="coerce",
    )
    frame["longitude"] = pd.to_numeric(
        frame.get("longitude_estabelecimento_decimo_grau", pd.Series(index=frame.index, dtype="object")),
        errors="coerce",
    )
    frame["updated_at"] = frame.get("data_atualizacao", pd.Series(index=frame.index, dtype="object"))
    frame["source"] = "CNES"
    frame["validation_status"] = "Pendente de revisão municipal"
    return frame[
        [
            "cnes_code",
            "name",
            "address",
            "phone",
            "latitude",
            "longitude",
            "updated_at",
            "source",
            "validation_status",
        ]
    ].reset_index(drop=True)


def geocode_address(address: str) -> tuple[float, float]:
    cleaned_address = address.strip()
    if not cleaned_address:
        raise ValueError("Informe um endereço ou CEP.")

    global _LAST_NOMINATIM_REQUEST
    with _NOMINATIM_LOCK:
        wait_seconds = 1.0 - (monotonic() - _LAST_NOMINATIM_REQUEST)
        if wait_seconds > 0:
            sleep(wait_seconds)
        _LAST_NOMINATIM_REQUEST = monotonic()
        response = requests.get(
            NOMINATIM_SEARCH_URL,
            params={
                "q": f"{cleaned_address}, São Caetano do Sul, São Paulo, Brasil",
                "format": "jsonv2",
                "limit": 1,
                "countrycodes": "br",
            },
            headers={"User-Agent": "PrevIST-Sao-Caetano-MVP/1.0"},
            timeout=15,
        )

    response.raise_for_status()
    results = response.json()
    if not isinstance(results, list) or not results:
        raise ValueError("Endereço não localizado. Revise o texto e tente novamente.")

    result = results[0]
    try:
        latitude = float(result["lat"])
        longitude = float(result["lon"])
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("O serviço de localização retornou um resultado inválido.") from error

    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        raise ValueError("O serviço de localização retornou um resultado inválido.")
    return latitude, longitude


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    import math

    radius_km = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return radius_km * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def nearest_ubs(frame: pd.DataFrame, latitude: float, longitude: float) -> pd.DataFrame:
    result = frame.copy()
    coordinates = result[["latitude", "longitude"]].apply(
        pd.to_numeric, errors="coerce"
    ).to_numpy(dtype=float)
    result["distance_km"] = [
        haversine_km(latitude, longitude, unit_latitude, unit_longitude)
        if pd.notna(unit_latitude) and pd.notna(unit_longitude)
        else float("nan")
        for unit_latitude, unit_longitude in coordinates
    ]
    return result.sort_values("distance_km", na_position="last").reset_index(drop=True)
