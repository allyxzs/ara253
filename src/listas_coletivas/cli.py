"""CLI do ARA 253 — demo, analisar, grafico, serve."""
import json
import os
import sys

from . import core, server

AJUDA = """ARA 253 Listas Coletivas — compras, tarefas e desejos em conjunto.

Uso: ara253 <comando> [opções]

Comandos:
  demo                      demonstração offline determinística (JSON)
  analisar ARQUIVO.json     analisa suas listas (JSON com a chave "itens")
  grafico [ARQUIVO]         gera o gráfico SVG (padrão: assets/grafico.svg)
  serve [--porta N]         interface web em 127.0.0.1:2530
  --version / --help

Tudo local e privado: nenhuma rede externa, segredos mascarados (••••).
"""


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    comando = args[0] if args else "--help"
    resto = args[1:]
    try:
        if comando in ("--help", "-h", "help"):
            print(AJUDA, end="")
        elif comando in ("--version", "version"):
            print(f"ara253 {core.VERSAO}")
        elif comando == "demo":
            print(core.demo_json())
        elif comando == "analisar":
            if not resto:
                raise ValueError("informe o arquivo JSON das listas")
            with open(resto[0], encoding="utf-8") as arq:
                dados = json.load(arq)
            print(json.dumps(core.analisar(dados), ensure_ascii=False, indent=2,
                             sort_keys=True))
        elif comando == "grafico":
            destino = resto[0] if resto else "assets/grafico.svg"
            pai = os.path.dirname(destino)
            if pai:
                os.makedirs(pai, exist_ok=True)
            with open(destino, "w", encoding="utf-8") as arq:
                arq.write(core.grafico_svg())
            print(f"gráfico em {destino}")
        elif comando == "serve":
            porta = core.PORTA
            if "--porta" in resto:
                porta = int(resto[resto.index("--porta") + 1])
            server.servir(porta)
        else:
            raise ValueError(f"comando desconhecido: {comando}\n\n{AJUDA}")
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    return 0
