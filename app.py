<<<<<<< HEAD

import streamlit as st
import database
import streamlit as st

from oauth_mercadolivre import (
    iniciar_autorizacao,
    concluir_autorizacao
)

from database import (
    cadastrar_oferta,
    listar_ofertas,
    atualizar_oferta,
    alterar_status,
    criar_tabela
)

from busca_produtos import buscar_produtos
st.set_page_config(
    page_title="Central de Ofertas",
    page_icon="🛍️",
    layout="wide"
)

import hmac

# Proteção de acesso administrativo
if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if not st.session_state.autenticado:
    st.title("Central de Ofertas")
    st.subheader("Acesso administrativo")

    with st.form("login"):
        senha = st.text_input("Senha de acesso", type="password")
        entrar = st.form_submit_button("Entrar")

        if entrar:
            senha_correta = st.secrets["app"]["admin_password"]

            if hmac.compare_digest(senha, senha_correta):
                st.session_state.autenticado = True
                st.rerun()
            else:
                st.error("Senha incorreta.")

    st.stop()


# Processar retorno da autorização do Mercado Livre
parametros_url = st.query_params

codigo = parametros_url.get("code")
estado = parametros_url.get("state")
erro_oauth = parametros_url.get("error")

if erro_oauth:
    st.error(
        f"Autorização não concluída: {erro_oauth}"
    )
    st.query_params.clear()

elif codigo and estado:
    try:
        concluir_autorizacao(codigo, estado)

        st.query_params.clear()

        st.success(
            "Conta do Mercado Livre conectada com sucesso!"
        )

        st.rerun()

    except Exception as erro:
        st.error(
            f"Erro ao concluir autorização: {erro}"
        )


# Área de conexão com o Mercado Livre
with st.sidebar:
    st.subheader("Integrações")

    st.write("**Mercado Livre**")

    if st.button(
        "Conectar conta do Mercado Livre",
        use_container_width=True
    ):
        try:
            url_autorizacao = iniciar_autorizacao()

            st.session_state["url_autorizacao"] = (
                url_autorizacao
            )

        except Exception as erro:
            st.error(f"Erro ao iniciar conexão: {erro}")

    if "url_autorizacao" in st.session_state:
        st.link_button(
            "Autorizar no Mercado Livre",
            st.session_state["url_autorizacao"],
            use_container_width=True
        )

database.criar_tabela()

st.title("🛍️ CENTRAL DE OFERTAS")
st.caption("Painel de gerenciamento e aprovação de ofertas")

ofertas = database.listar_ofertas()

