"""Gera assets/gerado/github.svg com contribuicoes, sequencias, mapa de calor e linguagens.

Usa so a biblioteca padrao. Token: METRICS_TOKEN (PAT, inclui repositorios privados)
ou GITHUB_TOKEN. Se a API falhar, o SVG anterior fica como esta.

    GH_TOKEN=... python scripts/estatisticas.py
"""

import json
import os
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from tema import (
    APAGADO, BORDA, CEU, MONO, ROSA, SUAVE, TEAL, TEXTO, VIOLETA, AMBAR,
    defs_base, documento, esc, moldura,
)

USUARIO = os.environ.get("USUARIO_GITHUB", "Widson64x")
IGNORAR_REPOS = {USUARIO.lower()}
SAIDA = Path(__file__).resolve().parent.parent / "assets" / "gerado" / "github.svg"
FUSO = timezone(timedelta(hours=-3))
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
NIVEIS = ["#161F2C", "#0F4A47", "#137A72", "#1FB3A3", "#5EEAD4"]


def graphql(token: str, consulta: str, variaveis: dict) -> dict:
    corpo = json.dumps({"query": consulta, "variables": variaveis}).encode()
    pedido = urllib.request.Request(
        "https://api.github.com/graphql",
        data=corpo,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "perfil-readme"},
    )
    with urllib.request.urlopen(pedido, timeout=60) as resposta:
        dados = json.loads(resposta.read())
    if dados.get("errors"):
        raise RuntimeError(dados["errors"])
    return dados["data"]


CONSULTA_USUARIO = """
query($login: String!) {
  user(login: $login) {
    createdAt
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
      totalCount
      nodes { name languages(first: 12, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
    }
  }
}"""

CONSULTA_ANO = """
query($login: String!, $de: DateTime!, $ate: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $de, to: $ate) {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
  }
}"""


