#!/usr/bin/env bash
# Copyright 2026 the Aientika contributors. Licensed under the Apache License, Version 2.0 (see LICENSE).
#
# Instala los controles Q1 del estandar de desarrollo que corren SOLOS en cada commit
# (docs/metodologia/ESTANDAR_DESARROLLO.md).
#
#   pre-commit:  scripts/check-secrets.sh sobre el indice (R1).
#   commit-msg:  scripts/verificar_responsable.py --mensaje (A3: todo commit que toca codigo
#                nombra a la persona que lo pidio o lo acepto).
#
# Uso:
#   bash scripts/instalar_hooks.sh            # instala
#   bash scripts/instalar_hooks.sh --quitar   # desinstala
#
# Para saltarlo en una emergencia real: `git commit --no-verify`. La segunda capa (el CI del PR)
# revisa igual el rango.

set -euo pipefail

HOOKS_DIR="$(cd "$(git rev-parse --git-common-dir)/hooks" && pwd)"
HOOK="$HOOKS_DIR/pre-commit"
HOOK_MSG="$HOOKS_DIR/commit-msg"
MARCA="Generado por scripts/instalar_hooks.sh (estandar Q1)"

if [[ "${1:-}" == "--quitar" ]]; then
  for h in "$HOOK" "$HOOK_MSG"; do
    if [[ -e "$h" ]] && grep -q "$MARCA" "$h"; then rm -f "$h"; fi
  done
  echo "[hooks] pre-commit y commit-msg del estandar desinstalados."
  exit 0
fi

for h in "$HOOK" "$HOOK_MSG"; do
  if [[ -e "$h" ]] && ! grep -q "$MARCA" "$h" 2>/dev/null; then
    echo "[hooks] ya hay un hook distinto en $h."
    echo "[hooks] revisalo a mano antes de pisarlo; no lo toco."
    exit 1
  fi
done

cat > "$HOOK" <<EOF
#!/usr/bin/env bash
# $MARCA -- no editar a mano.
set -euo pipefail
cd "\$(git rev-parse --show-toplevel)"
if ! bash scripts/check-secrets.sh; then
  echo "[pre-commit] commit BLOQUEADO: credenciales en el indice (R1)."
  exit 1
fi
EOF
chmod +x "$HOOK"

cat > "$HOOK_MSG" <<EOF
#!/usr/bin/env bash
# $MARCA -- no editar a mano.
set -euo pipefail
cd "\$(git rev-parse --show-toplevel)"
PY=""
for c in .venv/Scripts/python .venv/bin/python python3 python; do
  if command -v "\$c" >/dev/null 2>&1 || [[ -x "\$c" ]]; then PY="\$c"; break; fi
done
if [[ -z "\$PY" ]]; then
  echo "[commit-msg] no encuentro Python: no puedo verificar el responsable."
  exit 1
fi
if [[ ! -f scripts/verificar_responsable.py ]]; then
  echo "[commit-msg] esta rama no tiene scripts/verificar_responsable.py: no se verifica."
  exit 0
fi
"\$PY" scripts/verificar_responsable.py --mensaje "\$1"
EOF
chmod +x "$HOOK_MSG"

echo "[hooks] pre-commit instalado en $HOOK (check-secrets, R1)"
echo "[hooks] commit-msg instalado en $HOOK_MSG (verificar_responsable.py --mensaje, A3)"
