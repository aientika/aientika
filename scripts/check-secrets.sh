#!/usr/bin/env bash
# Copyright 2026 the Aientika contributors. Licensed under the Apache License, Version 2.0 (see LICENSE).
# Pieza Q1 del estandar de desarrollo (R1): aborta si detecta secretos hardcoded.
#
# Dos modos:
#   bash scripts/check-secrets.sh                  # hook pre-commit: revisa lo que esta en el INDICE
#   bash scripts/check-secrets.sh --rango A..B     # CI: revisa lo que AGREGAN los commits A..B
#
# Por que el modo --rango (14/12/2026): en el CI no hay nada en el indice, asi que el modo de hook
# salia con 0 sin revisar nada. Un control que siempre da verde no es un control (R63).
# Falla con exit 1 si encuentra patrones peligrosos; exit 2 si no puede leer el rango.

set -euo pipefail

RANGO=""
if [[ "${1:-}" == "--rango" ]]; then
    RANGO="${2:-}"
    if [[ -z "$RANGO" ]]; then
        echo "[ERROR] --rango necesita BASE..HEAD" >&2
        exit 2
    fi
    if ! git rev-list "$RANGO" >/dev/null 2>&1; then
        echo "[ERROR] NO PUDE VERIFICAR: el rango $RANGO no existe en este clon (clon superficial?)" >&2
        exit 2
    fi
    ARCHIVOS=$(git diff --name-only --diff-filter=ACM "$RANGO")
    diff_de() { git diff "$RANGO" -- "$1" 2>/dev/null; }
else
    ARCHIVOS=$(git diff --cached --name-only --diff-filter=ACM)
    diff_de() { git diff --cached -- "$1" 2>/dev/null; }
fi

if [[ -z "$ARCHIVOS" ]]; then
    [[ -n "$RANGO" ]] && echo "[OK] el rango $RANGO no agrega ni cambia archivos"
    exit 0
fi

FAIL=0
print_fail() {
    echo "[ERROR] $1" >&2
    FAIL=1
}

# 1. Archivos prohibidos (.env, service-account, *.pem, *.key)
while IFS= read -r f; do
    case "$f" in
        .env|.env.*|*/.env|*/.env.*)
            case "$f" in *.env.example|.env.example) ;; *) print_fail "Archivo de secretos: $f" ;; esac ;;
        *service-account*.json|*credentials*.json|*gcp-key*.json) print_fail "Credencial GCP: $f" ;;
        *.pem|*.key) print_fail "Certificado/key: $f" ;;
    esac
done <<< "$ARCHIVOS"

# 2. Patrones de secretos en lo que se AGREGA (solo archivos de codigo y configuracion, no docs)
PATTERNS=(
    'DB_PASSWORD\s*=\s*["\047][^"\047${}]+["\047]'
    'API_KEY\s*=\s*["\047][^"\047${}]+["\047]'
    'SECRET_KEY\s*=\s*["\047][^"\047${}]+["\047]'
    'sk-ant-[a-zA-Z0-9_-]{20,}'
    'AIza[0-9A-Za-z_-]{35}'
    'ghp_[A-Za-z0-9]{36}'
    '-----BEGIN [A-Z ]*PRIVATE KEY-----'
    '"type":\s*"service_account"'
)

while IFS= read -r f; do
    case "$f" in
        *.py|*.js|*.ts|*.json|*.yaml|*.yml|*.toml|*.sh|*.ps1|*.html|*.j2|*.gs|*.ini|*.cfg)
            AGREGADO=$(diff_de "$f" | grep -E '^\+' | grep -vE '^\+\+\+ ' || true)
            [[ -z "$AGREGADO" ]] && continue
            for pat in "${PATTERNS[@]}"; do
                if grep -E -- "$pat" <<< "$AGREGADO" >/dev/null; then
                    print_fail "Posible secreto en $f (patron: $pat)"
                fi
            done
            ;;
    esac
done <<< "$ARCHIVOS"

if [[ $FAIL -ne 0 ]]; then
    echo "" >&2
    echo "ABORTADO. Resuelve los problemas arriba o usa Secret Manager (R1)." >&2
    exit 1
fi

[[ -n "$RANGO" ]] && echo "[OK] sin secretos en lo que agrega $RANGO"
exit 0
