"""Descobre o último vídeo longo do canal e grava em video.json.

Com o segredo YOUTUBE_API_KEY usa a API oficial do YouTube (recomendado).
Sem ele, tenta o feed RSS, que anda instável. Se nada responder, mantém o vídeo anterior.
"""
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

CANAL = "UCNvpIHxl9rKaSF9O1Ao5nsQ"   # @canalaquelescaras
LONGOS = "UULF" + CANAL[2:]          # playlist só de vídeos longos (sem Shorts)
ARQUIVO = os.environ.get("ARQUIVO", "video.json")


def baixar(url, tentativas=3):
    erro = None
    for n in range(tentativas):
        try:
            pedido = urllib.request.Request(url, headers={"User-Agent": "pagina-de-links/1.0"})
            with urllib.request.urlopen(pedido, timeout=20) as resposta:
                return resposta.read()
        except Exception as e:
            erro = e
            time.sleep(3 * (n + 1))
    raise erro


def api(caminho, **parametros):
    return json.loads(baixar(f"https://www.googleapis.com/youtube/v3/{caminho}?" + urllib.parse.urlencode(parametros)))["items"]


def lista(chave, playlist, quantos):
    itens = api("playlistItems", part="snippet,contentDetails", playlistId=playlist, maxResults=quantos, key=chave)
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
    detalhes = api("videos", part="contentDetails", id=",".join(v["id"] for v in todos), key=chave)
    longos = {d["id"] for d in detalhes if segundos(d["contentDetails"]["duration"]) > 180}
    return [v for v in todos if v["id"] in longos]


def pelo_rss():
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
    raiz = ET.fromstring(baixar("https://www.youtube.com/feeds/videos.xml?playlist_id=" + LONGOS))
    return [
        {"id": e.findtext("yt:videoId", namespaces=ns), "titulo": e.findtext("a:title", namespaces=ns),
         "publicado": e.findtext("a:published", namespaces=ns)}
        for e in raiz.findall("a:entry", ns)
    ]


def buscar():
    chave = os.environ.get("YOUTUBE_API_KEY", "").strip()
    fontes = ([("API", lambda: pela_api(chave))] if chave else []) + [("RSS", pelo_rss)]
    for nome, fonte in fontes:
        try:
            videos = fonte()
            if videos:
                print(f"Fonte: {nome}")
                return max(videos, key=lambda v: v["publicado"])
            print(f"::warning::{nome} não devolveu nenhum vídeo")
        except Exception as e:
            print(f"::warning::{nome} falhou: {e}")
    return None


def main():
    try:
        with open(ARQUIVO, encoding="utf-8") as f:
            atual = json.load(f)
    except (OSError, ValueError):
        atual = {}

    novo = buscar()
    mudou = bool(novo) and (novo["id"], novo["titulo"]) != (atual.get("id"), atual.get("titulo"))
    if mudou:
        with open(ARQUIVO, "w", encoding="utf-8") as f:
            json.dump(novo, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(f"Novo vídeo: {novo['titulo']} ({novo['id']})")
    else:
        print("Nada mudou.")


if __name__ == "__main__":
    main()
