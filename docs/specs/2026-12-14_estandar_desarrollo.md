# Spec — Estándar de desarrollo común (controles Q1)

**Fecha:** 2026-12-14
**Estado:** BORRADOR — espera el OK del responsable del proyecto.
**Responsable:** Alejandro Herrera
**Tamaño:** completa (cambia el proceso de todo el repo)

## Cumplimiento constitucional

- 7.1 (spec antes que código, control positivo): esta spec va antes del cambio y las pruebas traen su control positivo.
- 6.3 (`/version`): no cambia.

## Problema

El repo no tiene CI, ni escaneo automático de secretos, ni registro de qué persona aceptó cada cambio de código, ni
plantilla de spec. Los demás repos de agentes del autor adoptan el mismo estándar.

## Solución propuesta

Kit común de Q1: `scripts/check-secrets.sh`, `scripts/verificar_responsable.py`, `scripts/instalar_hooks.sh`,
`docs/reglas/` (responsables y rutas de código), `.github/workflows/estandar.yml`, `docs/specs/_TEMPLATE.md` y el estándar
escrito en `docs/metodologia/ESTANDAR_DESARROLLO.md`.

## Componentes afectados

- **Backend / lógica:** ninguno (`src/` no cambia).
- **Interfaz:** ninguna.
- **Datos / base de datos / contratos:** ninguno.
- **Componentes que NO se tocan:** `src/`, `scripts/deploy_conector.sh`, `Dockerfile.conector`, `requirements-conector.txt`,
  las pruebas existentes.

## Archivos afectados

| Archivo | Cambio |
|---|---|
| `scripts/check-secrets.sh`, `scripts/verificar_responsable.py`, `scripts/instalar_hooks.sh` | nuevos |
| `tests/unit/test_check_secrets.py`, `tests/unit/test_verificar_responsable.py` | nuevos |
| `docs/reglas/responsables.txt`, `docs/reglas/rutas_codigo.txt` | nuevos |
| `.github/workflows/estandar.yml` | nuevo |
| `docs/specs/_TEMPLATE.md`, `docs/metodologia/ESTANDAR_DESARROLLO.md`, esta spec | nuevos |

## Criterios de aceptación

- [ ] Las 29 pruebas de los dos controles pasan.
- [ ] Control positivo: 3 de las 5 pruebas de secretos fallan contra un escaneo que solo mira el índice.
- [ ] `estandar.yml` en verde sobre este mismo cambio.

## Tipo y riesgo

- **Tipo:** infraestructura
- **Riesgo:** bajo.
- **Promoción:** no hay despliegue.

## Notas

Pendiente para specs propias: que el CI corra la suite de `tests/` y que el despliegue pase por staging.
