#!/usr/bin/env python3
"""Manda as palavras novas do repositório para o Anki aberto neste computador.

Uso: python scripts/sync_anki.py            # git pull + importa se algo mudou
     python scripts/sync_anki.py --force    # importa mesmo sem mudança
     python scripts/sync_anki.py --no-pull  # não atualiza o repositório antes

Precisa do Anki aberto com o add-on AnkiConnect (código 2055492159). Com o Anki
fechado, não faz nada e tenta de novo na próxima vez.
"""
import argparse
import collections
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "build" / ".ultima_sincronizacao"
URL = os.environ.get("ANKICONNECT_URL", "http://127.0.0.1:8765")


QUERY = '"note:Vocabulário"'


class AnkiClosed(Exception):
    pass


def log(text):
    print(time.strftime("%Y-%m-%d %H:%M:%S"), text, flush=True)


def anki(action, timeout=180, **params):
    body = json.dumps({"action": action, "version": 6, "params": params}).encode()
    request = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
    # Sem proxy: o AnkiConnect é sempre local.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=timeout) as response:
            reply = json.load(response)
    except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
        raise AnkiClosed(str(e)) from e
    if reply["error"]:
        raise RuntimeError(f"AnkiConnect, {action}: {reply['error']}")
    return reply["result"]


def fingerprint():
    """Muda quando muda qualquer coisa que entra no baralho."""
    h = hashlib.sha256()
    files = [ROOT / "scripts" / "build.py"]
    files += sorted(p for p in (ROOT / "src").rglob("*") if p.is_file() and not p.name.startswith("."))
    for path in files:
        h.update(str(path.relative_to(ROOT)).encode() + b"\0" + path.read_bytes() + b"\0")
    return h.hexdigest()


def current_deck():
    """O baralho em que está a maioria dos cards (pode ter outro nome ou ter sido movido)."""
    cards = anki("findCards", query=QUERY)
    decks = collections.Counter({name: len(ids) for name, ids in anki("getDecks", cards=cards).items()})
    return decks.most_common(1)[0][0] if decks else ""


def anki_sync(when):
    """Sincroniza com o AnkiWeb. Uma falha aqui (sem internet, sem login) não perde os cards."""
    try:
        anki("sync")
        return True
    except RuntimeError as e:
        log(f"Aviso: o AnkiWeb não sincronizou {when} ({e}).")
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--no-pull", action="store_true")
    args = parser.parse_args()

    if not args.no_pull:
        pull = subprocess.run(["git", "-C", str(ROOT), "pull", "--ff-only", "--quiet"],
                              capture_output=True, text=True)
        if pull.returncode:
            log(f"Aviso: git pull falhou, sigo com a versão local. {pull.stderr.strip()}")

    current = fingerprint()
    if not args.force and STATE.exists() and STATE.read_text().strip() == current:
        return 0  # nada novo

    try:
        anki("version", timeout=10)
    except AnkiClosed:
        log("Há novidades, mas o Anki está fechado. Tento de novo depois.")
        return 0

    anki_sync("antes de importar")  # traz primeiro as revisões feitas no celular
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")], check=True,
                   stdout=subprocess.DEVNULL, env={**os.environ, "ANKI_DECK": current_deck()})
    before = len(anki("findNotes", query=QUERY))
    if not anki("importPackage", path=str(ROOT / "build" / "Vocabulario.apkg")):
        raise RuntimeError("O Anki recusou o arquivo.")
    after = len(anki("findNotes", query=QUERY))
    synced = anki_sync("depois de importar")

    STATE.write_text(current)
    log(f"{after - before} palavras novas, {after} no total."
        + (" Enviado ao AnkiWeb." if synced else ""))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (AnkiClosed, RuntimeError, subprocess.CalledProcessError) as e:
        log(f"Erro: {e}")
        sys.exit(1)
