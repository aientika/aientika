# Estándar de desarrollo de los agentes — versión 1.0 (14/12/2026)

**Estado:** borrador. Este archivo es igual en todos los repos de agentes del autor, salvo la última sección
(«Estado de este repo»).

**Precedencia:** `CONSTITUTION.md` > este estándar > specs > contratos > código. Si algo de aquí choca con la
Constitution, gana la Constitution y se anota como propuesta de mejora del estándar.

## 1. Ciclo de trabajo (SDD)

```
Constitution → Spec → Contrato → Plan → Tareas → Código → Pruebas → Staging → Validación humana → Prod
```

- **Spec antes que código**, en `docs/specs/AAAA-MM-DD_<slug>.md`, con la plantilla `docs/specs/_TEMPLATE.md`.
  Tamaño según el cambio: una ficha de 5 líneas para un arreglo chico; la spec completa para base de datos,
  dinero, textos legales, citas, seguridad o trabajo entre sesiones.
- **Secciones mínimas de toda spec:** Estado, Cumplimiento constitucional, Problema, Solución propuesta, Componentes
  afectados (y los que **no** se tocan), Criterios de aceptación con su control positivo, Tipo y riesgo.
- **El campo Estado es obligatorio:** BORRADOR, APROBADA, EN PROGRESO o CERRADA (con fecha).
- **Contrato antes de un endpoint o de trabajo en paralelo** (`docs/contracts/<dominio>.v<N>.json`); un contrato en
  uso no se edita, se crea `vN+1`.
- **Un cambio de conducta lleva una prueba que falla sin el arreglo y pasa con él**.

## 2. Q1 — Compuerta determinista (obligatoria en todo repo)

| Control | Cómo se cumple | Dónde corre |
|---|---|---|
| **Secretos** | `scripts/check-secrets.sh` (índice) y `--rango BASE..HEAD` (lo que trae un PR) | Hook `pre-commit` y CI de cada PR |
| **Responsable humano (A3)** | Todo commit que toca código lleva `Responsable: <persona>, <dd/mm/aaaa>, «<cita>»`, con una persona de `docs/reglas/responsables.txt`. Una IA propone; nunca es responsable. Qué es «código» lo dice `docs/reglas/rutas_codigo.txt` | Hook `commit-msg` (`bash scripts/instalar_hooks.sh`), CI de cada PR y paso a prod |
| **Suite ligada al commit** | Nivel 1 o más: la suite corre en CI sobre el mismo sha que se despliega, y prod no sale sin ella en verde | CI y flujo de prod |
| **Detectores** | Cada control trae su prueba con control positivo | CI |

`sin responsable (espera OK)` es un estado válido mientras el PR espera; frena la salida a prod.

## 3. Una sola línea de verdad 

- Todo lo que corre en prod está en la rama principal. Un hotfix sale del commit de prod y vuelve a la rama principal
  antes de cerrar la sesión.
- Las reglas y los pendientes vigentes son los de la rama principal.
- Cada entorno muestra su versión (`/version` o equivalente) con versión, sha y entorno.

## 4. Promoción

Staging → validación humana del responsable (guion de cinco minutos para lo visible; «validó: nadie» para lo invisible, A7
y A8) → prod, en canario donde el proyecto lo tenga. Antes de prod se declara qué commit va, qué gana, qué pierde y
qué vio o no vio el responsable. Ningún deploy sin staging, salvo decisión expresa del responsable.

## 5. Q2 a Q4 (definidos en el marco, todavía no construidos)

- **Q2:** revisor independiente en encierro, sobre el sha candidato.
- **Q3:** escenarios por resultado contra staging o un arnés local.
- **Q4:** paquete de una página para el responsable.

Cada repo los adopta cuando exista su kit común.

## 6. Niveles

| Nivel | Proyecto | Obligatorio |
|---|---|---|
| 0 | Sin suite en CI | Q1 sin suite (secretos y responsable), spec con Estado |
| 1 | Con suite | Lo anterior más la suite ligada al sha |
| 2 | Con staging y cuenta de QA | Lo anterior más el flujo staging → validación → prod |

## 7. Cómo se mejora

Quien vea cómo mejorar el estándar lo escribe como propuesta (archivo aparte, sin tocar este) y la acepta el
responsable del proyecto. Al aceptarse, se sube la versión aquí y en todos los repos.

## Estado de este repo

(Sección propia de cada repo; se actualiza al cambiar el nivel o al cerrar una brecha.)

**Repo:** `aientika/aientika` (conector público) · **Nivel:** 1 sin CI todavía · **Revisado:** 14/12/2026

| Pieza | Estado |
|---|---|
| Constitution (7.1: spec antes que código; 6.3: `/version`) | Cumple |
| Plantilla de spec y carpeta `docs/specs/` | Desde este cambio |
| Q1 secretos | Desde este cambio: hook local y CI por rango |
| Q1 responsable | Desde este cambio: hook local y CI de cada PR |
| Q1 suite ligada al sha | Falta: hay pruebas en `tests/`, pero el CI aún no las corre ni el despliegue las exige |
| `/version` | Cumple |
| Staging → validación → prod | Falta: `scripts/deploy_conector.sh` despliega directo, sin staging |
| Dependencias | Cumple: `requirements-conector.txt` con versiones fijas y hashes |
