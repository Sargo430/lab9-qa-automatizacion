# Lab 9 — Automatización de Pruebas y Gestión de Defectos

**Asignatura:** Especialidad I: Calidad de Software  
**Carrera:** Ingeniería Civil Informática — Universidad Autónoma de Chile  

---

## Resultados de la suite de pruebas

```
24 passed  ·  0 failed  ·  Coverage 100 %  (umbral ≥ 80 % ✅)
6 BDD scenarios passed  ·  26 steps passed
```

---

## Preguntas del laboratorio

### Tarea 4 — Cobertura de código

#### (k) ¿Qué líneas quedaron sin cubrir al ejecutar el primer reporte? ¿Por qué?

En el **primer reporte** (antes de agregar tests adicionales) las líneas no cubiertas eran:

| Módulo | Líneas sin cubrir | Motivo |
|---|---|---|
| `app/carrito.py` | `raise ValueError(...)` (precio negativo) | No había test que pasara un precio negativo. |
| `app/pagos.py` | `raise ValueError(...)` (monto ≤ 0) | No había test que verificara ese caso borde. |

El motivo general es que los tests iniciales solo cubrían el **camino feliz** (_happy path_). Las ramas de validación de errores quedan sin ejecutar hasta que se agregan casos de prueba que los activen deliberadamente.

#### (l) ¿Significa cobertura 100 % que el software no tiene bugs? Justifica con un ejemplo concreto del laboratorio.

**No.** La cobertura mide qué líneas se *ejecutaron*, no si la lógica es *correcta*.

Ejemplo concreto: en la versión original de `app/descuentos.py` el test parametrizado `test_calcular_descuento[0-PROMO10-0.0]` pasaba porque `0 * 0.10 == 0`, alcanzando esa línea. La cobertura de esa línea era 100 %, pero el **algoritmo** era incorrecto (`total * porcentaje` en vez de `total - total * porcentaje`). Los demás casos del mismo test fallaban porque el resultado era incorrecto, no porque faltara cobertura.  
Conclusión: la cobertura es una condición **necesaria pero no suficiente** para la ausencia de defectos. Lo que detecta los bugs son las **aserciones** (valores esperados correctos), no la mera ejecución.

---

### Tarea 5 — Gestión de defectos

#### (o) ¿Cuál fue la severidad asignada a cada bug? Justifica tu decisión.

| Bug ID | Descripción | Severidad | Justificación |
|---|---|---|---|
| BUG-LAB9-001 | `calcular_descuento` retorna `total * porcentaje` en vez de `total - total * porcentaje` | **HIGH** | Produce precios erróneos visibles al usuario en cada transacción con descuento; impacto directo en ingresos y experiencia de compra. |
| BUG-LAB9-002 | Falta validación de `total < 0`; no lanza `ValueError` | **MEDIUM** | Permite entradas inválidas que podrían causar cálculos sin sentido, pero no produce un resultado incorrecto visible en el flujo normal de compra (los totales de carrito siempre son ≥ 0). |

#### (p) ¿En qué se diferencia la severidad de la prioridad? Da un ejemplo donde ambas sean distintas.

- **Severidad** (impacto técnico): mide el daño que el defecto causa en el sistema si no se corrige. Es una propiedad del bug en sí.  
- **Prioridad** (urgencia de negocio): mide con qué rapidez debe corregirse según el contexto del negocio. La define el product owner o el equipo.

**Ejemplo donde ambas divergen:**  
Un bug que hace que el logo de la empresa aparezca pixelado en la pantalla de inicio puede tener:
- **Severidad BAJA** — no rompe ninguna funcionalidad ni causa pérdida de datos.  
- **Prioridad ALTA** — el CEO exige que esté corregido antes del lanzamiento de marketing mañana.

En el laboratorio, BUG-LAB9-001 tiene **severidad HIGH** (cálculo incorrecto) y también **prioridad P2 alta** porque afecta ventas activas. Pero si el sistema estuviera en modo mantenimiento sin usuarios activos, la prioridad podría bajarse a P3 sin cambiar la severidad.

---

## Bugs documentados (GitHub Issues)

### BUG-LAB9-001 — Fórmula incorrecta en `calcular_descuento`

```
Módulo afectado : app/descuentos.py
Severidad       : HIGH
Prioridad       : P2

Pasos para reproducir:
  1. calcular_descuento(100, 'PROMO10')
  2. Observar el resultado

Resultado actual  : 10.0  (retorna total * porcentaje)
Resultado esperado: 90.0  (debe retornar total - total * porcentaje)

Test que detectó  : test_calcular_descuento[100-PROMO10-90.0]
Fix aplicado      : cambiar `return total * porcentaje`
                    por    `return total - (total * porcentaje)`
Estado            : CLOSED  (Fix #1)
```

### BUG-LAB9-002 — Falta validación de total negativo

```
Módulo afectado : app/descuentos.py
Severidad       : MEDIUM
Prioridad       : P3

Pasos para reproducir:
  1. calcular_descuento(-50, 'PROMO10')
  2. Observar que no se lanza ValueError

Resultado actual  : retorna -5.0 sin error
Resultado esperado: lanza ValueError('El total no puede ser negativo')

Test que detectó  : test_descuento_no_acepta_total_negativo
Fix aplicado      : agregar guard `if total < 0: raise ValueError(...)`
                    al inicio de la función
Estado            : CLOSED  (Fix #1)
```

---

## Estructura del proyecto

```
lab9-qa-automatizacion/
├── app/
│   ├── __init__.py
│   ├── carrito.py          ← código SUT (sin bugs)
│   ├── descuentos.py       ← código corregido (2 bugs eliminados)
│   └── pagos.py
├── tests/
│   ├── conftest.py         ← fixtures compartidas
│   ├── test_carrito.py     ← 8 tests unitarios (5 requeridos + 3 extra)
│   ├── test_descuentos.py  ← 9 tests @parametrize
│   └── test_pagos.py       ← 7 tests con mocking
├── features/
│   ├── carrito.feature     ← 6 escenarios Gherkin
│   └── steps/
│       └── carrito_steps.py
├── .github/workflows/
│   └── quality.yml         ← CI/CD GitHub Actions (BONUS)
├── coverage.xml
├── README.md
└── requirements.txt
```

## Herramientas utilizadas y justificación

| Herramienta | Criterio de selección |
|---|---|
| **pytest** | Ecosistema estándar de Python; fixtures declarativas, `@parametrize` nativo, plugins `cov`/`mock` integrados, compatible con CI/CD. |
| **pytest-cov** | Integración directa con pytest; genera XML compatible con SonarQube y GitHub Actions; flag `--cov-fail-under` bloquea merges bajo umbral. |
| **behave** | BDD en Gherkin para Python; permite que stakeholders no técnicos validen escenarios; `Scenario Outline` elimina duplicación. |
| **unittest.mock** | Incluida en la stdlib de Python (sin dependencia extra); `MagicMock` cubre Stub, Mock y Spy en una sola API. |
| **GitHub Actions** | CI/CD nativo de GitHub, sin configuración de servidor; YAML declarativo; badge de estado visible en el repositorio. |
