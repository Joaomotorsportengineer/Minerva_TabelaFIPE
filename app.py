"""
Minerva - Consulta de preços de veículos (Tabela FIPE).
Ponto de entrada: streamlit run app.py
"""
import streamlit as st
from services.fipe_service import (
    get_referencias,
    get_marcas,
    get_modelos,
    get_anos,
    get_preco,
    FipeServiceError,
    TIPOS,
)
from services.pdf_service import gerar_pdf_consulta_fipe

st.set_page_config(
    page_title="Consulta de preços - Tabela FIPE",
    page_icon="🚗",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Título no estilo da interface de referência FIPE
st.title("Consulta de carros e utilitários pequenos")
st.markdown("---")

# Mês/ano de referência (API v2: a referência altera o valor retornado)
@st.cache_data(ttl=3600)
def carregar_referencias():
    try:
        return get_referencias()
    except FipeServiceError:
        return []

referencias = carregar_referencias()
if not referencias:
    st.error("Não foi possível carregar as referências (meses) da Tabela FIPE. Tente mais tarde.")
    st.stop()

# Apenas os 3 últimos meses (a API retorna do mais recente para o mais antigo)
referencias = referencias[:3]
opcoes_ref = [r["month"] for r in referencias]
codigos_ref = [r["code"] for r in referencias]
idx_ref = st.selectbox(
    "Mês/ano de referência",
    range(len(opcoes_ref)),
    format_func=lambda i: opcoes_ref[i],
    index=0,
)
referencia_code = codigos_ref[idx_ref]
ref_label = opcoes_ref[idx_ref]
st.info(f"**Referência:** {ref_label}")
st.caption(
    "⚠️ A API pública (Parallelum) costuma retornar marcas/modelos apenas para as **referências mais recentes** "
    "(ex.: últimos meses). Para referências mais antigas, marcas ou modelos podem não carregar — é limitação do serviço. "
    "Histórico completo pode exigir plano em [fipe.online](https://fipe.online)."
)

st.markdown(
    f"Sua pesquisa será realizada de acordo com o mês e ano de referência: **{ref_label}**. "
    "Informe primeiro a marca do veículo, depois o modelo e o ano modelo. "
    "Você pode digitar no campo de cada opção para buscar."
)
st.markdown("---")

# Tipo: carros, motos, caminhões
tipo = st.radio(
    "Tipo de veículo",
    options=TIPOS,
    format_func=lambda x: {"carros": "Carros", "motos": "Motos", "caminhoes": "Caminhões"}[x],
    horizontal=True,
    index=0,
)

@st.cache_data(ttl=3600)
def carregar_marcas(tipo: str, reference: str | None):
    try:
        return get_marcas(tipo, reference=reference)
    except FipeServiceError:
        return []

marcas = carregar_marcas(tipo, referencia_code)
if not marcas:
    st.error("Não foi possível carregar as marcas para esta referência. Verifique sua conexão ou escolha outro mês/ano.")
    st.stop()

opcoes_marcas = ["Digite ou selecione a marca do veículo"] + [m["nome"] for m in marcas]
idx_marca = st.selectbox(
    "Marca",
    range(len(opcoes_marcas)),
    format_func=lambda i: opcoes_marcas[i],
    index=0,
)
if idx_marca == 0:
    st.info("Selecione a marca do veículo para continuar.")
    st.stop()

id_marca = marcas[idx_marca - 1]["codigo"]
nome_marca = marcas[idx_marca - 1]["nome"]

@st.cache_data(ttl=3600)
def carregar_modelos(tipo: str, id_marca, reference: str | None):
    try:
        return get_modelos(tipo, id_marca, reference=reference)
    except FipeServiceError:
        return []

modelos = carregar_modelos(tipo, id_marca, referencia_code)
if not modelos:
    st.warning("Nenhum modelo encontrado para esta marca.")
    st.stop()

opcoes_modelos = ["Digite ou selecione o modelo do veículo"] + [m["nome"] for m in modelos]
idx_modelo = st.selectbox(
    "Modelo",
    range(len(opcoes_modelos)),
    format_func=lambda i: opcoes_modelos[i],
    index=0,
)
if idx_modelo == 0:
    st.info("Selecione o modelo do veículo para continuar.")
    st.stop()

id_modelo = modelos[idx_modelo - 1]["codigo"]
nome_modelo = modelos[idx_modelo - 1]["nome"]

@st.cache_data(ttl=3600)
def carregar_anos(tipo: str, id_marca, id_modelo, reference: str | None):
    try:
        return get_anos(tipo, id_marca, id_modelo, reference=reference)
    except FipeServiceError:
        return []

anos = carregar_anos(tipo, id_marca, id_modelo, referencia_code)
if not anos:
    st.warning("Nenhum ano encontrado para este modelo.")
    st.stop()

opcoes_anos = ["Digite ou selecione o ano modelo do veículo"] + [a["nome"] for a in anos]
idx_ano = st.selectbox(
    "Ano modelo",
    range(len(opcoes_anos)),
    format_func=lambda i: opcoes_anos[i],
    index=0,
)
if idx_ano == 0:
    st.info("Selecione o ano modelo para pesquisar.")
    st.stop()

id_ano = anos[idx_ano - 1]["codigo"]
nome_ano = anos[idx_ano - 1]["nome"]

# Botão PESQUISAR (estilo FIPE)
st.markdown("---")
if st.button("**PESQUISAR**", type="primary", use_container_width=True):
    with st.spinner("Consultando Tabela FIPE..."):
        try:
            resultado = get_preco(tipo, id_marca, id_modelo, id_ano, reference=referencia_code)
            # Registro da consulta (para análise futura - persistência em BD quando disponível)
            # ConsultaRepository.registrar(id_modelo=..., filtros_usados=..., data_consulta=...)
            st.success("Consulta realizada.")
            st.markdown("---")
            st.subheader("Resultado da consulta")
            valor = resultado.get("Valor", "—")
            st.metric("Valor FIPE", valor)
            with st.expander("Ver todos os dados"):
                for k, v in resultado.items():
                    st.write(f"**{k}:** {v}")
            pdf_bytes = gerar_pdf_consulta_fipe(
                resultado=resultado,
                ref_label=ref_label,
                tipo_veiculo=tipo,
                nome_marca=nome_marca,
                nome_modelo=nome_modelo,
                nome_ano=nome_ano,
            )
            st.download_button(
                label="📄 Baixar PDF da pesquisa",
                data=pdf_bytes,
                file_name="consulta_fipe.pdf",
                mime="application/pdf",
                type="primary",
            )
        except FipeServiceError as e:
            st.error(str(e))