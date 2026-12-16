import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from listas_coletivas import core, server  # noqa: E402
from listas_coletivas.web import PAGINA  # noqa: E402


class TestNucleo(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        self.assertEqual(core.demo_json(), core.demo_json())

    def test_demo_numeros(self):
        rel = core.demo()
        self.assertEqual(rel["total"], 10)
        self.assertEqual(rel["feitos"], 3)
        self.assertEqual(rel["progresso_pct"], 30.0)
        self.assertEqual(len(rel["listas"]), 3)

    def test_progresso_por_lista(self):
        rel = core.demo()
        mercado = [l for l in rel["listas"] if l["lista"] == "Mercado da casa"][0]
        self.assertEqual((mercado["total"], mercado["feitos"]), (4, 1))
        self.assertEqual(mercado["progresso_pct"], 25.0)

    def test_duplicado_sem_acento(self):
        rel = core.demo()
        self.assertEqual(len(rel["duplicados"]), 1)
        self.assertEqual(rel["duplicados"][0]["ocorrencias"], 2)

    def test_rateio_soma_custo_aberto(self):
        rel = core.demo()
        self.assertEqual(sum(r["centavos"] for r in rel["rateio_custo_aberto"]),
                         rel["custo_aberto_centavos"])
        valores = [r["centavos"] for r in rel["rateio_custo_aberto"]]
        self.assertLessEqual(max(valores) - min(valores), 1)

    def test_urgentes_sao_altas_abertas(self):
        rel = core.demo()
        self.assertTrue(rel["urgentes"])
        self.assertTrue(all(i["prioridade"] == "alta" and not i["feito"]
                            for i in rel["urgentes"]))

    def test_por_tipo(self):
        rel = core.demo()
        self.assertEqual(rel["por_tipo"]["compra"]["total"], 4)
        self.assertEqual(rel["por_tipo"]["tarefa"]["abertos"], 2)
        self.assertEqual(rel["por_tipo"]["desejo"]["total"], 3)

    def test_custo_quantidade(self):
        rel = core.analisar({"itens": [{"titulo": "X", "tipo": "compra", "quantidade": 3,
                                        "preco_centavos": 1000}]})
        self.assertEqual(rel["custo_aberto_centavos"], 3000)
        self.assertEqual(rel["custo_aberto"], "R$ 30,00")

    def test_formatar_reais(self):
        self.assertEqual(core.formatar_reais(123456), "R$ 1.234,56")
        self.assertEqual(core.formatar_reais(5), "R$ 0,05")

    def test_mascarar_segredo_e_email(self):
        saida = core.mascarar("comprar token=abc123secreto para lia@exemplo.com")
        self.assertNotIn("abc123secreto", saida)
        self.assertNotIn("lia@exemplo.com", saida)
        self.assertIn("••••", saida)

    def test_titulo_com_segredo_mascarado_no_relatorio(self):
        rel = core.analisar({"itens": [{"titulo": "senha: minhasecreta123"}]})
        self.assertNotIn("minhasecreta123", json.dumps(rel, ensure_ascii=False))

    def test_erros_de_validacao(self):
        for dados in ({}, {"itens": []}, {"itens": [{"tipo": "compra"}]},
                      {"itens": [{"titulo": "X", "tipo": "outro"}]},
                      {"itens": [{"titulo": "X", "quantidade": 0}]},
                      {"itens": [{"titulo": "X", "preco_centavos": -1}]}, "texto"):
            with self.assertRaises(ValueError):
                core.analisar(dados)

    def test_grafico_deterministico(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertIn("Mercado da casa", svg)
        self.assertIn("#a3e635", svg)

    def test_pagina_tem_colunas_e_paleta(self):
        self.assertIn("Listas", PAGINA)
        self.assertIn("#a3e635", PAGINA)
        self.assertIn("/api/analisar", PAGINA)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = server.criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}",
                                    timeout=5) as resp:
            return resp.status, resp.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara253", "porta": 2530})

    def test_demo_e_pagina(self):
        status, corpo = self._get("/api/demo")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo)["total"], 10)
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("ARA 253", corpo)

    def test_post_analisar(self):
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar",
            data=json.dumps({"itens": [{"titulo": "Pão", "tipo": "compra",
                                        "preco_centavos": 800}]}).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(pedido, timeout=5) as resp:
            rel = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(rel["custo_aberto_centavos"], 800)

    def test_post_invalido_400(self):
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar",
            data=b'{"itens": []}', headers={"Content-Type": "application/json"},
            method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(pedido, timeout=5)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
