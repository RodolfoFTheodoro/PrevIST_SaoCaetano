import html
import math

import folium
import requests
import streamlit as st
from streamlit_folium import st_folium

from src.config import APP_TITLE, MUNICIPALITY
from src.content import PEP_TEXT, TEST_TEXT, WARNING_TEXT
from src.ubs import geocode_address, load_cnes_ubs, nearest_ubs


st.set_page_config(page_title=APP_TITLE, page_icon="🛡️", layout="wide")


def consume_browser_location() -> None:
    latitude = st.query_params.get("latitude")
    longitude = st.query_params.get("longitude")
    if latitude is None and longitude is None:
        return

    st.query_params.clear()
    if latitude is None or longitude is None:
        st.session_state["location_error"] = (
            "Não foi possível ler a localização informada pelo navegador."
        )
        st.rerun()

    try:
        parsed_latitude = float(latitude)
        parsed_longitude = float(longitude)
    except ValueError:
        st.session_state["location_error"] = (
            "Não foi possível ler a localização informada pelo navegador."
        )
        st.rerun()
    if not -90 <= parsed_latitude <= 90 or not -180 <= parsed_longitude <= 180:
        st.session_state["location_error"] = (
            "Não foi possível ler a localização informada pelo navegador."
        )
        st.rerun()

    st.session_state["selected_location"] = {
        "latitude": parsed_latitude,
        "longitude": parsed_longitude,
        "source": "Localização do dispositivo",
    }
    st.rerun()


@st.cache_data(ttl=60 * 60)
def get_candidate_ubs():
    return load_cnes_ubs()


consume_browser_location()
location_error = st.session_state.pop("location_error", None)
if location_error:
    st.error(location_error)

st.title("PrevIST São Caetano")
st.caption("Triagem anônima e orientação preventiva")

st.info(WARNING_TEXT)

st.subheader("Autoavaliação preventiva")
st.caption("Não armazenamos nome, telefone, CPF ou respostas.")

exposure = st.radio(
    "Você teve uma exposição de risco nas últimas 72 horas?",
    ["Não", "Não tenho certeza", "Sim"],
    horizontal=True,
)
condom = st.radio(
    "Houve relação sexual sem preservativo ou com preservativo que falhou?",
    ["Não", "Não tenho certeza", "Sim"],
    horizontal=True,
)
symptoms = st.multiselect(
    "Há algum sinal ou sintoma?",
    ["Feridas ou bolhas", "Corrimento", "Dor ao urinar", "Coceira", "Nenhum"],
)
tested = st.radio(
    "Você já fez teste rápido para IST recentemente?",
    ["Não", "Sim, há menos de 30 dias", "Sim, há mais de 30 dias"],
    horizontal=True,
)

if st.button("Ver orientação", type="primary"):
    urgent = exposure == "Sim" or condom == "Sim"
    severe = bool(set(symptoms) & {"Feridas ou bolhas", "Corrimento", "Dor ao urinar"})

    if urgent:
        st.error(
            "Procure uma UBS ou serviço de urgência com rapidez. "
            "A avaliação da PEP depende de quando ocorreu a exposição."
        )
        st.write(PEP_TEXT)
    if severe:
        st.warning(
            "Sinais persistentes ou recentes devem ser avaliados por uma equipe "
            "de saúde. Não se automedique."
        )
    if not urgent and not severe:
        st.success(
            "Para prevenção: use preservativo, considere testagem periódica e "
            "procure uma UBS para orientações personalizadas."
        )
    st.write(TEST_TEXT)

st.divider()
st.subheader(f"Unidades candidatas em {MUNICIPALITY}")
st.warning(
    "Lista candidata consultada no CNES; a Secretaria Municipal de Saúde ainda "
    "precisa revisar e confirmar as unidades. Esta lista não confirma serviços "
    "disponíveis, estoque ou horário de atendimento."
)

st.write(
    "Você pode autorizar o navegador a usar sua localização ou informar um endereço."
)

location_column, address_column = st.columns(2)
with location_column:
    st.markdown("**Usar localização do dispositivo**")
    st.iframe(
        """
        <button id="location-button" style="
            background:#0068c9;color:white;border:0;border-radius:0.5rem;
            padding:0.65rem 1rem;font-family:sans-serif;font-size:0.95rem;
            cursor:pointer;">
            Usar minha localização
        </button>
        <p id="location-status" style="font-family:sans-serif;"></p>
        <script>
        const button = document.getElementById("location-button");
        const status = document.getElementById("location-status");

        button.addEventListener("click", function () {
            if (!navigator.geolocation) {
                status.textContent = "Seu navegador não oferece localização.";
                return;
            }

            status.textContent = "Aguardando sua autorização...";
            navigator.geolocation.getCurrentPosition(
                function (position) {
                    const params = new URLSearchParams(window.location.search);
                    params.set("latitude", position.coords.latitude.toFixed(6));
                    params.set("longitude", position.coords.longitude.toFixed(6));
                    const baseUrl = window.top.location.href.split("?")[0];
                    window.top.location.replace(baseUrl + "?" + params.toString());
                },
                function (error) {
                    const messages = {
                        1: "Permissão de localização negada.",
                        2: "Não foi possível identificar sua localização.",
                        3: "Tempo esgotado ao tentar localizar."
                    };
                    status.textContent = messages[error.code] || "Localização indisponível.";
                },
                { enableHighAccuracy: false, timeout: 10000, maximumAge: 300000 }
            );
        });
        </script>
        """,
        height=100,
    )
    st.caption("O navegador pedirá sua autorização. A localização será usada nesta sessão.")

