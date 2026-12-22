
import streamlit as st
from supabase import create_client


@st.cache_resource
def conectar():
    url = st.secrets["supabase"]["url"]
    chave = st.secrets["supabase"]["secret_key"]

    return create_client(url, chave)


def criar_tabela():
    """
    Verifica se a tabela ofertas está acessível.
    A criação das tabelas já foi feita no Supabase.
    """
    conectar().table("ofertas").select("id").limit(1).execute()


def cadastrar_oferta(dados):
    (
        produto,
        loja,
        categoria,
        preco_original,
        preco_promocional,
        link_produto,
        link_afiliado
    ) = dados

    resposta = conectar().table("ofertas").insert({
        "produto": produto,
        "loja": loja,
        "categoria": categoria,
        "preco_original": preco_original,
        "preco_promocional": preco_promocional,
        "link_produto": link_produto,
        "link_afiliado": link_afiliado
    }).execute()

    return resposta.data


def listar_ofertas():
    resposta = (
        conectar()
        .table("ofertas")
        .select("*")
        .order("id", desc=True)
        .execute()
    )

    ofertas = []

    for o in resposta.data:
        ofertas.append((
            o["id"],
            o["produto"],
            o["loja"],
            o.get("categoria"),
            float(o["preco_original"] or 0),
            float(o["preco_promocional"] or 0),
            o.get("link_produto") or "",
            o.get("link_afiliado") or "",
            o["status"],
            o["data_cadastro"]
        ))

    return ofertas


def atualizar_oferta(id_oferta, dados):
    (
        produto,
        loja,
        categoria,
        preco_original,
        preco_promocional,
        link_produto,
        link_afiliado
    ) = dados

    conectar().table("ofertas").update({
        "produto": produto,
        "loja": loja,
        "categoria": categoria,
        "preco_original": preco_original,
        "preco_promocional": preco_promocional,
        "link_produto": link_produto,
        "link_afiliado": link_afiliado
    }).eq("id", id_oferta).execute()


def alterar_status(id_oferta, novo_status):
    conectar().table("ofertas").update({
        "status": novo_status
    }).eq("id", id_oferta).execute()
