import httpx

from servicio.telegram import Telegram, despachar


def _cliente(updates):
    def manejar(req: httpx.Request):
        return httpx.Response(200, json={"ok": True, "result": updates})
    return httpx.Client(transport=httpx.MockTransport(manejar))


def test_solo_atiende_al_chat_autorizado():
    updates = [
        {"update_id": 1, "message": {"chat": {"id": 42}, "text": "/estado"}},
        {"update_id": 2, "message": {"chat": {"id": 999}, "text": "/gasto"}},
    ]
    tg = Telegram("t", "42", cliente=_cliente(updates))
    msgs = tg.recibir(espera=0)
    assert [m["text"] for m in msgs] == ["/estado"]
    assert tg._offset == 3


def test_despachar():
    cmds = {"/ayuda": lambda a: "ayuda", "/gasto": lambda a: "gasto", "/reserva": lambda a: ",".join(a)}
    assert despachar("/gasto@HqBot", cmds) == "gasto"
    assert despachar("/reserva openai 2", cmds) == "openai,2"
    assert despachar("hola", cmds) is None
    assert despachar("/rm -rf", cmds).endswith("ayuda")