with address_column:
    st.markdown("**Informar endereço**")
    st.caption(
        "Ao buscar, o endereço será enviado ao serviço Nominatim/OpenStreetMap "
        "para obter uma localização aproximada. O PrevIST não o salva em arquivo "
        "ou banco de dados."
    )
    st.caption("Geocodificação: © OpenStreetMap contributors.")
    if st.session_state.pop("clear_address_input", False):
        st.session_state.pop("manual_address", None)
    with st.form("address_location_form"):
        address = st.text_input(
            "Endereço ou CEP",
            key="manual_address",
            placeholder="Rua, número e bairro",
        )
        find_by_address = st.form_submit_button("Buscar por endereço")

    if find_by_address:
        try:
            with st.spinner("Localizando o endereço..."):
                address_latitude, address_longitude = geocode_address(address)
        except ValueError as error:
            st.error(str(error))
        except requests.RequestException as error:
            st.error(
                "O serviço de localização está indisponível. "
                f"Tipo de erro: {type(error).__name__}."
            )
        else:
            st.session_state["selected_location"] = {
                "latitude": address_latitude,
                "longitude": address_longitude,
                "source": "Endereço informado",
            }
            st.session_state["clear_address_input"] = True
            st.rerun()

selected_location = st.session_state.get("selected_location")
if selected_location:
    st.caption(f"Busca próxima a: {selected_location['source'].lower()}.")
    if st.button("Remover localização"):
        st.session_state.pop("selected_location", None)
        st.rerun()
else:
    st.caption("Sem localização informada: o mapa mostra as unidades candidatas do município.")

try:
    candidate_ubs = get_candidate_ubs()
except requests.RequestException as error:
    st.error(
        "Não foi possível consultar o CNES. Tente novamente mais tarde. "
        f"Tipo de erro: {type(error).__name__}."
    )
except ValueError as error:
    st.error(f"Não foi possível carregar a lista candidata do CNES: {error}")
else:
    if selected_location:
        ordered_ubs = nearest_ubs(
            candidate_ubs,
            selected_location["latitude"],
            selected_location["longitude"],
        )
    else:
        ordered_ubs = candidate_ubs.sort_values("name").copy()
        ordered_ubs["distance_km"] = float("nan")

    dates = candidate_ubs["updated_at"].dropna().astype(str)
    if not dates.empty:
        st.caption(
            f"Fonte: CNES. Atualização indicada nos registros: "
            f"{', '.join(sorted(dates.unique()))}."
        )

    map_center = (
        [selected_location["latitude"], selected_location["longitude"]]
        if selected_location
        else [-23.6237, -46.5543]
    )
    map_view = folium.Map(location=map_center, zoom_start=13)
    if selected_location:
        folium.Marker(
            map_center,
            tooltip="Localização informada (aproximada)",
            icon=folium.Icon(color="blue"),
        ).add_to(map_view)
    for row in ordered_ubs.to_dict(orient="records"):
        try:
            unit_latitude = float(row["latitude"])
            unit_longitude = float(row["longitude"])
        except (TypeError, ValueError):
            continue
        if not math.isfinite(unit_latitude) or not math.isfinite(unit_longitude):
            continue
        popup = (
            f"{html.escape(str(row['name']))}<br>"
            f"{html.escape(str(row['address']))}"
        )
        if selected_location and math.isfinite(float(row["distance_km"])):
            popup += f"<br>{float(row['distance_km']):.1f} km"
        folium.Marker(
            [unit_latitude, unit_longitude],
            tooltip=html.escape(str(row["name"])),
            popup=popup,
            icon=folium.Icon(color="red"),
        ).add_to(map_view)
    st_folium(map_view, width=None, height=420)

    columns = ["cnes_code", "name", "address", "phone", "validation_status"]
    labels = ordered_ubs[columns].rename(
        columns={
            "cnes_code": "Código CNES",
            "name": "Unidade candidata",
            "address": "Endereço",
            "phone": "Telefone cadastrado no CNES",
            "validation_status": "Validação municipal",
        }
    )
    if selected_location:
        labels.insert(4, "Distância aproximada (km)", ordered_ubs["distance_km"].round(1))
    st.dataframe(labels, width="stretch", hide_index=True)

st.divider()
st.subheader("Entenda a PEP")
st.write(PEP_TEXT)
st.markdown(
    "- Quando houver exposição ao HIV: procure avaliação o quanto antes.\n"
    "- O prazo máximo divulgado nas diretrizes nacionais é de 72 horas.\n"
    "- PEP não evita todas as outras ISTs nem substitui exames posteriores.\n"
    "- Preservativos e testagem continuam sendo importantes."
)
