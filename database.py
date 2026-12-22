<<<<<<< HEAD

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
=======

import sqlite3
from pathlib import Path

PASTA_DADOS = Path("dados")
PASTA_DADOS.mkdir(exist_ok=True)

BANCO = PASTA_DADOS / "ofertas.db"


def conectar():
    return sqlite3.connect(BANCO)


def criar_tabela():
    with conectar() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ofertas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                produto TEXT NOT NULL,
                loja TEXT NOT NULL,
                categoria TEXT,
                preco_original REAL,
                preco_promocional REAL NOT NULL,
                link_produto TEXT,
                link_afiliado TEXT,
                status TEXT DEFAULT 'Pendente',
                data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def cadastrar_oferta(dados):
    with conectar() as conn:
        conn.execute("""
            INSERT INTO ofertas (
                produto, loja, categoria,
                preco_original, preco_promocional,
                link_produto, link_afiliado
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, dados)


def listar_ofertas():
    with conectar() as conn:
        cursor = conn.execute("""
            SELECT * FROM ofertas ORDER BY id DESC
        """)
        return cursor.fetchall()


def atualizar_oferta(id_oferta, dados):
    with conectar() as conn:
        conn.execute("""
            UPDATE ofertas
            SET produto = ?,
                loja = ?,
                categoria = ?,
                preco_original = ?,
                preco_promocional = ?,
                link_produto = ?,
                link_afiliado = ?
            WHERE id = ?
        """, (*dados, id_oferta))


def alterar_status(id_oferta, novo_status):
    with conectar() as conn:
        conn.execute("""
            UPDATE ofertas
            SET status = ?
            WHERE id = ?
        """, (novo_status, id_oferta))
>>>>>>> origin/main
