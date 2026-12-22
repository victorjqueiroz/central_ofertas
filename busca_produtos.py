
import requests
from oauth_mercadolivre import obter_token


URL_BUSCA = "https://api.mercadolibre.com/sites/MLB/search"


def buscar_produtos(termo):
    termo = termo.strip()

    if not termo:
        return []

    token = obter_token()

    if not token:
        raise RuntimeError(
            "Mercado Livre ainda não está conectado. "
            "Autorize sua conta primeiro."
        )

    parametros = {
        "q": termo,
        "limit": 20
    }

    cabecalhos = {
        "Authorization": f"Bearer {token}"
    }

    teste = requests.get(
        "https://api.mercadolibre.com/users/me",
        headers=cabecalhos,
        timeout=20
    )

    if teste.status_code == 200:
        perfil = teste.json()
        raise RuntimeError(
            "TESTE DE AUTENTICAÇÃO: SUCESSO! "
            f"ID da conta: {perfil.get('id')}"
        )
    else:
        raise RuntimeError(
            "TESTE DE AUTENTICAÇÃO FALHOU: "
            f"HTTP {teste.status_code} - {teste.text}"
        )

    try:
        resposta = requests.get(
            URL_BUSCA,
            params=parametros,
            headers=cabecalhos,
            timeout=20
        )

        resposta.raise_for_status()
        dados = resposta.json()

    except requests.RequestException as erro:
        detalhes = ""

        if erro.response is not None:
            detalhes = erro.response.text

        raise RuntimeError(
            f"Erro ao consultar o Mercado Livre: {erro}\n"
            f"Resposta da API: {detalhes}"
        )
    resultados = []

    for item in dados.get("results", []):
        preco = item.get("price") or 0
        preco_original = item.get("original_price") or preco

        desconto = 0

        if preco_original > preco and preco_original > 0:
            desconto = round(
                ((preco_original - preco) / preco_original) * 100
            )

        produto = {
            "id": item.get("id"),
            "titulo": item.get("title", "Produto sem título"),
            "preco": preco,
            "preco_original": preco_original,
            "desconto": desconto,
            "imagem": (
                item.get("secure_thumbnail")
                or item.get("thumbnail")
            ),
            "link": item.get("permalink", ""),
            "marketplace": "Mercado Livre",
            "categoria": item.get("category_id", "Geral")
        }

        resultados.append(produto)

    return resultados