def coletar(token: str) -> dict:
    usuario = graphql(token, CONSULTA_USUARIO, {"login": USUARIO})["user"]
    criado = datetime.fromisoformat(usuario["createdAt"].replace("Z", "+00:00"))
    agora = datetime.now(timezone.utc)

    dias: dict[str, int] = {}
    inicio = criado
    while inicio < agora:
        fim = min(inicio + timedelta(days=365), agora)
        col = graphql(token, CONSULTA_ANO, {"login": USUARIO, "de": inicio.isoformat(), "ate": fim.isoformat()})
        for semana in col["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for dia in semana["contributionDays"]:
                dias[dia["date"]] = dia["contributionCount"]
        inicio = fim

    # Ultimo ano, ja no formato do calendario (semanas)
    ultimo = graphql(token, CONSULTA_ANO, {
        "login": USUARIO, "de": (agora - timedelta(days=364)).isoformat(), "ate": agora.isoformat()
    })["user"]["contributionsCollection"]

    linguagens: dict[str, int] = defaultdict(int)
    cores: dict[str, str] = {}
    for repo in usuario["repositories"]["nodes"]:
        if repo["name"].lower() in IGNORAR_REPOS:
            continue
        for aresta in repo["languages"]["edges"]:
            nome = aresta["node"]["name"]
            linguagens[nome] += aresta["size"]
            cores[nome] = aresta["node"]["color"] or SUAVE

    return {
        "dias": dias,
        "semanas": ultimo["contributionCalendar"]["weeks"],
        "ano": ultimo["contributionCalendar"]["totalContributions"],
        "repos": usuario["repositories"]["totalCount"],
        "desde": criado.year,
        "linguagens": dict(linguagens),
        "cores": cores,
    }


def sequencias(dias: dict[str, int]) -> tuple[int, int]:
    hoje = datetime.now(FUSO).date()
    ativos = {date.fromisoformat(d) for d, n in dias.items() if n > 0}
    maior, atual_run = 0, 0
    for d in sorted(ativos):
        atual_run = atual_run + 1 if (d - timedelta(days=1)) in ativos else 1
        maior = max(maior, atual_run)
    cursor = hoje if hoje in ativos else hoje - timedelta(days=1)
    atual = 0
    while cursor in ativos:
        atual += 1
        cursor -= timedelta(days=1)
    return atual, maior


def numero(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def desenhar(dados: dict) -> str:
    L, A = 1200, 420
    atual, maior = sequencias(dados["dias"])
    total = sum(dados["dias"].values())
    hoje = datetime.now(FUSO)

    kpis = [
        (numero(dados["ano"]), "contribuições em 1 ano", TEAL),
        (numero(total), f"no total, desde {dados['desde']}", CEU),
        (f"{atual} d", "sequência atual", VIOLETA),
        (f"{maior} d", "maior sequência", AMBAR),
    ]
    corpo = f"""
  {moldura(L, A, "e", grade=True)}
  <text x="40" y="52" font-family="{MONO}" font-size="16" fill="{SUAVE}"><tspan fill="{TEAL}">●</tspan>  atividade · @{esc(USUARIO)}</text>
  <text x="{L - 40}" y="52" text-anchor="end" font-family="{MONO}" font-size="13" fill="{APAGADO}">atualizado em {hoje:%d/%m/%Y} · {numero(dados['repos'])} repositórios</text>"""
    for i, (valor, rotulo, cor) in enumerate(kpis):
        x = 40 + (i % 2) * 180
        y = 124 + (i // 2) * 94
        corpo += (
            f'\n  <g class="surgir" style="animation-delay:{0.12 * i:.2f}s">'
            f'<rect x="{x}" y="{y - 42}" width="3" height="56" rx="1.5" fill="{cor}"/>'
            f'<text x="{x + 16}" y="{y}" font-size="36" font-weight="700" fill="{TEXTO}">{esc(valor)}</text>'
            f'<text x="{x + 17}" y="{y + 24}" font-size="13" fill="{SUAVE}">{esc(rotulo)}</text></g>'
        )

    # Mapa de calor do ultimo ano
    semanas = dados["semanas"][-53:]
    contagens = sorted(d["contributionCount"] for s in semanas for d in s["contributionDays"] if d["contributionCount"] > 0)

    def nivel(n: int) -> str:
        if n == 0 or not contagens:
            return NIVEIS[0]
        q = [contagens[int(len(contagens) * p)] for p in (0.25, 0.5, 0.75)]
        return NIVEIS[1] if n <= q[0] else NIVEIS[2] if n <= q[1] else NIVEIS[3] if n <= q[2] else NIVEIS[4]

    hx, hy, passo, celula = 418, 96, 14, 11
    mes_anterior = None
    for c, semana in enumerate(semanas):
        primeiro = date.fromisoformat(semana["contributionDays"][0]["date"])
        if primeiro.month != mes_anterior and c < len(semanas) - 2:
            if mes_anterior is not None or primeiro.day <= 7:
                corpo += f'\n  <text x="{hx + c * passo}" y="{hy - 10}" font-family="{MONO}" font-size="12" fill="{APAGADO}">{MESES[primeiro.month - 1]}</text>'
            mes_anterior = primeiro.month
        celulas = ""
        for dia in semana["contributionDays"]:
            linha = date.fromisoformat(dia["date"]).isoweekday() % 7
            celulas += (
                f'<rect x="{hx + c * passo}" y="{hy + linha * passo}" width="{celula}" height="{celula}" rx="3" fill="{nivel(dia["contributionCount"])}">'
                f'<title>{dia["date"]}: {dia["contributionCount"]}</title></rect>'
            )
        corpo += f'\n  <g class="surgir" style="animation-delay:{0.012 * c:.3f}s">{celulas}</g>'
    ly = hy + 7 * passo + 26
    lx = hx + 53 * passo - 3 - (5 * 16 + 48)
    corpo += f'\n  <text x="{lx - 8}" y="{ly + 10}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{APAGADO}">menos</text>'
    for i, cor in enumerate(NIVEIS):
        corpo += f'<rect x="{lx + i * 16}" y="{ly}" width="11" height="11" rx="3" fill="{cor}"/>'
    corpo += f'<text x="{lx + 5 * 16 + 4}" y="{ly + 10}" font-family="{MONO}" font-size="12" fill="{APAGADO}">mais</text>'
    corpo += f'\n  <text x="{hx}" y="{ly + 10}" font-family="{MONO}" font-size="12" fill="{APAGADO}">inclui contribuições em repositórios privados</text>'

    # Linguagens
    corpo += f'\n  <line x1="40" y1="280" x2="{L - 40}" y2="280" stroke="{BORDA}" stroke-dasharray="2 6"/>'
    corpo += f'\n  <text x="40" y="318" font-family="{MONO}" font-size="15" fill="{SUAVE}"><tspan fill="{VIOLETA}">●</tspan>  linguagens · por volume de código nos meus repositórios</text>'
    ling = sorted(dados["linguagens"].items(), key=lambda kv: kv[1], reverse=True)
    soma = sum(v for _, v in ling) or 1
    principais = ling[:6]
    resto = soma - sum(v for _, v in principais)
    itens = [(n, v, dados["cores"].get(n, SUAVE)) for n, v in principais]
    if resto > 0:
        itens.append(("outras", resto, APAGADO))
    bx, bl, by = 40, L - 80, 336
    corpo += f'\n  <clipPath id="e-barra"><rect x="{bx}" y="{by}" width="{bl}" height="14" rx="7"/></clipPath><g clip-path="url(#e-barra)">'
    cursor = bx
    for nome, valor, cor in itens:
        w = bl * valor / soma
        corpo += f'<rect x="{cursor:.1f}" y="{by}" width="{w + 0.5:.1f}" height="14" fill="{cor}"/>'
        cursor += w
    corpo += "</g>"
    coluna = bl / len(itens)
    for i, (nome, valor, cor) in enumerate(itens):
        x = bx + i * coluna
        corpo += (
            f'\n  <circle cx="{x + 6:.1f}" cy="{by + 46}" r="6" fill="{cor}"/>'
            f'<text x="{x + 20:.1f}" y="{by + 51}" font-size="15" fill="{TEXTO}">{esc(nome)}'
            f'<tspan font-family="{MONO}" font-size="13" fill="{SUAVE}">  {100 * valor / soma:.1f}%</tspan></text>'
        )

    css = """
"""
    return documento(L, A, corpo, f"Atividade de {USUARIO} no GitHub", css, defs_base("e"))


def main() -> int:
    tokens = [t for t in (os.environ.get("METRICS_TOKEN"), os.environ.get("GH_TOKEN"), os.environ.get("GITHUB_TOKEN")) if t]
    if not tokens:
        print("sem token: defina METRICS_TOKEN, GH_TOKEN ou GITHUB_TOKEN", file=sys.stderr)
        return 1
    for token in tokens:
        try:
            dados = coletar(token)
        except (urllib.error.URLError, RuntimeError, KeyError, TypeError) as erro:
            print(f"falhou com um dos tokens: {erro}", file=sys.stderr)
            continue
        SAIDA.parent.mkdir(parents=True, exist_ok=True)
        SAIDA.write_text(desenhar(dados), encoding="utf-8")
        print("ok", SAIDA)
        return 0
    print("nenhum token funcionou; mantendo o SVG anterior", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
