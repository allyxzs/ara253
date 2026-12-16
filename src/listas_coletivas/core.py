"""Núcleo do ARA 253 — Listas Coletivas (só biblioteca padrão).

Compras, tarefas e desejos compartilhados: progresso por lista, carga por
responsável, duplicados, urgentes e rateio do custo aberto. Tudo local e
determinístico; segredos que aparecerem nos títulos são mascarados.
"""
import json
import re
import unicodedata

VERSAO = "1.0.0"
PORTA = 2530
TIPOS = ("compra", "tarefa", "desejo")
PRIORIDADES = ("alta", "media", "baixa")
DATA_REFERENCIA = "2026-12-16"

_RE_SEGREDO = re.compile(r"(?i)\b(token|senha|secret|chave|api[_-]?key)\s*[:=]\s*\S+")
_RE_LONGO = re.compile(r"\b[A-Za-z0-9_\-]{24,}\b")
_RE_EMAIL = re.compile(r"\b([\w.+-])[\w.+-]*@([\w-]+\.[\w.-]+)\b")


def mascarar(texto):
    """Mascara segredos/e-mails; nunca ecoa o valor inteiro."""
    if not isinstance(texto, str):
        return texto
    texto = _RE_SEGREDO.sub(lambda m: m.group(1) + "=••••", texto)
    texto = _RE_EMAIL.sub(lambda m: m.group(1) + "•••@" + m.group(2), texto)
    return _RE_LONGO.sub("••••", texto)