pendentes = [o for o in ofertas if o[8] == "Pendente"]
aprovadas = [o for o in ofertas if o[8] == "Aprovada"]
publicadas = [o for o in ofertas if o[8] == "Publicada"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total", len(ofertas))
c2.metric("Pendentes", len(pendentes))
c3.metric("Aprovadas", len(aprovadas))
c4.metric("Publicadas", len(publicadas))

st.divider()

aba1, aba2, aba3, aba4, aba5 = st.tabs([
    "Cadastrar",
    "Pendentes",
    "Aprovadas",
    "Publicadas",
    "Buscar produtos"
])


def exibir_oferta(oferta, permitir_edicao=False):
    id, produto, loja, categoria, original, promocional, link, afiliado, status, data = oferta

    with st.expander(f"#{id} | {produto}"):
        desconto = 0

        if original and original > 0:
            desconto = ((original - promocional) / original) * 100

        st.write(f"**Loja:** {loja}")
        st.write(f"**Categoria:** {categoria}")
        st.write(f"**Preço original:** R$ {original:.2f}")
        st.write(f"**Preço atual:** R$ {promocional:.2f}")

        if original and original > promocional:
            st.success(f"Desconto calculado: {desconto:.1f}%")
        elif original and original < promocional:
            st.warning("O preço promocional está acima do preço original.")
        else:
            st.info("Sem desconto calculável.")

        st.write(f"**Status:** {status}")
        st.write(f"**Link do produto:** {link}")
        st.write(f"**Link de afiliado:** {afiliado}")

        if permitir_edicao:
            st.divider()
            st.write("### Editar oferta")

            with st.form(f"editar_{id}"):
                novo_produto = st.text_input("Produto", value=produto)
                nova_loja = st.selectbox(
                    "Loja",
                    ["Mercado Livre", "Shopee", "Amazon", "Outra"],
                    index=["Mercado Livre", "Shopee", "Amazon", "Outra"].index(loja)
                    if loja in ["Mercado Livre", "Shopee", "Amazon", "Outra"]
                    else 3
                )
                nova_categoria = st.text_input(
                    "Categoria", value=categoria or ""
                )
                novo_original = st.number_input(
                    "Preço original",
                    min_value=0.0,
                    value=float(original or 0)
                )
                novo_promocional = st.number_input(
                    "Preço promocional",
                    min_value=0.01,
                    value=float(promocional)
                )
                novo_link = st.text_input(
                    "Link do produto", value=link or ""
                )
                novo_afiliado = st.text_input(
                    "Link de afiliado", value=afiliado or ""
                )

                salvar = st.form_submit_button("💾 Salvar alterações")

                if salvar:
                    if not novo_produto.strip():
                        st.error("Informe o nome do produto.")
                    else:
                        database.atualizar_oferta(id, (
                            novo_produto,
                            nova_loja,
                            nova_categoria,
                            novo_original,
                            novo_promocional,
                            novo_link,
                            novo_afiliado
                        ))
                        st.success("Oferta atualizada!")
                        st.rerun()

        if status == "Pendente":
            col1, col2 = st.columns(2)

            if col1.button("✅ Aprovar", key=f"aprovar_{id}"):
                database.alterar_status(id, "Aprovada")
                st.rerun()

            if col2.button("❌ Reprovar", key=f"reprovar_{id}"):
                database.alterar_status(id, "Reprovada")
                st.rerun()

        elif status == "Aprovada":
            if st.button("↩️ Voltar para pendentes", key=f"voltar_{id}"):
                database.alterar_status(id, "Pendente")
                st.rerun()


with aba1:
    st.subheader("Cadastrar nova oferta")

    with st.form("cadastro_oferta"):
        produto = st.text_input("Nome do produto")

        loja = st.selectbox(
            "Loja",
            ["Mercado Livre", "Shopee", "Amazon", "Outra"]
        )

        categoria = st.selectbox(
            "Categoria",
            ["Eletrônicos", "Casa", "Moda", "Automotivo",
             "Informática", "Beleza", "Outros"]
        )

        col1, col2 = st.columns(2)

        preco_original = col1.number_input(
            "Preço original (R$)", min_value=0.0
        )

        preco_promocional = col2.number_input(
            "Preço promocional (R$)", min_value=0.01
        )

        link_produto = st.text_input("Link do produto")
        link_afiliado = st.text_input("Link de afiliado")

        enviar = st.form_submit_button("Cadastrar oferta")

        if enviar:
            if not produto.strip():
                st.error("Informe o nome do produto.")
            else:
                database.cadastrar_oferta((
                    produto, loja, categoria,
                    preco_original, preco_promocional,
                    link_produto, link_afiliado
                ))
                st.success("Oferta cadastrada!")
                st.rerun()


with aba2:
    st.subheader("Ofertas aguardando aprovação")

    if pendentes:
        for oferta in pendentes:
            exibir_oferta(oferta, permitir_edicao=True)
    else:
        st.info("Não existem ofertas pendentes.")


with aba3:
    st.subheader("Ofertas aprovadas")

    if aprovadas:
        for oferta in aprovadas:
            exibir_oferta(oferta, permitir_edicao=True)
    else:
        st.info("Nenhuma oferta aprovada.")


with aba4:
    st.subheader("Histórico de publicações")

    if publicadas:
        for oferta in publicadas:
            exibir_oferta(oferta)
    else:
        st.info("Nenhuma oferta publicada até o momento.")


with aba5:
    st.subheader("Buscar produtos")

    termo = st.text_input(
        "Digite o nome do produto",
        placeholder="Ex.: fone bluetooth"
    )

    if st.button("Buscar produtos"):
        try:
            st.session_state["resultados_busca"] = buscar_produtos(termo)
        except Exception as erro:
            st.session_state["resultados_busca"] = []
            st.error(str(erro))

    resultados = st.session_state.get("resultados_busca", [])

    if resultados:
        st.write(f"Encontrados: {len(resultados)} produto(s)")

        for i, produto in enumerate(resultados):

            with st.container(border=True):
                col1, col2 = st.columns([1, 2])

                with col1:
                    st.image(produto["imagem"], use_container_width=True)

                with col2:
                    st.markdown(f"### {produto['titulo']}")
                    st.write(f"**Preço atual:** R$ {produto['preco']:.2f}")
                    st.write(f"Preço original: R$ {produto['preco_original']:.2f}")
                    st.success(f"{produto['desconto']}% de desconto")
                    st.caption(produto["marketplace"])

                    
                    if st.button("Adicionar às pendentes", key=f"adicionar_{i}"):

                        dados = (
                            produto["titulo"],             # produto
                            produto["marketplace"],        # loja
                            "Geral",                       # categoria
                            produto["preco_original"],     # preco_original
                            produto["preco"],              # preco_promocional
                            produto["link"],               # link_produto
                            ""                             # link_afiliado
                        )

                        try:
                            cadastrar_oferta(dados)
                            st.success("Produto cadastrado como pendente!")
                        except Exception as e:
                            st.error(f"Erro ao cadastrar: {e}")


    elif "resultados_busca" in st.session_state:
        st.warning("Nenhum produto encontrado.")

=======

import streamlit as st
import database

st.set_page_config(
    page_title="Central de Ofertas",
    page_icon="🛍️",
    layout="wide"
)

database.criar_tabela()

st.title("🛍️ CENTRAL DE OFERTAS")
st.caption("Painel de gerenciamento e aprovação de ofertas")

ofertas = database.listar_ofertas()

pendentes = [o for o in ofertas if o[8] == "Pendente"]
aprovadas = [o for o in ofertas if o[8] == "Aprovada"]
publicadas = [o for o in ofertas if o[8] == "Publicada"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total", len(ofertas))
c2.metric("Pendentes", len(pendentes))
c3.metric("Aprovadas", len(aprovadas))
c4.metric("Publicadas", len(publicadas))

st.divider()

aba1, aba2, aba3, aba4 = st.tabs([
    "➕ Cadastrar",
    f"⏳ Pendentes ({len(pendentes)})",
    f"✅ Aprovadas ({len(aprovadas)})",
    f"📢 Publicadas ({len(publicadas)})"
])


def exibir_oferta(oferta, permitir_edicao=False):
    id, produto, loja, categoria, original, promocional, link, afiliado, status, data = oferta

    with st.expander(f"#{id} | {produto}"):
        desconto = 0

        if original and original > 0:
            desconto = ((original - promocional) / original) * 100

        st.write(f"**Loja:** {loja}")
        st.write(f"**Categoria:** {categoria}")
        st.write(f"**Preço original:** R$ {original:.2f}")
        st.write(f"**Preço atual:** R$ {promocional:.2f}")

        if original and original > promocional:
            st.success(f"Desconto calculado: {desconto:.1f}%")
        elif original and original < promocional:
            st.warning("O preço promocional está acima do preço original.")
        else:
            st.info("Sem desconto calculável.")

        st.write(f"**Status:** {status}")
        st.write(f"**Link do produto:** {link}")
        st.write(f"**Link de afiliado:** {afiliado}")

        if permitir_edicao:
            st.divider()
            st.write("### Editar oferta")

            with st.form(f"editar_{id}"):
                novo_produto = st.text_input("Produto", value=produto)
                nova_loja = st.selectbox(
                    "Loja",
                    ["Mercado Livre", "Shopee", "Amazon", "Outra"],
                    index=["Mercado Livre", "Shopee", "Amazon", "Outra"].index(loja)
                    if loja in ["Mercado Livre", "Shopee", "Amazon", "Outra"]
                    else 3
                )
                nova_categoria = st.text_input(
                    "Categoria", value=categoria or ""
                )
                novo_original = st.number_input(
                    "Preço original",
                    min_value=0.0,
                    value=float(original or 0)
                )
                novo_promocional = st.number_input(
                    "Preço promocional",
                    min_value=0.01,
                    value=float(promocional)
                )
                novo_link = st.text_input(
                    "Link do produto", value=link or ""
                )
                novo_afiliado = st.text_input(
                    "Link de afiliado", value=afiliado or ""
                )

                salvar = st.form_submit_button("💾 Salvar alterações")

                if salvar:
                    if not novo_produto.strip():
                        st.error("Informe o nome do produto.")
                    else:
                        database.atualizar_oferta(id, (
                            novo_produto,
                            nova_loja,
                            nova_categoria,
                            novo_original,
                            novo_promocional,
                            novo_link,
                            novo_afiliado
                        ))
                        st.success("Oferta atualizada!")
                        st.rerun()

        if status == "Pendente":
            col1, col2 = st.columns(2)

            if col1.button("✅ Aprovar", key=f"aprovar_{id}"):
                database.alterar_status(id, "Aprovada")
                st.rerun()

            if col2.button("❌ Reprovar", key=f"reprovar_{id}"):
                database.alterar_status(id, "Reprovada")
                st.rerun()

        elif status == "Aprovada":
            if st.button("↩️ Voltar para pendentes", key=f"voltar_{id}"):
                database.alterar_status(id, "Pendente")
                st.rerun()


with aba1:
    st.subheader("Cadastrar nova oferta")

    with st.form("cadastro_oferta"):
        produto = st.text_input("Nome do produto")

        loja = st.selectbox(
            "Loja",
            ["Mercado Livre", "Shopee", "Amazon", "Outra"]
        )

        categoria = st.selectbox(
            "Categoria",
            ["Eletrônicos", "Casa", "Moda", "Automotivo",
             "Informática", "Beleza", "Outros"]
        )

        col1, col2 = st.columns(2)

        preco_original = col1.number_input(
            "Preço original (R$)", min_value=0.0
        )

        preco_promocional = col2.number_input(
            "Preço promocional (R$)", min_value=0.01
        )

        link_produto = st.text_input("Link do produto")
        link_afiliado = st.text_input("Link de afiliado")

        enviar = st.form_submit_button("Cadastrar oferta")

        if enviar:
            if not produto.strip():
                st.error("Informe o nome do produto.")
            else:
                database.cadastrar_oferta((
                    produto, loja, categoria,
                    preco_original, preco_promocional,
                    link_produto, link_afiliado
                ))
                st.success("Oferta cadastrada!")
                st.rerun()


with aba2:
    st.subheader("Ofertas aguardando aprovação")

    if pendentes:
        for oferta in pendentes:
            exibir_oferta(oferta, permitir_edicao=True)
    else:
        st.info("Não existem ofertas pendentes.")


with aba3:
    st.subheader("Ofertas aprovadas")

    if aprovadas:
        for oferta in aprovadas:
            exibir_oferta(oferta, permitir_edicao=True)
    else:
        st.info("Nenhuma oferta aprovada.")


with aba4:
    st.subheader("Histórico de publicações")

    if publicadas:
        for oferta in publicadas:
            exibir_oferta(oferta)
    else:
        st.info("Nenhuma oferta publicada até o momento.")
>>>>>>> origin/main
