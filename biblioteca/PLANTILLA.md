---
# Plantilla de ficha de la biblioteca de HQ (propuesta de Claude Code, F2-01 paso 2).
# Una ficha por módulo, en biblioteca/fichas/modulo-NN.md (NN con dos cifras).
# Se escribe en español. Sin texto literal del curso: todo es resumen propio.
modulo: 0                 # número del módulo del curso (1-62)
titulo: ""                # título del módulo, tal como lo da el curso
nivel: ""                 # beginner | intermediate | advanced | expert
parte: ""                 # bloque del curso dentro del nivel (texto libre)
url: ""                   # página del módulo en el curso
prioridad: C              # A | B | C (lote A = A)
para: []                  # lista de: motor, riesgo, estrategias, ejecucion, reportes, opciones, largo_plazo
requiere: []              # módulos previos, por número: [1, 7]
archivos: []              # los .py del módulo, por nombre: [example.py, solution_1.py]
leido: 2026-11-29         # fecha en que Claude leyó el módulo (AAAA-MM-DD)
---

# Módulo NN — Título

## Idea central
Dos a cinco frases: qué enseña el módulo y por qué importa.

## Fórmulas
Una fórmula por bloque, en LaTeX entre `$$`. Debajo de cada una, **cada símbolo definido**:

$$r_t = \ln\left(\frac{P_t}{P_{t-1}}\right)$$

- $r_t$: retorno logarítmico del periodo $t$.
- $P_t$: precio al cierre del periodo $t$.

## Reglas prácticas
Viñetas cortas, cada una aplicable tal cual (por ejemplo: "anualizar con √252 solo si los retornos
son casi independientes").

## Errores comunes
Viñetas: el error, por qué engaña y cómo se detecta.

## Qué cambia en HQ
Qué módulo de HQ toca (`motor/`, `consejo/`, reportes…) y qué se haría distinto por este módulo.
Nada de órdenes ni de reglas de riesgo escritas por IA: solo ideas para el motor de backtests.

## Funciones del código del curso que se reutilizan
Una viñeta por función: `archivo.py:funcion` — qué hace, entradas y salida, y si se reutiliza tal
cual o se reescribe en la fase 3.

## Preguntas abiertas
Lo que no quedó claro, lo que hay que probar con datos reales y lo que conecta con otros módulos.
