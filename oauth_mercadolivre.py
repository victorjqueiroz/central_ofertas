
import base64
import hashlib
import secrets
from datetime import datetime, timezone, timedelta
from urllib.parse import urlencode

import requests
import streamlit as st
from supabase import create_client


URL_AUTORIZACAO = "https://auth.mercadolivre.com.br/authorization"
URL_TOKEN = "https://api.mercadolibre.com/oauth/token"


def obter_supabase():
    return create_client(
        st.secrets["supabase"]["url"],
        st.secrets["supabase"]["secret_key"]
    )


def gerar_pkce():
    verifier = secrets.token_urlsafe(64)

    desafio = base64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode("ascii")).digest()
    ).decode("ascii").rstrip("=")

    return verifier, desafio


def iniciar_autorizacao():
    configuracao = st.secrets["mercadolivre"]

    state = secrets.token_urlsafe(32)
    verifier, challenge = gerar_pkce()

    obter_supabase().table("oauth_sessoes").insert({
        "state": state,
        "code_verifier": verifier
    }).execute()

    parametros = {
        "response_type": "code",
        "client_id": configuracao["client_id"],
        "redirect_uri": configuracao["redirect_uri"],
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256"
    }

    return URL_AUTORIZACAO + "?" + urlencode(parametros)


def concluir_autorizacao(code, state):
    banco = obter_supabase()

    resposta = (
        banco.table("oauth_sessoes")
        .select("*")
        .eq("state", state)
        .execute()
    )

    if not resposta.data:
        raise ValueError("Sessão OAuth inválida ou expirada.")

    sessao = resposta.data[0]

    banco.table("oauth_sessoes").delete().eq(
        "id", sessao["id"]
    ).execute()

    configuracao = st.secrets["mercadolivre"]

    dados = {
        "grant_type": "authorization_code",
        "client_id": configuracao["client_id"],
        "client_secret": configuracao["client_secret"],
        "code": code,
        "redirect_uri": configuracao["redirect_uri"],
        "code_verifier": sessao["code_verifier"]
    }

    resposta_token = requests.post(
        URL_TOKEN, data=dados, timeout=30
    )

    resposta_token.raise_for_status()

    tokens = resposta_token.json()

    salvar_tokens(tokens)

    return tokens


def salvar_tokens(tokens):
    banco = obter_supabase()

    expiracao = datetime.now(timezone.utc) + timedelta(
        seconds=int(tokens["expires_in"])
    )

    # Mantém apenas o registro mais recente.
    banco.table("mercadolivre_tokens").delete().gt(
        "id", 0
    ).execute()

    banco.table("mercadolivre_tokens").insert({
        "access_token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "user_id": str(tokens.get("user_id", "")),
        "expires_at": expiracao.isoformat()
    }).execute()


def renovar_token(refresh_token):
    configuracao = st.secrets["mercadolivre"]

    dados = {
        "grant_type": "refresh_token",
        "client_id": configuracao["client_id"],
        "client_secret": configuracao["client_secret"],
        "refresh_token": refresh_token
    }

    resposta = requests.post(
        URL_TOKEN, data=dados, timeout=30
    )

    resposta.raise_for_status()

    novos_tokens = resposta.json()

    # Salva também o novo refresh_token.
    salvar_tokens(novos_tokens)

    return novos_tokens["access_token"]


def obter_token():
    banco = obter_supabase()

    resposta = (
        banco.table("mercadolivre_tokens")
        .select("*")
        .order("id", desc=True)
        .limit(1)
        .execute()
    )

    if not resposta.data:
        return None

    registro = resposta.data[0]

    expiracao = datetime.fromisoformat(
        registro["expires_at"].replace("Z", "+00:00")
    )

    agora = datetime.now(timezone.utc)

    # Renova cinco minutos antes do vencimento.
    if expiracao <= agora + timedelta(minutes=5):
        return renovar_token(registro["refresh_token"])

    return registro["access_token"]
