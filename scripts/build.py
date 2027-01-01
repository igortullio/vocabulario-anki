#!/usr/bin/env python3
"""Gera build/Vocabulario.apkg a partir de src/data/words.csv.

Uso: python scripts/build.py
"""
import csv
import html
import os
import random
from pathlib import Path

import genanki

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
BUILD = ROOT / "build"

# IDs fixos: importar uma versão nova atualiza os cards em vez de duplicar.
MODEL_ID = 1734700002
DECK_ID = 1734700101
# O nome do baralho. A sincronização passa aqui o baralho em que os cards já estão no Anki.
DECK_NAME = os.environ.get("ANKI_DECK") or "Português"
DESCRIPTION = ("Palavras incomuns do português. Fotos: Wikimedia Commons; autor e licença de cada uma em "
               "https://github.com/igortullio/anki-portuguese-vocabulary/blob/main/src/data/credits.csv")
# Dica e Crédito ficam guardados na nota, mas não aparecem no card.
# Não mude esta lista: o Anki trataria como outro tipo de nota.
FIELDS = ["Palavra", "Significado", "Exemplo", "Dica", "Imagem", "Crédito"]


def template(name):
    return (SRC / "templates" / name).read_text(encoding="utf-8")


class WordNote(genanki.Note):
    @property
    def guid(self):
        return genanki.guid_for("vocabulario", self.fields[0])


def tag(text):
    return "".join(ch for ch in text.replace(" ", "_") if ch.isalnum() or ch in "_-")


def main():
    model = genanki.Model(
        MODEL_ID, "Vocabulário",
        fields=[{"name": f} for f in FIELDS],
        templates=[{"name": "Palavra → Significado",
                    "qfmt": template("front.html"), "afmt": template("back.html")}],
        css=template("style.css"),
    )
    deck = genanki.Deck(DECK_ID, DECK_NAME, DESCRIPTION)
    with (SRC / "data" / "words.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    credits = {}
    cpath = SRC / "data" / "credits.csv"
    if cpath.exists():
        with cpath.open(encoding="utf-8") as f:
            for c in csv.DictReader(f):
                credits[c["arquivo"]] = f'Foto: {c["autor"] or "autor desconhecido"}, {c["licenca"]}, Wikimedia Commons'

    seen, media = set(), []
    for r in rows:
        word = r["palavra"].strip()
        if word in seen:
            raise SystemExit(f"Palavra repetida: {word}")
        seen.add(word)
        img = ""
        if r["imagem"]:
            path = SRC / "media" / r["imagem"]
            if not path.exists():
                raise SystemExit(f"Imagem não encontrada: {path}")
            img = f'<img src="{path.name}">'
            if str(path) not in media:
                media.append(str(path))
        tags = []
        if r["livro"]:
            tags.append("Livro::" + tag(r["livro"]))
            for c in r["capitulos"].split(";"):
                c = c.strip()
                if c:
                    tags.append(f"Livro::{tag(r['livro'])}::Cap::" + (c.zfill(2) if c.isdigit() else tag(c)))
        deck.add_note(WordNote(model=model, tags=tags, fields=[
            html.escape(word), html.escape(r["significado"]), html.escape(r["exemplo"]),
            html.escape(r["dica"]), img, html.escape(credits.get(r["imagem"], ""))]))

    # Ordem aleatória fixa (a mesma em todo build).
    random.Random(42).shuffle(deck.notes)
    BUILD.mkdir(exist_ok=True)
    out = BUILD / "Vocabulario.apkg"
    pkg = genanki.Package(deck)
    pkg.media_files = media
    pkg.write_to_file(out)
    print(f"{out}: {len(deck.notes)} palavras, {len(media)} imagens")


if __name__ == "__main__":
    main()
