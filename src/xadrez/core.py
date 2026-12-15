"""Núcleo do ARA 591 Xadrez & Tabuleiros.

Partidas registradas (vitórias/empates/derrotas e aproveitamento),
aberturas estudadas (domínio e fila de revisão), rating informado
(evolução e tendência) e clubes/encontros. Tudo local, só stdlib.
"""
import json
from datetime import date

VERSAO = "1.0.0"
HOJE_DEMO = date(2026, 12, 15)

_RESULTADOS = {
    "vitoria": "vitoria", "vitória": "vitoria", "v": "vitoria",
    "1-0": "vitoria", "1": "vitoria",
    "empate": "empate", "e": "empate", "1/2-1/2": "empate",
    "½-½": "empate", "0.5": "empate",
    "derrota": "derrota", "d": "derrota", "0-1": "derrota", "0": "derrota",
}
_PONTOS = {"vitoria": 1.0, "empate": 0.5, "derrota": 0.0}
_LETRA = {"vitoria": "V", "empate": "E", "derrota": "D"}


class ErroXadrez(ValueError):
    pass


def _data(valor, campo="data"):
    try:
        return date.fromisoformat(str(valor))
    except (TypeError, ValueError):
        raise ErroXadrez(f"{campo} inválida: {valor!r} (use AAAA-MM-DD)")


def carregar_json(caminho):
    with open(caminho, encoding="utf-8") as arq:
        dados = json.load(arq)
    if not isinstance(dados, dict):
        raise ErroXadrez("o arquivo deve conter um objeto JSON")
    return dados


def normalizar_resultado(valor):
    chave = str(valor).strip().lower()
    if chave not in _RESULTADOS:
        raise ErroXadrez(f"resultado desconhecido: {valor!r} "
                         "(use vitoria, empate ou derrota)")
    return _RESULTADOS[chave]


def _placar(partidas):
    v = sum(1 for p in partidas if p["_r"] == "vitoria")
    e = sum(1 for p in partidas if p["_r"] == "empate")
    d = sum(1 for p in partidas if p["_r"] == "derrota")
    total = len(partidas)
    pontos = v + 0.5 * e
    return {
        "partidas": total, "vitorias": v, "empates": e, "derrotas": d,
        "pontos": pontos,
        "aproveitamento_pct": round(100 * pontos / total, 1) if total else 0.0,
    }


def resumo_partidas(partidas):
    """Placar geral, por cor, por abertura, forma recente e sequência."""
    if not isinstance(partidas, list):
        raise ErroXadrez("partidas deve ser uma lista")
    norm = []
    for p in partidas:
        if not isinstance(p, dict):
            raise ErroXadrez("cada partida deve ser um objeto")
        cor = str(p.get("cor", "")).strip().lower()
        if cor not in ("brancas", "pretas"):
            raise ErroXadrez(f"cor inválida: {p.get('cor')!r} "
                             "(use brancas ou pretas)")
        norm.append(dict(p, cor=cor, _r=normalizar_resultado(p.get("resultado")),
                         _d=_data(p.get("data"))))
    norm.sort(key=lambda p: p["_d"])

    por_cor = {cor: _placar([p for p in norm if p["cor"] == cor])
               for cor in ("brancas", "pretas")}

    aberturas = {}
    for p in norm:
        aberturas.setdefault(str(p.get("abertura") or "Sem nome"), []).append(p)
    por_abertura = [
        dict(abertura=nome, **_placar(ps))
        for nome, ps in aberturas.items()
    ]
    por_abertura.sort(key=lambda a: (-a["aproveitamento_pct"], -a["partidas"],
                                     a["abertura"]))

    forma = "".join(_LETRA[p["_r"]] for p in norm[-5:])
    sequencia = 0
    if norm:
        ultimo = norm[-1]["_r"]
        for p in reversed(norm):
            if p["_r"] != ultimo:
                break
            sequencia += 1
        sequencia = {"resultado": ultimo, "jogos": sequencia}
    else:
        sequencia = {"resultado": None, "jogos": 0}

    lances = [int(p["lances"]) for p in norm if p.get("lances") is not None]
    adversarios = [int(p["rating_adversario"]) for p in norm
                   if p.get("rating_adversario") is not None]
    return {
        **_placar(norm),
        "por_cor": por_cor,
        "por_abertura": por_abertura,
        "melhor_abertura": por_abertura[0]["abertura"] if por_abertura else None,
        "forma_recente": forma,
        "sequencia_atual": sequencia,
        "media_lances": round(sum(lances) / len(lances), 1) if lances else None,
        "rating_medio_adversarios": (round(sum(adversarios) / len(adversarios))
                                     if adversarios else None),
        "ultima_partida": ({"data": norm[-1]["_d"].isoformat(),
                            "adversario": norm[-1].get("adversario"),
                            "resultado": norm[-1]["_r"]} if norm else None),
    }


