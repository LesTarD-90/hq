"""F3-04: el sandbox no entra en bucle ni se queda callado si falla."""

import os
import pwd
import sys
from pathlib import Path

import pytest

from servicio import core

RAIZ = Path(__file__).resolve().parent.parent


class TG:
    def __init__(self):
        self.mensajes = []

    def enviar(self, t):
        self.mensajes.append(t)
        return True


def _servicio():
    s = core.Servicio.__new__(core.Servicio)
    s.tg, s.caja_avisada = TG(), False
    return s


def _show(srv_estado, srv_result, path_estado, path_result):
    class R:
        stdout = (f"Id=hq-caja.service\nActiveState={srv_estado}\nResult={srv_result}\n\n"
                  f"Id=hq-caja.path\nActiveState={path_estado}\nResult={path_result}\n")
    return lambda *a, **k: R()


def test_una_corrida_que_falla_no_es_falla_del_sandbox():
    e = core.estado_caja(correr=_show("failed", "exit-code", "active", "success"))
    assert not e["falla"] and e["ultima_corrida"] == "exit-code"


def test_path_caido_o_freno_si_son_falla():
    assert core.estado_caja(correr=_show("inactive", "success", "failed", "trigger-limit-hit"))["falla"]
    e = core.estado_caja(correr=_show("failed", "start-limit-hit", "active", "success"))
    assert e["falla"] and "frenado" in e["caidas"][0]


def test_aviso_de_falla_una_vez_por_episodio(monkeypatch):
    mal = {"unidades": {"hq-caja.path": "failed"}, "en_cola": 1, "falla": True, "caidas": ["hq-caja.path"]}
    bien = {"unidades": {"hq-caja.path": "active"}, "en_cola": 0, "falla": False, "caidas": []}
    estados = iter([mal, mal, bien, mal])
    monkeypatch.setattr(core, "estado_caja", lambda: next(estados))
    s = _servicio()
    for _ in range(4):
        s.revisar_caja()
    assert len(s.tg.mensajes) == 2 and "reset-failed" in s.tg.mensajes[0]


def test_limites_de_arranque_generosos_no_desactivados():
    srv = (RAIZ / "scripts" / "hq-caja.service").read_text()
    ruta = (RAIZ / "scripts" / "hq-caja.path").read_text()
    assert "StartLimitIntervalSec=60" in srv and "StartLimitBurst=120" in srv
    assert "TriggerLimitIntervalSec=60" in ruta and "TriggerLimitBurst=120" in ruta
    assert "IntervalSec=0" not in srv + ruta


def _usuarios():
    try:
        pwd.getpwnam("hq"), pwd.getpwnam("hq-caja")
        return True
    except KeyError:
        return False


@pytest.mark.skipif(not _usuarios(), reason="sin los usuarios hq y hq-caja")
def test_preparar_nunca_deja_un_trabajo_que_no_puede_procesar(tmp_path, monkeypatch):
    sys.path.insert(0, str(RAIZ / "scripts" / "caja"))
    import comun
    import preparar
    for nombre in ("entrada", "salida", "hecho"):
        (tmp_path / nombre).mkdir()
    cola = tmp_path / "cola"
    trabajo = cola / "20261130000000-0123abcd"
    trabajo.mkdir(parents=True)
    for n in ("trabajo.json", "estrategia.py", "datos.npz", "listo"):
        (trabajo / n).write_text("x")
    for m in (comun, preparar):
        monkeypatch.setattr(m, "COLA", str(cola), raising=False)
        monkeypatch.setattr(m, "ENTRADA", str(tmp_path / "entrada"), raising=False)
        monkeypatch.setattr(m, "SALIDA", str(tmp_path / "salida"), raising=False)
        monkeypatch.setattr(m, "ACTUAL", str(tmp_path / "actual"), raising=False)
        monkeypatch.setattr(m, "REGISTRO", str(tmp_path / "registro.txt"), raising=False)
    # Como hq (no root) el chown de main() falla: es un "error no previsto" de verdad.
    rechazos = []
    monkeypatch.setattr(preparar, "resultado", lambda id_, e, extra=None: rechazos.append((id_, e)))
    if os.getuid() == 0:
        pytest.skip("este test simula el error corriendo sin root")
    # abrir_dir_seguro exige dueño hq desde el segundo componente: se relaja para tmp_path.
    monkeypatch.setattr(preparar, "abrir_dir_seguro",
                        lambda ruta, uid: os.open(ruta, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW))
    assert preparar.ejecutar() == 0
    assert not trabajo.exists(), "el trabajo quedó en la cola: la unidad .path dispararía en bucle"
    assert rechazos and rechazos[0][1]["estado"] == "rechazada_por_cola"
    # Cola que ni se puede abrir (un enlace): también termina en 0, sin trabajo copiado.
    otra = tmp_path / "otra"
    otra.mkdir()
    cola.rmdir()
    cola.symlink_to(otra)
    monkeypatch.setattr(preparar, "abrir_dir_seguro", comun.abrir_dir_seguro)
    assert preparar.ejecutar() == 0
    assert not os.listdir(tmp_path / "entrada")


def test_bucle_periodico_una_vuelta(monkeypatch):
    """Recorre bucle_periodico de verdad (así se atrapa un nombre que falte, como el del 2026-11-29)."""
    s = _servicio()
    s.parar = __import__("threading").Event()
    hechas = []
    for nombre in ("revisar_modelos", "ping", "revisar_avisos", "aviso_precios_mensual", "revisar_caja"):
        monkeypatch.setattr(s, nombre, lambda n=nombre: hechas.append(n))
    monkeypatch.setattr(s.parar, "wait", lambda t: (hechas.append(("espera", t)), s.parar.set()))
    s.bucle_periodico()
    assert ("espera", core.INTERVALO_PING) in hechas and "revisar_caja" in hechas
    assert core.SALIDA_CONFIG == 78
