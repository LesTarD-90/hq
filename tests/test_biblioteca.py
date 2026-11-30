"""Tests de la biblioteca (F2-01): fichas, índice, búsqueda, verificador y que el curso no va a git."""

import subprocess
import textwrap
from pathlib import Path

import pytest

from biblioteca import LOTE_A, RAIZ, codigo, fichas, indice, ruta_curso, verificar

FICHA = """---
modulo: {n}
titulo: "{titulo}"
nivel: intermediate
parte: ""
url: ""
prioridad: {prio}
para: [{para}]
requiere: []
archivos: [example.py]
leido: 2026-11-29
---

# Módulo {n}

## Idea central
{idea}

## Fórmulas
{formulas}

## Reglas prácticas
- una regla

## Errores comunes
- un error

## Qué cambia en HQ
Nada todavía.

## Funciones del código del curso que se reutilizan
- example.py:f

## Preguntas abiertas
Ninguna.
"""


def _ficha(carpeta: Path, n: int, titulo: str, idea: str, prio="A", para="motor", formulas="$$x$$"):
    (carpeta / f"modulo-{n:02d}.md").write_text(
        FICHA.format(n=n, titulo=titulo, idea=idea, prio=prio, para=para, formulas=formulas),
        encoding="utf-8")


def _py(curso: Path, n: int, nombre: str, fuente: str):
    d = curso / f"modulo-{n:02d}"
    d.mkdir(parents=True, exist_ok=True)
    (d / nombre).write_text(textwrap.dedent(fuente), encoding="utf-8")


@pytest.fixture
def biblio(tmp_path):
    raiz = tmp_path / "repo"
    fch = raiz / "biblioteca" / "fichas"
    fch.mkdir(parents=True)
    curso = tmp_path / "curso"
    _ficha(fch, 58, "Is the Backtest Overfit?",
           "El Sharpe deflactado corrige el mejor Sharpe por el número de pruebas.", "A", "motor",
           formulas="$$DSR = \\Phi(z)$$\n- $DSR$: Sharpe deflactado del mejor de muchos intentos.")
    _ficha(fch, 1, "Returns", "El retorno logarítmico se suma en el tiempo; el simple no.",
           "B", "reportes")
    _py(curso, 58, "example.py", '''
        # QuantFinanceToGo, module 58: Is the Backtest Overfit? The lesson program.
        def deflated_sharpe(sr, trials):
            """The deflated Sharpe ratio of the best of many trials."""
            # correct for the number of trials
            return sr - trials
        print(deflated_sharpe(1.0, 2))
        ''')
    _py(curso, 1, "example.py", '''
        # QuantFinanceToGo, module 1: Returns. The lesson program.
        import math
        def log_return(s0, s1):
            # the log return adds up over time
            return math.log(s1 / s0)
        print(log_return(100, 50))
        ''')
    # Una ficha que solo menciona el tema de paso, en una sección corta.
    _ficha(fch, 20, "Luck or Skill", "Habla de suerte. Ver Sharpe deflactado.", "A", "riesgo")
    _py(curso, 10, "solution_2.py", '''
        def g(r):
            # log return
            return r
        ''')
    db = tmp_path / "indice.db"
    r = indice.indexar(destino=db, carpeta_fichas=fch, curso=curso)
    return {"db": db, "resumen": r, "fichas": fch, "curso": curso}


def test_plantilla_tiene_campos_y_secciones():
    texto = (RAIZ / "biblioteca" / "PLANTILLA.md").read_text(encoding="utf-8")
    for campo in fichas.CAMPOS:
        assert f"\n{campo}:" in texto
    for sec in fichas.SECCIONES:
        assert f"\n## {sec}\n" in texto


def test_indexar_cuenta(biblio):
    r = biblio["resumen"]
    assert r["fichas"] == 3 and r["secciones"] == 21
    assert r["archivos"] == 3 and r["funciones"] == 3
    assert r["errores"] == []