def resumo_aberturas(aberturas, hoje=HOJE_DEMO):
    """Domínio médio e fila de revisão (domínio baixo ou revisão velha)."""
    if isinstance(hoje, str):
        hoje = _data(hoje, "hoje")
    if not isinstance(aberturas, list):
        raise ErroXadrez("aberturas deve ser uma lista")
    itens = []
    for a in aberturas:
        if not isinstance(a, dict) or not a.get("nome"):
            raise ErroXadrez("cada abertura precisa de nome")
        dominio = a.get("dominio")
        if not isinstance(dominio, (int, float)) or not 0 <= dominio <= 5:
            raise ErroXadrez(f"dominio de {a['nome']!r} deve ser 0–5")
        ultima = a.get("ultima_revisao")
        dias = (hoje - _data(ultima, "ultima_revisao")).days if ultima else None
        itens.append({
            "nome": a["nome"], "eco": a.get("eco"), "cor": a.get("cor"),
            "linha": a.get("linha"), "dominio": dominio,
            "revisoes": int(a.get("revisoes") or 0),
            "dias_desde_revisao": dias,
            "precisa_revisar": dominio <= 2 or dias is None or dias > 30,
        })
    fila = sorted((i for i in itens if i["precisa_revisar"]),
                  key=lambda i: (i["dominio"],
                                 -(i["dias_desde_revisao"] or 9999), i["nome"]))
    total = len(itens)
    return {
        "total": total,
        "dominio_medio": (round(sum(i["dominio"] for i in itens) / total, 2)
                          if total else 0.0),
        "prontas": sum(1 for i in itens if i["dominio"] >= 4),
        "a_revisar": len(fila),
        "fila_revisao": [i["nome"] for i in fila],
        "aberturas": sorted(itens, key=lambda i: (-i["dominio"], i["nome"])),
    }


def evolucao_rating(registros):
    """Rating informado: atual, variação, extremos, tendência e ritmo/mês."""
    if not isinstance(registros, list) or not registros:
        raise ErroXadrez("rating deve ser uma lista com ao menos um registro")
    pontos = []
    for r in registros:
        if not isinstance(r, dict) or r.get("rating") is None:
            raise ErroXadrez("cada registro de rating precisa de rating")
        valor = int(r["rating"])
        if not 100 <= valor <= 3500:
            raise ErroXadrez(f"rating fora da faixa plausível: {valor}")
        pontos.append({"data": _data(r.get("data")).isoformat(),
                       "rating": valor, "fonte": r.get("fonte")})
    pontos.sort(key=lambda p: p["data"])
    valores = [p["rating"] for p in pontos]
    dias = (_data(pontos[-1]["data"]) - _data(pontos[0]["data"])).days
    variacao = valores[-1] - valores[0]
    if len(valores) >= 4:
        recentes = sum(valores[-3:]) / 3
        anteriores = sum(valores[-6:-3]) / len(valores[-6:-3])
        delta = recentes - anteriores
        tendencia = ("subindo" if delta > 10 else
                     "caindo" if delta < -10 else "estável")
    else:
        tendencia = "subindo" if variacao > 10 else "caindo" if variacao < -10 else "estável"
    return {
        "atual": valores[-1], "inicial": valores[0], "variacao": variacao,
        "maximo": max(valores), "minimo": min(valores),
        "media": round(sum(valores) / len(valores)),
        "registros": len(pontos), "dias_acompanhados": dias,
        "ritmo_por_mes": round(variacao / dias * 30, 1) if dias else 0.0,
        "tendencia": tendencia,
        "serie": pontos,
    }


