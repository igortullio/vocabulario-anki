#!/bin/bash
# Liga a sincronização automática com o Anki neste Mac (a cada 15 minutos).
# Uso: ./scripts/install_mac.sh            instala ou atualiza
#      ./scripts/install_mac.sh --remove   desliga
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LABEL="com.igortullio.anki-portuguese-vocabulary"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
LOG="$HOME/Library/Logs/anki-portuguese-vocabulary.log"

launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
if [ "${1:-}" = "--remove" ]; then
  rm -f "$PLIST"
  echo "Sincronização desligada."
  exit 0
fi

python3 -m venv "$ROOT/.venv"
"$ROOT/.venv/bin/pip" install --quiet -r "$ROOT/requirements.txt"

mkdir -p "$(dirname "$PLIST")" "$(dirname "$LOG")"
"$ROOT/.venv/bin/python" - "$PLIST" "$LABEL" "$ROOT" "$LOG" <<'PY'
import plistlib, sys
path, label, root, log = sys.argv[1:]
with open(path, "wb") as f:
    plistlib.dump({
        "Label": label,
        "ProgramArguments": [f"{root}/.venv/bin/python", f"{root}/scripts/sync_anki.py"],
        "EnvironmentVariables": {"PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"},
        "StartInterval": 900,
        "RunAtLoad": True,
        "StandardOutPath": log,
        "StandardErrorPath": log,
    }, f)
PY
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "Pronto. A cada 15 minutos o Mac procura palavras novas e manda para o Anki, se ele estiver aberto."
echo "Registro: $LOG"