def normalizar(texto):
    sem_acento = "".join(c for c in unicodedata.normalize("NFKD", texto)
                         if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", sem_acento.strip().lower())


def formatar_reais(centavos):
    sinal = "-" if centavos < 0 else ""
    reais, cent = divmod(abs(int(centavos)), 100)
    return f"{sinal}R$ {reais:,}".replace(",", ".") + f",{cent:02d}"


def _validar_item(bruto, indice):
    if not isinstance(bruto, dict):
        raise ValueError(f"item {indice}: esperado objeto JSON")
    titulo = str(bruto.get("titulo", "")).strip()
    if not titulo:
        raise ValueError(f"item {indice}: 'titulo' é obrigatório")
    tipo = str(bruto.get("tipo", "tarefa")).strip().lower()
    if tipo not in TIPOS:
        raise ValueError(f"item {indice} ({titulo}): tipo {tipo!r} fora de {TIPOS}")
    prioridade = normalizar(str(bruto.get("prioridade", "media")))
    if prioridade not in PRIORIDADES:
        raise ValueError(f"item {indice} ({titulo}): prioridade inválida {prioridade!r}")
    quantidade = bruto.get("quantidade", 1)
    preco = bruto.get("preco_centavos", 0)
    if not isinstance(quantidade, int) or isinstance(quantidade, bool) or quantidade < 1:
        raise ValueError(f"item {indice} ({titulo}): quantidade deve ser inteiro >= 1")
    if not isinstance(preco, int) or isinstance(preco, bool) or preco < 0:
        raise ValueError(f"item {indice} ({titulo}): preco_centavos deve ser inteiro >= 0")
    return {
        "lista": mascarar(str(bruto.get("lista", "Geral")).strip() or "Geral"),
        "titulo": mascarar(titulo),
        "responsavel": mascarar(str(bruto.get("responsavel", "sem responsável")).strip()
                                or "sem responsável"),
        "tipo": tipo,
        "quantidade": quantidade,
        "preco_centavos": preco,
        "custo_centavos": quantidade * preco,
        "prioridade": prioridade,
        "feito": bool(bruto.get("feito", False)),
        "votos": int(bruto.get("votos", 0)) if isinstance(bruto.get("votos", 0), int) else 0,
    }


def analisar(dados):
    """Analisa {"itens": [...]} (ou uma lista direta) e devolve o relatório."""
    if isinstance(dados, dict):
        itens_brutos = dados.get("itens")
        if itens_brutos is None:
            raise ValueError("esperado objeto com a chave 'itens' (lista)")
    elif isinstance(dados, list):
        itens_brutos = dados
    else:
        raise ValueError("entrada deve ser objeto {'itens': [...]} ou lista de itens")
    if not isinstance(itens_brutos, list) or not itens_brutos:
        raise ValueError("'itens' deve ser uma lista não vazia")
    itens = [_validar_item(b, i + 1) for i, b in enumerate(itens_brutos)]
    peso = {"alta": 0, "media": 1, "baixa": 2}
    itens.sort(key=lambda i: (i["feito"], peso[i["prioridade"]], -i["votos"],
                              normalizar(i["titulo"])))

    por_lista = {}
    for item in itens:
        grupo = por_lista.setdefault(item["lista"], [])
        grupo.append(item)
    listas = []
    for nome in sorted(por_lista, key=normalizar):
        grupo = por_lista[nome]
        feitos = sum(1 for i in grupo if i["feito"])
        listas.append({
            "lista": nome, "total": len(grupo), "feitos": feitos,
            "abertos": len(grupo) - feitos,
            "progresso_pct": round(100 * feitos / len(grupo), 1),
            "custo_aberto_centavos": sum(i["custo_centavos"] for i in grupo if not i["feito"]),
            "itens": grupo,
        })

    pessoas = {}
    for item in itens:
        p = pessoas.setdefault(item["responsavel"],
                               {"responsavel": item["responsavel"], "abertos": 0,
                                "feitos": 0, "urgentes": 0})
        p["feitos" if item["feito"] else "abertos"] += 1
        if not item["feito"] and item["prioridade"] == "alta":
            p["urgentes"] += 1
    responsaveis = sorted(pessoas.values(),
                          key=lambda p: (-p["abertos"], normalizar(p["responsavel"])))

    contagem = {}
    for item in itens:
        chave = normalizar(item["titulo"])
        reg = contagem.setdefault(chave, {"titulo": item["titulo"], "ocorrencias": 0,
                                          "listas": set()})
        reg["ocorrencias"] += 1
        reg["listas"].add(item["lista"])
    duplicados = [{"titulo": r["titulo"], "ocorrencias": r["ocorrencias"],
                   "listas": sorted(r["listas"], key=normalizar)}
                  for r in contagem.values() if r["ocorrencias"] > 1]
    duplicados.sort(key=lambda d: (-d["ocorrencias"], normalizar(d["titulo"])))

    total = len(itens)
    feitos = sum(1 for i in itens if i["feito"])
    custo_aberto = sum(i["custo_centavos"] for i in itens if not i["feito"])
    nomes = sorted(pessoas, key=normalizar)
    base, resto = divmod(custo_aberto, len(nomes)) if nomes else (0, 0)
    rateio = [{"responsavel": nome, "centavos": base + (1 if idx < resto else 0)}
              for idx, nome in enumerate(nomes)]

    return {
        "agente": "ara253", "data_referencia": DATA_REFERENCIA,
        "total": total, "feitos": feitos, "abertos": total - feitos,
        "progresso_pct": round(100 * feitos / total, 1),
        "custo_total_centavos": sum(i["custo_centavos"] for i in itens),
        "custo_aberto_centavos": custo_aberto,
        "custo_aberto": formatar_reais(custo_aberto),
        "por_tipo": {t: {"total": sum(1 for i in itens if i["tipo"] == t),
                         "abertos": sum(1 for i in itens if i["tipo"] == t and not i["feito"])}
                     for t in TIPOS},
        "listas": listas, "responsaveis": responsaveis,
        "duplicados": duplicados,
        "urgentes": [i for i in itens if not i["feito"] and i["prioridade"] == "alta"],
        "rateio_custo_aberto": rateio,
    }


def dados_demo():
    return {"itens": [
        {"lista": "Mercado da casa", "titulo": "Café em grãos 1 kg", "responsavel": "Lia",
         "tipo": "compra", "quantidade": 2, "preco_centavos": 4290, "prioridade": "alta",
         "feito": True, "votos": 4},
        {"lista": "Mercado da casa", "titulo": "Azeite de oliva", "responsavel": "Rafa",
         "tipo": "compra", "quantidade": 1, "preco_centavos": 3890, "prioridade": "media",
         "feito": False, "votos": 3},
        {"lista": "Mercado da casa", "titulo": "Frutas da estação", "responsavel": "Lia",
         "tipo": "compra", "quantidade": 1, "preco_centavos": 5500, "prioridade": "alta",
         "feito": False, "votos": 5},
        {"lista": "Mercado da casa", "titulo": "cafe em graos 1 kg", "responsavel": "Theo",
         "tipo": "compra", "quantidade": 1, "preco_centavos": 4290, "prioridade": "baixa",
         "feito": False, "votos": 1},
        {"lista": "Mutirão do sábado", "titulo": "Reservar a churrasqueira",
         "responsavel": "Theo", "tipo": "tarefa", "prioridade": "alta", "feito": True,
         "votos": 6},
        {"lista": "Mutirão do sábado", "titulo": "Levar cadeiras extras",
         "responsavel": "Rafa", "tipo": "tarefa", "prioridade": "media", "feito": False,
         "votos": 2},
        {"lista": "Mutirão do sábado", "titulo": "Montar playlist coletiva",
         "responsavel": "Mia", "tipo": "tarefa", "prioridade": "baixa", "feito": False,
         "votos": 7},
        {"lista": "Desejos do grupo", "titulo": "Projetor para cinema no quintal",
         "responsavel": "Mia", "tipo": "desejo", "quantidade": 1, "preco_centavos": 189900,
         "prioridade": "media", "feito": False, "votos": 8},
        {"lista": "Desejos do grupo", "titulo": "Jogo de tabuleiro cooperativo",
         "responsavel": "Lia", "tipo": "desejo", "quantidade": 1, "preco_centavos": 24990,
         "prioridade": "baixa", "feito": True, "votos": 5},
        {"lista": "Desejos do grupo", "titulo": "Rede de descanso dupla",
         "responsavel": "Theo", "tipo": "desejo", "quantidade": 1, "preco_centavos": 32900,
         "prioridade": "media", "feito": False, "votos": 4},
    ]}


def demo():
    rel = analisar(dados_demo())
    rel["simulacao_local"] = True
    rel["aviso"] = "demonstração offline com dados fictícios; nada saiu desta máquina"
    return rel


def grafico_svg(relatorio=None):
    """Gráfico determinístico: progresso (%) por lista, teal/lima sobre escuro."""
    rel = relatorio or demo()
    listas = rel["listas"]
    largura, altura = 760, 120 + 64 * len(listas)
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
              f'viewBox="0 0 {largura} {altura}" role="img">',
              f'<rect width="{largura}" height="{altura}" rx="18" fill="#04201d"/>',
              '<text x="36" y="48" font-family="sans-serif" font-size="24" font-weight="bold" '
              'fill="#ecfdf5">ARA 253 · progresso por lista</text>',
              f'<text x="36" y="76" font-family="sans-serif" font-size="14" fill="#99f6e4">'
              f'{rel["feitos"]} de {rel["total"]} itens feitos · custo aberto '
              f'{rel["custo_aberto"]} · referência {rel["data_referencia"]}</text>']
    for idx, lista in enumerate(listas):
        y = 104 + idx * 64
        pct = lista["progresso_pct"]
        partes.append(f'<text x="36" y="{y + 16}" font-family="sans-serif" font-size="15" '
                      f'fill="#ccfbf1">{lista["lista"]}</text>')
        partes.append(f'<rect x="36" y="{y + 24}" width="560" height="16" rx="8" fill="#134e4a"/>')
        partes.append(f'<rect x="36" y="{y + 24}" width="{560 * pct / 100:.1f}" height="16" '
                      f'rx="8" fill="#a3e635"/>')
        partes.append(f'<text x="612" y="{y + 38}" font-family="sans-serif" font-size="16" '
                      f'font-weight="bold" fill="#bef264">{pct:.1f}%</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


def demo_json():
    return json.dumps(demo(), ensure_ascii=False, indent=2, sort_keys=True)
