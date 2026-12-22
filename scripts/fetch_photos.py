#!/usr/bin/env python3
"""Troca o ícone de palavras concretas pela foto principal do artigo da Wikipédia.

Uso: python scripts/fetch_photos.py

Para cada linha de src/data/photos.csv (palavra, artigo da Wikipédia em inglês),
baixa a imagem principal do artigo (de Wikimedia Commons), salva em
src/media/foto_<n>.jpg, aponta a coluna `imagem` de words.csv para ela e grava
autor e licença em src/data/credits.csv.
Linhas com a coluna `foto` preenchida já foram baixadas e são puladas;
`-` marca uma foto recusada na revisão (a palavra fica com o ícone).
"""
import csv, re, time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
DATA, MEDIA = ROOT / "src" / "data", ROOT / "src" / "media"
S = requests.Session()
S.headers["User-Agent"] = "VocabularioAnki/1.0 (https://github.com/igortullio/vocabulario-anki)"


def get(url, params=None):
    for i in range(6):
        r = S.get(url, params=params, timeout=30)
        if r.status_code == 200:
            return r
        time.sleep(10 * (i + 1))
    r.raise_for_status()


def clean(html):
    return re.sub(r"<[^>]+>", "", html or "").strip()


def read(name):
    with (DATA / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, rows, fields):
    with (DATA / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main():
    photos = read("photos.csv")
    words = read("words.csv")
    by_word = {w["palavra"]: w for w in words}
    credits_path = DATA / "credits.csv"
    credits = read("credits.csv") if credits_path.exists() else []
    for n, p in enumerate(photos, 1):
        if p["foto"] or not p["artigo"]:
            continue
        r = get("https://en.wikipedia.org/w/api.php", {"action": "query", "format": "json", "redirects": 1,
                "titles": p["artigo"], "prop": "pageimages", "piprop": "name"}).json()
        page = next(iter(r["query"]["pages"].values()))
        if "pageimage" not in page:
            print("sem imagem:", p["palavra"]); continue
        fn = page["pageimage"]
        m = get("https://commons.wikimedia.org/w/api.php", {"action": "query", "format": "json",
                "titles": "File:" + fn, "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 500}).json()
        info = next(iter(m["query"]["pages"].values())).get("imageinfo")
        if not info:
            print("fora do Commons:", p["palavra"], fn); continue
        info = info[0]; md = info["extmetadata"]
        ext = info["thumburl"].rsplit(".", 1)[-1].lower()
        ext = ext if ext in ("jpg", "jpeg", "png", "webp", "gif") else "jpg"
        name = f"foto_{n:03d}.{ext}"
        (MEDIA / name).write_bytes(get(info["thumburl"]).content)
        p["foto"] = name
        by_word[p["palavra"]]["imagem"] = name
        credits.append({"arquivo": name, "palavra": p["palavra"], "fonte": info["descriptionurl"],
                        "autor": clean(md.get("Artist", {}).get("value")),
                        "licenca": clean(md.get("LicenseShortName", {}).get("value"))})
        print(p["palavra"], "->", fn)
        time.sleep(2)
    write("photos.csv", photos, ["palavra", "artigo", "foto"])
    write("words.csv", words, list(words[0].keys()))
    write("credits.csv", credits, ["arquivo", "palavra", "fonte", "autor", "licenca"])


if __name__ == "__main__":
    main()