def resumo_clubes(encontros, hoje=HOJE_DEMO):
    """Clubes distintos e próximos encontros a partir da data de referência."""
    if isinstance(hoje, str):
        hoje = _data(hoje, "hoje")
    if not isinstance(encontros, list):
        raise ErroXadrez("encontros deve ser uma lista")
    itens = []
    for e in encontros:
        if not isinstance(e, dict) or not e.get("clube"):
            raise ErroXadrez("cada encontro precisa de clube")
        d = _data(e.get("data"))
        itens.append({"clube": e["clube"], "data": d.isoformat(),
                      "horario": e.get("horario"), "local": e.get("local"),
                      "tipo": e.get("tipo"),
                      "em_dias": (d - hoje).days})
    itens.sort(key=lambda i: (i["data"], i["clube"]))
    proximos = [i for i in itens if i["em_dias"] >= 0]
    return {
        "clubes": sorted({i["clube"] for i in itens}),
        "total_clubes": len({i["clube"] for i in itens}),
        "encontros_registrados": len(itens),
        "proximos": proximos,
        "proximo_encontro": proximos[0] if proximos else None,
    }


def analisar(dados, hoje=HOJE_DEMO):
    if not isinstance(dados, dict):
        raise ErroXadrez("os dados devem ser um objeto JSON")
    if isinstance(hoje, str):
        hoje = _data(hoje, "hoje")
    saida = {"referencia": hoje.isoformat(), "jogador": dados.get("jogador")}
    if dados.get("partidas") is not None:
        saida["partidas"] = resumo_partidas(dados["partidas"])
    if dados.get("aberturas") is not None:
        saida["aberturas"] = resumo_aberturas(dados["aberturas"], hoje)
    if dados.get("rating") is not None:
        saida["rating"] = evolucao_rating(dados["rating"])
    if dados.get("encontros") is not None:
        saida["clubes"] = resumo_clubes(dados["encontros"], hoje)
    if len(saida) == 2:
        raise ErroXadrez("informe ao menos partidas, aberturas, rating "
                         "ou encontros")
    return saida


def dados_demo():
    """Dados fictícios fixos — demo determinística e offline."""
    return {
        "jogador": "Marina (fictícia)",
        "partidas": [
            {"data": "2026-11-07", "adversario": "Rui", "cor": "brancas",
             "resultado": "vitoria", "abertura": "Ruy Lopez", "lances": 42,
             "rating_adversario": 1680},
            {"data": "2026-11-14", "adversario": "Lia", "cor": "pretas",
             "resultado": "empate", "abertura": "Defesa Siciliana",
             "lances": 55, "rating_adversario": 1750},
            {"data": "2026-11-21", "adversario": "Otávio", "cor": "brancas",
             "resultado": "vitoria", "abertura": "Ruy Lopez", "lances": 38,
             "rating_adversario": 1620},
            {"data": "2026-11-28", "adversario": "Bia", "cor": "pretas",
             "resultado": "derrota", "abertura": "Defesa Francesa",
             "lances": 47, "rating_adversario": 1810},
            {"data": "2026-12-05", "adversario": "Caio", "cor": "brancas",
             "resultado": "empate", "abertura": "Gambito da Dama",
             "lances": 60, "rating_adversario": 1705},
            {"data": "2026-12-12", "adversario": "Rui", "cor": "pretas",
             "resultado": "vitoria", "abertura": "Defesa Siciliana",
             "lances": 44, "rating_adversario": 1690},
        ],
        "aberturas": [
            {"nome": "Ruy Lopez", "eco": "C70", "cor": "brancas",
             "linha": "1.e4 e5 2.Cf3 Cc6 3.Bb5 a6", "dominio": 4,
             "revisoes": 9, "ultima_revisao": "2026-12-10"},
            {"nome": "Defesa Siciliana", "eco": "B90", "cor": "pretas",
             "linha": "1.e4 c5 2.Cf3 d6 3.d4 cxd4", "dominio": 3,
             "revisoes": 6, "ultima_revisao": "2026-11-08"},
            {"nome": "Defesa Francesa", "eco": "C11", "cor": "pretas",
             "linha": "1.e4 e6 2.d4 d5 3.Cc3 Cf6", "dominio": 2,
             "revisoes": 3, "ultima_revisao": "2026-10-30"},
            {"nome": "Gambito da Dama", "eco": "D35", "cor": "brancas",
             "linha": "1.d4 d5 2.c4 e6 3.Cc3 Cf6", "dominio": 5,
             "revisoes": 12, "ultima_revisao": "2026-12-13"},
        ],
        "rating": [
            {"data": "2026-07-15", "rating": 1580, "fonte": "clube"},
            {"data": "2026-08-15", "rating": 1612, "fonte": "clube"},
            {"data": "2026-09-15", "rating": 1604, "fonte": "clube"},
            {"data": "2026-10-15", "rating": 1651, "fonte": "torneio"},
            {"data": "2026-11-15", "rating": 1688, "fonte": "torneio"},
            {"data": "2026-12-15", "rating": 1724, "fonte": "torneio"},
        ],
        "encontros": [
            {"clube": "Clube Central de Xadrez", "data": "2026-12-19",
             "horario": "19:30", "local": "Salão principal",
             "tipo": "rodada do interno"},
            {"clube": "Clube Central de Xadrez", "data": "2026-12-26",
             "horario": "15:00", "local": "Salão principal",
             "tipo": "blitz de sábado"},
            {"clube": "Praça dos Enxadristas", "data": "2026-12-20",
             "horario": "10:00", "local": "Mesas de pedra",
             "tipo": "jogo livre"},
            {"clube": "Clube Central de Xadrez", "data": "2026-12-05",
             "horario": "19:30", "local": "Salão principal",
             "tipo": "rodada do interno"},
        ],
    }


