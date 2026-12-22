
import streamlit as st

st.set_page_config(
    page_title="Central de Ofertas",
    page_icon="🛍️",
    layout="wide"
)

st.title("🛍️ Central de Ofertas")
st.caption("Demonstração da plataforma de gerenciamento de ofertas")

st.info(
    "Esta é uma versão demonstrativa. "
    "Os produtos e valores apresentados são fictícios."
)

st.divider()

c1, c2, c3 = st.columns(3)
c1.metric("Ofertas encontradas", "128")
c2.metric("Aguardando aprovação", "18")
c3.metric("Ofertas aprovadas", "42")

st.subheader("Exemplos de ofertas")

produtos = [
    {
        "nome": "Fone Bluetooth",
        "loja": "Mercado Livre",
        "anterior": 199.90,
        "atual": 129.90,
        "desconto": 35
    },
    {
        "nome": "Liquidificador",
        "loja": "Shopee",
        "anterior": 159.90,
        "atual": 99.90,
        "desconto": 38
    },
    {
        "nome": "Teclado sem fio",
        "loja": "Amazon",
        "anterior": 149.90,
        "atual": 89.90,
        "desconto": 40
    }
]

for produto in produtos:
    with st.container(border=True):
        col1, col2 = st.columns([3, 1])

        with col1:
            st.subheader(produto["nome"])
            st.write("Loja:", produto["loja"])
            st.write(
                f"Preço anterior: R$ {produto['anterior']:.2f}"
            )
            st.write(
                f"Preço promocional: R$ {produto['atual']:.2f}"
            )

        with col2:
            st.metric(
                "Desconto",
                f"{produto['desconto']}%"
            )
            st.success("Aprovada")

st.divider()

st.subheader("Fluxo de gerenciamento")

st.write(
    "Captura de produtos → Análise de preços → "
    "Aprovação administrativa → Preparação da publicação."
)

st.caption(
    "Central de Ofertas | Ambiente demonstrativo"
)
