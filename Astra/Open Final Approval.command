#!/bin/zsh
cd "${0:A:h}" || exit 1
PY="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python"
if [[ ! -x "$PY" ]]; then PY="$(command -v python3)"; fi
if curl -fsS --max-time 2 http://127.0.0.1:8764/board | grep -q '"archive": true'; then
  open http://127.0.0.1:8764
else
  "$PY" dashboard/server.py approved-35 --open
fi
