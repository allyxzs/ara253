"""Servidor local do ARA 253 — só 127.0.0.1, biblioteca padrão."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA


def criar_servidor(porta=core.PORTA):
    class Manipulador(BaseHTTPRequestHandler):
        def _responder(self, status, tipo, corpo):
            dados = corpo.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def do_GET(self):
            if self.path == "/":
                self._responder(200, "text/html; charset=utf-8", PAGINA)
            elif self.path == "/api/health":
                self._responder(200, "application/json; charset=utf-8",
                                json.dumps({"ok": True, "agente": "ara253",
                                            "porta": core.PORTA}))
            elif self.path == "/api/demo":
                self._responder(200, "application/json; charset=utf-8", core.demo_json())
            else:
                self._responder(404, "application/json; charset=utf-8",
                                json.dumps({"erro": "rota não encontrada"}, ensure_ascii=False))

        def do_POST(self):
            if self.path != "/api/analisar":
                self._responder(404, "application/json; charset=utf-8",
                                json.dumps({"erro": "rota não encontrada"}, ensure_ascii=False))
                return
            try:
                tamanho = int(self.headers.get("Content-Length", 0))
                dados = json.loads(self.rfile.read(tamanho).decode("utf-8"))
                rel = core.analisar(dados)
                self._responder(200, "application/json; charset=utf-8",
                                json.dumps(rel, ensure_ascii=False, sort_keys=True))
            except (ValueError, json.JSONDecodeError) as exc:
                self._responder(400, "application/json; charset=utf-8",
                                json.dumps({"erro": str(exc)}, ensure_ascii=False))

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta=core.PORTA):
    servidor = criar_servidor(porta)
    print(f"ARA 253 Listas Coletivas em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