def test_buscar_sharpe_deflactado(biblio):
    filas = indice.buscar("Sharpe deflactado", indice=biblio["db"])
    tipos = {(f["tipo"], int(f["modulo"])) for f in filas}
    assert ("ficha", 58) in tipos
    assert ("funcion", 58) in tipos or ("archivo", 58) in tipos
    # La ficha 58 trata el tema; la 20 lo menciona de paso y va después.
    assert filas[0]["tipo"] == "ficha" and int(filas[0]["modulo"]) == 58
    fichas_orden = [int(f["modulo"]) for f in filas if f["tipo"] == "ficha"]
    assert fichas_orden.index(20) > fichas_orden.index(58)


def test_buscar_log_return(biblio):
    filas = indice.buscar("log return", indice=biblio["db"])
    # El módulo 10 también dice "log return", pero el código del módulo de la ficha va antes.
    assert filas[0]["tipo"] == "ficha" and int(filas[0]["modulo"]) == 1
    assert [int(f["modulo"]) for f in filas[:3]] == [1, 1, 1]
    assert 10 in {int(f["modulo"]) for f in filas}
    fn = next(f for f in filas if f["tipo"] == "funcion")
    assert fn["ruta"] == "biblioteca/curso/modulo-01/example.py" and fn["seccion"] == "log_return"


def test_filtros(biblio):
    db = biblio["db"]
    assert {int(f["modulo"]) for f in indice.buscar("sharpe", para="motor", indice=db)} == {58}
    assert indice.buscar("sharpe", para="reportes", indice=db) == []
    assert {int(f["modulo"]) for f in indice.buscar("return", prioridad="b", indice=db)} == {1}
    assert 10 in {int(f["modulo"]) for f in indice.buscar("return", indice=db)}


def test_consulta_rara_no_rompe(biblio):
    for q in ['a"b OR', "NEAR(", "*", "-- ;drop", "ñandú"]:
        indice.buscar(q, indice=biblio["db"])


def test_palabras_vacias_no_cuentan():
    q = indice.consulta_fts("suerte o habilidad de la estrategia", {})
    assert '"o"*' not in q and '"de"*' not in q and '"suerte"*' in q


def test_glosario_en_los_dos_sentidos():
    g = indice.cargar_glosario()
    assert "deflated" in g["deflactado"] and "deflactado" in g["deflated"]
    assert "log" in g["logaritmico"]


def test_ficha_invalida_se_reporta(tmp_path):
    (tmp_path / "modulo-03.md").write_text("---\nmodulo: 4\n---\n", encoding="utf-8")
    lista, errores = fichas.todas(tmp_path)
    assert lista == [] and len(errores) == 1


def test_codigo_por_funcion(tmp_path):
    _py(tmp_path, 7, "example.py", '''
        # module 7
        def bell_cdf(x):
            # area under the bell
            return x
        ''')
    piezas = codigo.todas(tmp_path)
    assert [p.funcion for p in piezas] == ["", "bell_cdf"]
    assert "area under the bell" in piezas[1].texto and piezas[1].linea == 3


# --- Verificador -----------------------------------------------------------------------------

@pytest.fixture
def curso_falso(tmp_path):
    c = tmp_path / "curso"
    _py(c, 1, "example.py", """
        import numpy as np
        rng = np.random.default_rng(7)
        print(rng.normal(size=3).round(6))
        """)
    _py(c, 1, "exercise_1.py", 'print("Exercise 1 is not solved yet. Fill in the lines marked TODO.")\n')
    _py(c, 2, "solution_1.py", "import socket\nsocket.create_connection(('1.1.1.1', 53), 1)\n")
    _py(c, 2, "solution_2.py", "open('salida.txt', 'w').write('x')\n")
    _py(c, 2, "solution_3.py", "import subprocess\nsubprocess.run(['true'])\n")
    _py(c, 3, "solution_1.py", "while True:\n    pass\n")
    _py(c, 3, "exercise_1.py", 'print("ya resuelto")\n')
    return c


