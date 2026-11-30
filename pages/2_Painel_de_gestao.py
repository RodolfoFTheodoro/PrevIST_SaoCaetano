import plotly.express as px
import streamlit as st

from src.model import build_demo_forecast


st.set_page_config(page_title="Painel de Gestão | PrevIST", page_icon="📊", layout="wide")

st.title("Painel de gestão")
st.info(
    "Este painel usa somente dados sintéticos para demonstração. "
    "As fontes TABNET/DATASUS e IBGE não estão conectadas ao MVP."
)
st.warning(
    "Os valores não representam São Caetano do Sul nem devem apoiar decisões "
    "epidemiológicas, de atendimento ou de estoque."
)

dados = build_demo_forecast().predictions
grafico = px.line(
    dados,
    x="week",
    y="rapid_tests",
    markers=True,
    title="Exemplo sintético de procura por testes",
    labels={"week": "Semana", "rapid_tests": "Quantidade demonstrativa"},
)
st.plotly_chart(grafico, width="stretch")

st.dataframe(
    dados.rename(
        columns={
            "week": "Semana",
            "rapid_tests": "Testes rápidos (sintético)",
            "condoms": "Preservativos (sintético)",
            "pep": "PEP (sintético)",
            "status": "Situação",
        }
    ),
    width="stretch",
    hide_index=True,
)
st.caption(
    "Para integrar notificações do DATASUS ou denominadores populacionais do IBGE, "
    "serão necessárias definições e validações próprias antes de substituir estes exemplos."
)
