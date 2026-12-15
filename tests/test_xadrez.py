import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from xadrez import cli, core, server  # noqa: E402
from xadrez.web import PAGINA  # noqa: E402


class TestPartidas(unittest.TestCase):
    def test_placar_e_aproveitamento(self):
        r = core.resumo_partidas(core.dados_demo()["partidas"])
        self.assertEqual((r["partidas"], r["vitorias"], r["empates"],
                          r["derrotas"]), (6, 3, 2, 1))
        self.assertEqual(r["pontos"], 4.0)
        self.assertEqual(r["aproveitamento_pct"], 66.7)

    def test_por_cor_e_abertura(self):
        r = core.resumo_partidas(core.dados_demo()["partidas"])
        self.assertEqual(r["por_cor"]["brancas"]["aproveitamento_pct"], 83.3)
        self.assertEqual(r["por_cor"]["pretas"]["aproveitamento_pct"], 50.0)
        self.assertEqual(r["melhor_abertura"], "Ruy Lopez")
        self.assertEqual(r["por_abertura"][0]["vitorias"], 2)

    def test_forma_sequencia_e_medias(self):
        r = core.resumo_partidas(core.dados_demo()["partidas"])
        self.assertEqual(r["forma_recente"], "EVDEV")
        self.assertEqual(r["sequencia_atual"],
                         {"resultado": "vitoria", "jogos": 1})
        self.assertAlmostEqual(r["media_lances"], 47.7)
        self.assertEqual(r["rating_medio_adversarios"], 1709)

    def test_resultados_alternativos_e_vazio(self):
        ps = [{"data": "2026-01-01", "cor": "brancas", "resultado": "1-0"},
              {"data": "2026-01-02", "cor": "pretas", "resultado": "½-½"}]
        r = core.resumo_partidas(ps)
        self.assertEqual(r["aproveitamento_pct"], 75.0)
        vazio = core.resumo_partidas([])
        self.assertEqual(vazio["aproveitamento_pct"], 0.0)
        self.assertIsNone(vazio["melhor_abertura"])

    def test_erros(self):
        with self.assertRaises(core.ErroXadrez):
            core.resumo_partidas([{"data": "2026-01-01", "cor": "verdes",
                                   "resultado": "vitoria"}])
        with self.assertRaises(core.ErroXadrez):
            core.normalizar_resultado("adiada")


class TestAberturas(unittest.TestCase):
    def test_dominio_e_fila(self):
        r = core.resumo_aberturas(core.dados_demo()["aberturas"])
        self.assertEqual(r["total"], 4)
        self.assertEqual(r["dominio_medio"], 3.5)
        self.assertEqual(r["prontas"], 2)
        self.assertEqual(r["fila_revisao"],
                         ["Defesa Francesa", "Defesa Siciliana"])

    def test_dominio_invalido(self):
        with self.assertRaises(core.ErroXadrez):
            core.resumo_aberturas([{"nome": "X", "dominio": 9}])


class TestRating(unittest.TestCase):
    def test_evolucao(self):
        r = core.evolucao_rating(core.dados_demo()["rating"])
        self.assertEqual(r["atual"], 1724)
        self.assertEqual(r["variacao"], 144)
        self.assertEqual(r["maximo"], 1724)
        self.assertEqual(r["minimo"], 1580)
        self.assertEqual(r["dias_acompanhados"], 153)
        self.assertEqual(r["tendencia"], "subindo")
        self.assertAlmostEqual(r["ritmo_por_mes"], 28.2)

    def test_erros(self):
        with self.assertRaises(core.ErroXadrez):
            core.evolucao_rating([])
        with self.assertRaises(core.ErroXadrez):
            core.evolucao_rating([{"data": "2026-01-01", "rating": 9999}])


class TestClubes(unittest.TestCase):
    def test_proximos(self):
        r = core.resumo_clubes(core.dados_demo()["encontros"])
        self.assertEqual(r["total_clubes"], 2)
        self.assertEqual(len(r["proximos"]), 3)
        self.assertEqual(r["proximo_encontro"]["data"], "2026-12-19")
        self.assertEqual(r["proximo_encontro"]["em_dias"], 4)


class TestDemoGraficoCli(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        d = core.demo()
        self.assertEqual(d["referencia"], "2026-12-15")
        self.assertEqual(d["jogador"], "Marina (fictícia)")

    def test_analisar_vazio_erro(self):
        with self.assertRaises(core.ErroXadrez):
            core.analisar({})

    def test_grafico_deterministico(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertIn("1724", svg)
        self.assertTrue(svg.startswith("<svg"))

    def test_cli_demo_e_analisar(self):
        self.assertEqual(cli.main(["demo"]), 0)
        exemplo = os.path.join(os.path.dirname(__file__), "..",
                               "exemplo", "clube.json")
        self.assertEqual(cli.main(["analisar", exemplo,
                                   "--hoje", "2026-12-15"]), 0)
        self.assertEqual(cli.main(["analisar", "/nao/existe.json"]), 1)

    def test_pagina_tem_tabuleiro_e_relogio(self):
        for trecho in ("tabuleiro", "relogio", "tempo-brancas",
                       "botao-pretas", "GLIFOS", "clicar", "Nova partida"):
            self.assertIn(trecho, PAGINA)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0),
                                      server.fazer_handler())
        cls.porta = cls.srv.server_address[1]
        cls.thread = threading.Thread(target=cls.srv.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        codigo, corpo = self._get("/api/health")
        self.assertEqual(codigo, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara591", "porta": 5910})

    def test_demo_e_pagina(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["rating"]["atual"], 1724)
        _, pagina = self._get("/")
        self.assertIn("ARA 591", pagina)

    def test_post_analisar(self):
        dados = json.dumps({"partidas": [
            {"data": "2026-12-01", "cor": "brancas",
             "resultado": "vitoria", "abertura": "Ruy Lopez"}]}).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=dados,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            corpo = json.loads(r.read())
        self.assertEqual(corpo["partidas"]["aproveitamento_pct"], 100.0)

    def test_404(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/nada")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