def test_verificar_bloquea_y_compara(curso_falso, tmp_path):
    salida = tmp_path / "salida"
    r1 = verificar.verificar(curso=curso_falso, salida=salida, seg=3, exigir_aislamiento=False)
    fallos = {f["archivo"]: f["fallo"] for f in r1["fallos"]}
    assert "modulo-01/example.py" not in fallos
    assert "modulo-01/exercise_1.py" not in fallos
    for bloqueado in ("modulo-02/solution_1.py", "modulo-02/solution_2.py", "modulo-02/solution_3.py"):
        assert bloqueado in fallos and "código" in fallos[bloqueado]
    assert "tiempo" in fallos["modulo-03/solution_1.py"]
    assert "not solved yet" in fallos["modulo-03/exercise_1.py"]
    assert not (curso_falso / "modulo-02" / "salida.txt").exists()

    r2 = verificar.verificar(curso=curso_falso, salida=salida, seg=3, exigir_aislamiento=False)
    assert r2["anterior"] == r1["corrida"]
    ej = next(f for f in r2["archivos"] if f["archivo"] == "modulo-01/example.py")
    assert ej["igual_a_anterior"] is True


def test_verificar_exige_aislamiento(curso_falso, tmp_path, monkeypatch):
    monkeypatch.setattr(verificar, "red_aislada", lambda: False)
    with pytest.raises(RuntimeError, match="hay red"):
        verificar.verificar(curso=curso_falso, salida=tmp_path / "s")


# --- Con el curso real (solo donde está copiado) -----------------------------------------------

requiere_curso = pytest.mark.skipif(not (ruta_curso() / "modulo-58").is_dir(),
                                    reason="el código del curso no está en esta máquina")


@requiere_curso
def test_curso_real_busqueda(tmp_path):
    db = tmp_path / "indice.db"
    indice.indexar(destino=db, carpeta_fichas=tmp_path / "sin_fichas", curso=ruta_curso())
    filas = indice.buscar("Sharpe deflactado", indice=db)
    assert filas and int(filas[0]["modulo"]) == 58
    # Sin fichas, "log return" sale en muchos módulos; el 1 debe estar entre los primeros.
    # Con las fichas, la prueba de "hecho" exige la ficha y el .py del módulo 1 arriba.
    filas = indice.buscar("log return", indice=db)
    assert 1 in {int(f["modulo"]) for f in filas}
    assert set(LOTE_A) <= set(codigo.modulos_con_codigo(ruta_curso()))


# --- El curso no va a git ------------------------------------------------------------------------

def test_git_no_tiene_el_curso():
    archivos = subprocess.run(["git", "ls-files"], cwd=RAIZ, capture_output=True, text=True,
                              check=True).stdout.splitlines()
    assert archivos, "git ls-files vacío"
    assert not [a for a in archivos if a.startswith("biblioteca/curso")]
    assert not [a for a in archivos if a.lower().endswith((".pdf", ".tar", ".db"))]
    assert not [a for a in archivos if a.startswith("datos/")]
    for a in archivos:
        if a.endswith(".py"):
            primera = (RAIZ / a).read_text(encoding="utf-8", errors="replace")[:200]
            assert "QuantFinanceToGo" not in primera, f"{a} parece del curso"


def test_comprobar_referencias(tmp_path):
    curso = tmp_path / "curso"
    _py(curso, 58, "example.py", "def deflated_sharpe(sr):\n    return sr\n")
    fch = tmp_path / "fichas"
    fch.mkdir()
    texto = FICHA.format(n=58, titulo="t", idea="i", prio="A", para="motor", formulas="$$x$$")
    texto = texto.replace("archivos: [example.py]", "archivos: [example.py, falta.py]")
    texto = texto.replace("- example.py:f", "- `example.py:deflated_sharpe` bien\n- `example.py:no_existe`\n- `otro.py:g`")
    (fch / "modulo-58.md").write_text(texto, encoding="utf-8")
    f = fichas.leer(fch / "modulo-58.md")
    avisos = fichas.comprobar(f, curso)
    assert len(avisos) == 3
    assert any("falta.py" in a for a in avisos)
    assert any("example.py:no_existe" in a for a in avisos)
    assert any("otro.py:g" in a for a in avisos)
    assert not any("deflated_sharpe" in a for a in avisos)
