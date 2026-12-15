"""CLI do ARA 591 Xadrez & Tabuleiros."""
import argparse
import json
import sys
from datetime import date

from . import core, server


def _imprimir(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara591",
        description="ARA 591 Xadrez & Tabuleiros — aberturas, táticas, "
                    "partidas e clubes de jogo, 100% local.")
    p.add_argument("--version", action="version",
                   version=f"ara591 {core.VERSAO}")
    sub = p.add_subparsers(dest="comando")

    sub.add_parser("demo", help="demonstração determinística offline")
    g = sub.add_parser("grafico", help="gera o SVG da evolução do rating")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="sobe o tabuleiro web local")
    s.add_argument("--porta", type=int, default=server.PORTA)

    a = sub.add_parser(
        "analisar",
        help="analisa um JSON com partidas/aberturas/rating/encontros")
    a.add_argument("arquivo", help="JSON do enxadrista (ver exemplo/)")
    a.add_argument("--hoje", default=None, help="AAAA-MM-DD (padrão: hoje)")

    args = p.parse_args(argv)
    hoje = getattr(args, "hoje", None) or date.today().isoformat()
    try:
        if args.comando in (None, "demo"):
            _imprimir(core.demo())
        elif args.comando == "grafico":
            with open(args.arquivo, "w", encoding="utf-8") as arq:
                arq.write(core.grafico_svg())
            print(f"gráfico gravado em {args.arquivo}")
        elif args.comando == "serve":
            server.servir(args.porta)
        elif args.comando == "analisar":
            _imprimir(core.analisar(core.carregar_json(args.arquivo), hoje))
    except (core.ErroXadrez, OSError, KeyError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
