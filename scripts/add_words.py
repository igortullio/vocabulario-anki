#!/usr/bin/env python3
"""Acrescenta palavras a src/data/words.csv, sem repetir as que já existem.

Uso: python scripts/add_words.py novas.json

novas.json é uma lista de objetos com palavra, significado, exemplo, livro e
capitulo (dica é opcional). Se a palavra já existe, só o capítulo é acrescentado
(quando é do mesmo livro); o card dela não muda de texto.
"""
import csv
import json
import sys
from pathlib import Path

CSV = Path(__file__).resolve().parent.parent / "src" / "data" / "words.csv"
REQUIRED = ("palavra", "significado", "exemplo", "livro", "capitulo")


def main():
    new = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    raw = CSV.read_bytes()
    with CSV.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns, rows = reader.fieldnames, list(reader)
    known = {r["palavra"].strip().casefold(): r for r in rows}

    added, updated, skipped = [], [], []
    for item in new:
        item = {k: str(v).strip() for k, v in item.items()}
        missing = [k for k in REQUIRED if not item.get(k)]
        if missing:
            raise SystemExit(f"Faltam campos em {item.get('palavra', item)}: {', '.join(missing)}")
        word, chapter = item["palavra"], item["capitulo"]
        row = known.get(word.casefold())
        if row is None:
            row = dict.fromkeys(columns, "")
            row.update(palavra=word, significado=item["significado"], exemplo=item["exemplo"],
                       dica=item.get("dica", ""), livro=item["livro"], capitulos=chapter)
            rows.append(row)
            known[word.casefold()] = row
            added.append(word)
        elif row["livro"] == item["livro"] and chapter not in row["capitulos"].split(";"):
            row["capitulos"] = ";".join(filter(None, [row["capitulos"], chapter]))
            updated.append(word)
        else:
            skipped.append(word)

    with CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, columns, lineterminator="\r\n" if b"\r\n" in raw else "\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Novas ({len(added)}): {', '.join(added) or '-'}")
    print(f"Capítulo acrescentado ({len(updated)}): {', '.join(updated) or '-'}")
    print(f"Já existiam ({len(skipped)}): {', '.join(skipped) or '-'}")


if __name__ == "__main__":
    main()
