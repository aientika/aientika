# Spec — <título>

**Fecha:** AAAA-MM-DD
**Estado:** BORRADOR | APROBADA (<persona>, <fecha>) | EN PROGRESO | CERRADA (<fecha>)
**Responsable:** <persona de docs/reglas/responsables.txt>
**Tamaño:** ficha (arreglo chico) | completa (BD, dinero, textos legales, citas, seguridad, trabajo entre sesiones)

> Ficha: basta con Estado, Problema, Solución, Componentes que no se tocan y Criterios.

## Cumplimiento constitucional

- Artículos de la `CONSTITUTION.md` (o reglas del `CLAUDE.md`) que aplican y cómo se cumplen.
- Si choca con alguno: dilo aquí y no sigas sin el OK del responsable del proyecto.

## Problema

Qué pasa hoy, con evidencia (archivo:línea, log, caso real).

## Solución propuesta

Qué se va a hacer y por qué esta opción y no otra.

## Componentes afectados

- **Backend / lógica:**
- **Interfaz:**
- **Datos / base de datos / contratos:**
- **Componentes que NO se tocan:** (lista explícita; protege de cambios colaterales)

## Archivos afectados

| Archivo | Cambio |
|---|---|
| | |

## Criterios de aceptación

- [ ] Criterio verificable 1, con la prueba que lo cubre.
- [ ] Control positivo: la prueba falla sin el cambio y pasa con él.
- [ ] Q1 en verde: secretos, línea `Responsable:` en los commits que tocan código.

## Tipo y riesgo

- **Tipo:** funcionalidad | arreglo | refactor | infraestructura | documentación
- **Riesgo:** bajo | medio | alto, y por qué.
- **Promoción:** staging → validación humana (guion de 5 minutos o «validó: nadie») → prod.

## Notas

