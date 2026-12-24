"""Descobre os vídeos longos mais novos do canal e grava em video.json.

Com o segredo YOUTUBE_API_KEY usa a API oficial do YouTube (recomendado).
Sem ele, tenta o feed RSS, que anda instável. Se nada responder, mantém o que já havia;
se isso durar dias, a execução fica vermelha para o GitHub avisar.
"""
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET  # nosec B405 (ver pelo_rss)
from datetime import datetime, timedelta, timezone

CANAL = "UCNvpIHxl9rKaSF9O1Ao5nsQ"   # @canalaquelescaras
LONGOS = "UULF" + CANAL[2:]          # playlist só de vídeos longos (sem Shorts)
ARQUIVO = os.environ.get("ARQUIVO", "video.json")
QUANTOS = 4                          # o último e mais três
SINAL_DE_VIDA = timedelta(days=5)    # a página desconfia do robô depois de 8
ATRASO = timedelta(days=6)           # sem resposta por tanto tempo, a execução falha
LIMITE = 2_000_000                   # nenhuma resposta esperada chega perto disso
ID_VIDEO = re.compile(r"[A-Za-z0-9_-]{11}")


def aviso(tipo, texto):
    """Mensagem que aparece na página da execução, no GitHub (sempre numa linha só)."""
    print(f"::{tipo}::" + " ".join(str(texto).split()).replace("%", "%25").replace("##[", "## ["))


def baixar(url, chave=None, tentativas=3):
    erro = None
    for n in range(tentativas):
        try:
            pedido = urllib.request.Request(url, headers={"User-Agent": "pagina-de-links/1.0"})  # noqa: S310
            if chave:  # no cabeçalho, e não no endereço: não vaza em registro nem em redirecionamento
                pedido.add_unredirected_header("X-goog-api-key", chave)
            with urllib.request.urlopen(pedido, timeout=20) as resposta:  # noqa: S310  # nosec B310 (endereços https fixos)
                dados = resposta.read(LIMITE + 1)
            if len(dados) > LIMITE:
                raise ValueError("resposta grande demais")
            return dados
        except Exception as e:
            erro = e
            if n < tentativas - 1:
                time.sleep(5 if n == 0 else 25)  # o YouTube costuma pedir 30 segundos
    raise erro


def api(chave, caminho, **parametros):
    url = f"https://www.googleapis.com/youtube/v3/{caminho}?" + urllib.parse.urlencode(parametros)
    return json.loads(baixar(url, chave))["items"]


def lista(chave, playlist, quantos):
    itens = api(chave, "playlistItems", part="snippet,contentDetails", playlistId=playlist, maxResults=quantos)
    return [
        {"id": i["contentDetails"]["videoId"], "titulo": i["snippet"]["title"],
         "publicado": i["contentDetails"]["videoPublishedAt"]}
        for i in itens if "videoPublishedAt" in i["contentDetails"]  # pula privados e removidos
    ]


def segundos(duracao):
    """Converte "PT1H2M3S" em segundos."""
    return sum(int(n) * {"H": 3600, "M": 60, "S": 1}[u] for n, u in re.findall(r"(\d+)([HMS])", duracao))


def pela_api(chave):
    try:
        return lista(chave, LONGOS, 10)
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    # reserva, se a lista sem Shorts deixar de existir: todos os envios, menos os de até 3 minutos
    todos = lista(chave, "UU" + CANAL[2:], 50)
    detalhes = api(chave, "videos", part="contentDetails", id=",".join(v["id"] for v in todos))
    longos = {d["id"] for d in detalhes if segundos(d["contentDetails"]["duration"]) > 180}
    return [v for v in todos if v["id"] in longos]


def pelo_rss():
    xml = baixar("https://www.youtube.com/feeds/videos.xml?playlist_id=" + LONGOS)
    if b"<!DOCTYPE" in xml or b"<!ENTITY" in xml:  # o feed nunca tem isso, e é a porta dos ataques por XML
        raise ValueError("XML inesperado")
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
    raiz = ET.fromstring(xml)  # noqa: S314  # nosec B314 (sem DOCTYPE nem entidades)
    return [
        {"id": e.findtext("yt:videoId", namespaces=ns), "titulo": e.findtext("a:title", namespaces=ns),
         "publicado": e.findtext("a:published", namespaces=ns)}
        for e in raiz.findall("a:entry", ns)
    ]


def data(texto):
    """Data com fuso, ou None se o texto não for uma."""
    try:
        d = datetime.fromisoformat(texto.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None
    return d if d.tzinfo else None


def limpar(videos):
    """Só passa o que tem cara de vídeo do YouTube, com o título numa linha só."""
    bons = []
    for v in videos:
        ident, titulo, publicado = v.get("id"), v.get("titulo"), v.get("publicado")
        if not (isinstance(ident, str) and ID_VIDEO.fullmatch(ident) and isinstance(titulo, str) and data(publicado)):
            continue
        titulo = "".join(" " if unicodedata.category(c) == "Cc" else c for c in titulo)
        bons.append({"id": ident, "titulo": " ".join(titulo.split())[:200], "publicado": publicado})
    return bons


def buscar():
    chave = os.environ.get("YOUTUBE_API_KEY", "").strip()
    fontes = ([("API", lambda: pela_api(chave))] if chave else []) + [("RSS", pelo_rss)]
    for nome, fonte in fontes:
        try:
            videos = limpar(fonte())
            if videos:
                print(f"Fonte: {nome}")
                return sorted(videos, key=lambda v: data(v["publicado"]), reverse=True)[:QUANTOS]
            aviso("warning", f"{nome} não devolveu nenhum vídeo")
        except Exception as e:
            aviso("warning", f"{nome} falhou: {e}")
    return None


def main():
    try:
        with open(ARQUIVO, encoding="utf-8") as f:
            atual = json.load(f)
    except (OSError, ValueError):
        atual = {}
    if not isinstance(atual, dict):
        atual = {}
    agora = datetime.now(timezone.utc)
    conferido = data(atual.get("conferido"))

    novos = buscar()
    if not novos:
        # alerta cerca de uma vez por dia, para não encher o e-mail a cada meia hora
        if conferido is None or (agora - conferido >= ATRASO and (agora - conferido) % timedelta(days=1) < timedelta(hours=1)):
            aviso("error", "O YouTube não responde há dias. A página vai passar a mostrar o player do YouTube.")
            sys.exit(1)
        aviso("warning", "O YouTube não respondeu desta vez; fica o que já estava.")
        return

    def resumo(videos):
        return [(v.get("id"), v.get("titulo")) for v in videos if isinstance(v, dict)]

    anteriores = atual.get("videos") if isinstance(atual.get("videos"), list) else []
    ultimo = f"{novos[0]['titulo']} ({novos[0]['id']})"
    # sem vídeo novo, ainda grava de vez em quando para a página saber que o robô está vivo
    if resumo(novos) == resumo(anteriores) and conferido and agora - conferido < SINAL_DE_VIDA:
        aviso("notice", f"Nada mudou. Último vídeo: {ultimo}")
        return

    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump({"conferido": agora.strftime("%Y-%m-%dT%H:%M:%SZ"), "videos": novos}, f, ensure_ascii=False, indent=2)
        f.write("\n")
    aviso("notice", f"Atualizado. Último vídeo: {ultimo}")


if __name__ == "__main__":
    main()
