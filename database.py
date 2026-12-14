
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