def demo():
    return analisar(dados_demo(), HOJE_DEMO)


def _esc(texto):
    return (str(texto).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def grafico_svg():
    """SVG determinístico: evolução do rating da demo (gerado pelo código)."""
    serie = evolucao_rating(dados_demo()["rating"])["serie"]
    largura, altura = 720, 360
    mx, my, mw, mh = 70, 56, 600, 240
    valores = [p["rating"] for p in serie]
    lo, hi = min(valores) - 40, max(valores) + 40
    pts = []
    for i, p in enumerate(serie):
        x = mx + mw * i / (len(serie) - 1)
        y = my + mh - mh * (p["rating"] - lo) / (hi - lo)
        pts.append((x, y, p))
    linha = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts)
    area = f"{mx},{my + mh} " + linha + f" {mx + mw},{my + mh}"
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        f'<rect width="{largura}" height="{altura}" fill="#f3e5c8"/>',
        '<text x="70" y="36" font-family="Georgia,serif" font-size="22" '
        'fill="#3b2412">ARA 591 · evolução do rating informado (demo)</text>',
    ]
    for frac in (0, 0.5, 1):
        y = my + mh * frac
        valor = round(hi - (hi - lo) * frac)
        partes.append(f'<line x1="{mx}" y1="{y:.1f}" x2="{mx + mw}" '
                      f'y2="{y:.1f}" stroke="#c9a86a" stroke-dasharray="3 4"/>')
        partes.append(f'<text x="{mx - 8}" y="{y + 4:.1f}" text-anchor="end" '
                      f'font-family="monospace" font-size="12" '
                      f'fill="#6b4a26">{valor}</text>')
    partes.append(f'<polygon points="{area}" fill="#7a4a21" opacity="0.18"/>')
    partes.append(f'<polyline points="{linha}" fill="none" stroke="#5b3413" '
                  'stroke-width="3" stroke-linejoin="round"/>')
    for x, y, p in pts:
        partes.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" '
                      'fill="#f3e5c8" stroke="#5b3413" stroke-width="2.5"/>')
        partes.append(f'<text x="{x:.1f}" y="{y - 12:.1f}" text-anchor="middle" '
                      f'font-family="monospace" font-size="13" font-weight="bold" '
                      f'fill="#3b2412">{p["rating"]}</text>')
        partes.append(f'<text x="{x:.1f}" y="{my + mh + 24}" text-anchor="middle" '
                      f'font-family="monospace" font-size="11" fill="#6b4a26">'
                      f'{_esc(p["data"][5:])}</text>')
    partes.append('<text x="70" y="344" font-family="Georgia,serif" '
                  'font-size="13" fill="#6b4a26">1580 → 1724 em 153 dias · '
                  'dados fictícios da demo · gerado pelo próprio código</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
